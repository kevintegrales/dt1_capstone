"""MPC: estimación del estado (reconstrucción + UKF sobre X, Q1, Q2, Gcgm y d)."""

from dataclasses import replace

import numpy as np

from mpc.config import EstimatorSettings
from mpc.estimation import N_Z, StateEstimator, observability, sigma_points
from t1dsim.inputs import ub_from_daily_basal
from t1dsim.layout import S
from t1dsim.params import default_params
from t1dsim.sensor import SensorModel
from t1dsim.simulator import Simulator
from t1dsim.steady_state import ub_from_Ib

PARAMS = default_params()
UB = ub_from_Ib(PARAMS["Ib"], PARAMS)


def test_sigma_points_recover_mean_and_covariance():
    mean = np.arange(1.0, N_Z + 1)
    A = np.random.default_rng(0).normal(size=(N_Z, N_Z))
    cov = A @ A.T + np.eye(N_Z)
    pts, wm, wc = sigma_points(mean, cov)
    assert len(pts) == 2 * N_Z + 1 and np.isclose(wm.sum(), 1.0)
    np.testing.assert_allclose(wm @ pts, mean, atol=1e-12)
    diff = pts - mean
    np.testing.assert_allclose((wc[:, None] * diff).T @ diff, cov, atol=1e-9)


def _twin_and_patient(unannounced_g=40.0, seed=0, noise="none"):
    """Paciente con una comida que el gemelo no conoce, y el gemelo que lo sigue."""
    patient = Simulator(PARAMS, horizon=600, sensor=SensorModel(noise=noise), seed=seed)
    patient.reset(ub=UB)
    patient.add_meal(60, unannounced_g)
    est = StateEstimator(PARAMS, UB, EstimatorSettings(), G0=PARAMS["Gb"], horizon=900)
    return patient, est


def _run(patient, est, until):
    for t in range(0, until + 1, 5):
        patient.advance_to(t)
        y = patient.noise[0].read(patient.Gcgm_hist[0], [t])[0]
        est.update(t, y)


def test_ukf_absorbs_an_unannounced_meal_in_d():
    patient, est = _twin_and_patient()
    _run(patient, est, 120)
    assert est.d > 0.3                                         # la comida no registrada aparece en d
    gcgm = est.x[S["Gcgm"]]
    assert abs(gcgm - patient.x[0, S["Gcgm"]]) < 10
    # pronóstico a 60 min: mejor que el lazo abierto (el gemelo sin la comida)
    G_ukf, _ = est.forecast(60, tau_d=60.0)
    open_loop = Simulator(PARAMS, horizon=600)
    open_loop.reset(ub=UB)
    open_loop.advance(180)
    patient.advance_to(180)
    truth = patient.G_hist[0, 180]
    assert abs(G_ukf[-1] - truth) < abs(open_loop.G_hist[0, 180] - truth)


def test_ukf_with_sensor_noise_stays_stable():
    patient, est = _twin_and_patient(unannounced_g=0.0, seed=3, noise="johnson")
    _run(patient, est, 600)
    assert abs(est.d) < 0.5
    assert abs(est.x[S["Q1"]] / PARAMS["Vg"] - patient.G[0]) < 25
    assert np.all(np.linalg.eigvalsh(est.P) > 0)


def test_nis_resets_and_anchors_to_the_reading():
    est = StateEstimator(PARAMS, UB, replace(EstimatorSettings(), nis_strikes=2), G0=120.0, horizon=600)
    for t in range(0, 31, 5):
        est.update(t, 120.0)
    for t in range(35, 51, 5):
        est.update(t, 300.0)                                   # salto imposible para el filtro
    assert est.resets
    assert abs(est.x[S["Gcgm"]] - 300.0) < 40                  # el reinicio se ancla a la lectura
    assert est.d == 0.0 or abs(est.d) < 1.0


def test_level_mode_matches_each_reading():
    est = StateEstimator(PARAMS, UB, replace(EstimatorSettings(), mode="level"), G0=120.0, horizon=300)
    est.update(5, 150.0)
    assert np.isclose(est.x[S["Gcgm"]], 150.0)
    assert est.covariance() is None


def test_observability_of_the_filtered_states():
    est = StateEstimator(PARAMS, ub_from_daily_basal(15.0), EstimatorSettings(), G0=150.0, horizon=600)
    est.add_bolus(0, 3.0)
    est.add_meal(0, 40)
    est.update(30, 160.0)
    info = observability(est, steps=12)
    assert info["rank"] == N_Z
    assert np.isfinite(info["condition"])


def test_saturated_readings_are_censored():
    params = default_params(p1=1e-4)                          # sin efectividad de la glucosa: no baja sola
    est = StateEstimator(params, UB, EstimatorSettings(), G0=380.0, horizon=600)
    est.add_meal(0, 80)                                       # el gemelo prevé que la glucosa siga subiendo
    for t in range(5, 121, 5):
        est.update(t, 400.0)                                  # el sensor marca su tope
    assert est.x[S["Gcgm"]] > 420.0                           # «400 o más»: no tira la estimación hacia abajo
    assert est.d > -0.1


def test_sensitivity_state_learns_a_less_sensitive_patient():
    """El paciente es 40 % menos sensible que el gemelo: tras unas comidas con bolo, s baja."""
    patient = Simulator(default_params(p3=PARAMS["p3"] * 0.6), horizon=900, sensor=SensorModel(noise="none"))
    patient.reset(ub=UB)
    est = StateEstimator(PARAMS, UB, EstimatorSettings(), G0=PARAMS["Gb"], horizon=900)
    for t, g, u in ((30, 50, 5.0), (300, 60, 6.0)):
        patient.add_meal(t, g)
        patient.add_bolus(t, u)
        est.add_meal(t, g)
        est.add_bolus(t, u)
    _run(patient, est, 600)
    assert est.s < 0.9
