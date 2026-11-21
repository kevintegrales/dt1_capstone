"""Fase 6: personalización, re-ajuste cada 24 h y validación por tipo de sesión (pruebas P del plan)."""

import numpy as np
import pytest

from t1dsim import datasets as ds, default_params, update
from t1dsim.fit import (PAPER_SETTINGS, PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS, RECOMMENDED_SETTINGS,
                        FitSettings, fit_day, fit_days, meal_prior)
from t1dsim.metrics import glycemic_metrics, kovatchev_risk, meets_project_goal
from t1dsim.params import load_original
from t1dsim.sensor import SensorModel
from t1dsim.simulator import Simulator
from t1dsim.synthetic import synthetic_day
from t1dsim.validation import (fit_and_predict, horizon_forecast, rolling_validation, stratified_report)

TRUE = update(default_params(), p1=0.008, p3=2.2e-5, Gb=115.0)
EXERCISE = [(600, 660, 4317.0, "aerobic")]
TABLE1_FULL_DAY_RMSD = {(1, 1): 11.4, (1, 2): 84.6, (2, 1): 34.2, (2, 2): 36.6, (3, 1): 9.3, (3, 2): 15.8,
                        (4, 1): 11.0, (4, 2): 16.8, (5, 1): 12.8, (5, 2): 43.1}


def _random_day(seed, x0=None, sensor=None):
    r = np.random.default_rng(seed)
    meals = [(60 + int(r.integers(-20, 20)), float(r.uniform(30, 60)), float(r.uniform(0.7, 1.1)), float(r.uniform(35, 70))),
             (360 + int(r.integers(-30, 30)), float(r.uniform(50, 90)), float(r.uniform(0.7, 1.1)), float(r.uniform(35, 70))),
             (720 + int(r.integers(-30, 30)), float(r.uniform(40, 80)), float(r.uniform(0.7, 1.1)), float(r.uniform(35, 70)))]
    boluses = [(m[0] - 5, round(m[1] / 15 * 2) / 2) for m in meals]
    return synthetic_day(TRUE, meals=meals, boluses=boluses, sessions=EXERCISE, seed=seed, x0=x0,
                         sensor=sensor, name=f"día {seed}")


def test_fit_recovers_parameters_exactly_without_noise():
    day, truth = synthetic_day(TRUE, sessions=EXERCISE, sensor=SensorModel(noise="none", rounding=False))
    fit = fit_day(day, default_params(), FitSettings(n_starts=2))
    assert fit.value("p1") == pytest.approx(0.008, rel=0.01)
    assert fit.value("p3") == pytest.approx(2.2e-5, rel=0.01)
    assert fit.value("Gb") == pytest.approx(115.0, rel=0.01)
    np.testing.assert_allclose(fit.meal_f, truth["meal_f"], rtol=0.02)
    np.testing.assert_allclose(fit.meal_tau, truth["meal_tau"], rtol=0.02)
    assert fit.rmsd < 0.05


def test_P1_three_days_with_meal_prior_recover_p3_within_20_percent():
    errors = []
    for rep in range(4):
        days = [_random_day(100 * rep + k)[0] for k in range(3)]
        multi = fit_days(days, default_params(), FitSettings(n_starts=2, seed=rep, meal_prior_sd=(0.3, 0.4)))
        p3 = dict(zip(multi.shared_names, multi.shared_values))["p3"]
        errors.append(abs(p3 / 2.2e-5 - 1))
        assert len(multi.days) == 3 and multi.rmsd < 15
    assert np.mean(errors) < 0.2 and max(errors) < 0.3


def test_P4_uncertainty_intervals_cover_truth():
    covered = 0
    for seed in range(8):
        day, _ = _random_day(seed)
        fit = fit_day(day, default_params(), FitSettings(n_starts=2, seed=seed))
        i = fit.names.index("p3")
        covered += fit.ci_low[i] <= 2.2e-5 <= fit.ci_high[i]
    assert covered >= 6


@pytest.mark.parametrize("patient", [1, 2, 3, 4, 5])
def test_P2_children_day1_fit_matches_table1(patient):
    day = ds.patient_day_data(patient, 1)
    fit = fit_day(day, load_original("T1D-V1"), FitSettings(use_sensor_delay=False, n_starts=3))
    assert fit.rmsd <= TABLE1_FULL_DAY_RMSD[(patient, 1)] + 1.0
    assert fit.success


def test_P2_paper_mode_day2_is_as_good_as_the_paper():
    ours = []
    for patient in (1, 2, 3, 4, 5):
        out = fit_and_predict(ds.patient_day_data(patient, 1), ds.patient_day_data(patient, 2),
                              load_original("T1D-V1"), FitSettings(use_sensor_delay=False, n_starts=3), mode="paper")
        ours.append(out.prediction.rmsd)
        # en modo artículo p1 y p3 vienen del día 1
        assert out.paper_fit.params["p3"] == out.fit.params["p3"]
    assert np.mean(ours) <= np.mean([TABLE1_FULL_DAY_RMSD[(p, 2)] for p in (1, 2, 3, 4, 5)])


def test_P3_prediction_mode_and_stratified_table():
    pairs = []
    for patient in (3, 5):
        out = fit_and_predict(ds.patient_day_data(patient, 1), ds.patient_day_data(patient, 2),
                              load_original("T1D-V1"), FitSettings(n_starts=2), mode="prediction")
        assert np.isfinite(out.prediction.rmsd)
        pairs.append((ds.patient_day_data(patient, 2), out.prediction))
    report = stratified_report(pairs)
    assert report.table["aerobic_low"]["n_sessions"] >= 2
    assert report.table["intervals"]["n_sessions"] == 0
    flags = report.fallback_flags()
    assert set(flags) == {"aerobic_low"}
    sim = Simulator(default_params(), fallback=flags)
    assert sim.fallback_active("aerobic_low") == flags["aerobic_low"]
    assert not sim.fallback_active("strength")


def test_P5_rolling_refit_is_reproducible_and_uses_windows():
    days, x0 = [], None
    for k in range(4):
        day, truth = _random_day(500 + k, x0=x0)
        days.append(day)
        x0 = truth["x_end"]
    settings = FitSettings(n_starts=2, meal_prior_sd=(0.3, 0.4))
    one = rolling_validation(days, default_params(), settings, window_days=1)
    three = rolling_validation(days, default_params(), settings, window_days=3)
    again = rolling_validation(days, default_params(), settings, window_days=3)
    assert len(one) == len(three) == 3
    for a, b in zip(three, again):
        assert a.fit.params["p3"] == b.fit.params["p3"]
    days[1].valid = False  # un día inválido no se usa
    assert len(rolling_validation(days, default_params(), settings)) == 1


def test_horizon_forecast_is_exact_with_the_true_model():
    day, truth = synthetic_day(TRUE, sessions=EXERCISE, sensor=SensorModel(noise="none", rounding=False))
    fc = horizon_forecast(day, truth["params"], truth["meal_f"], truth["meal_tau"])
    assert all(fc.rmsd[h] < 0.5 for h in fc.horizons)
    assert fc.n[240] > 20


def _common_meals_day(seed, x0=None, sensor=None, f=0.8, tau=55.0):
    """Día cuyas comidas absorben todas igual (f y tau_m comunes), como supone el ajuste para predecir."""
    r = np.random.default_rng(seed)
    meals = [(60 + int(r.integers(-20, 20)), float(r.uniform(30, 60)), f, tau),
             (360 + int(r.integers(-30, 30)), float(r.uniform(50, 90)), f, tau),
             (720 + int(r.integers(-30, 30)), float(r.uniform(40, 80)), f, tau)]
    boluses = [(m[0] - 5, round(m[1] / 15 * 2) / 2) for m in meals]
    return synthetic_day(TRUE, meals=meals, boluses=boluses, seed=seed, x0=x0, sensor=sensor, name=f"día {seed}")


def test_D11_fit_days_with_shared_meals_and_Gb_recovers_common_values():
    days, x0 = [], None
    for k in range(3):
        day, truth = _common_meals_day(700 + k, x0=x0, sensor=SensorModel(noise="none", rounding=False))
        days.append(day)
        x0 = truth["x_end"]
    multi = fit_days(days, default_params(), FitSettings(n_starts=2), share_meals=True, share_Gb=True)
    assert set(multi.shared_names) == {"p1", "p3", "Gb", "f", "tau"}
    assert multi.shared("p3") == pytest.approx(2.2e-5, rel=0.05)
    assert multi.shared("Gb") == pytest.approx(115.0, rel=0.05)
    assert multi.shared("f") == pytest.approx(0.8, rel=0.05)
    assert multi.shared("tau") == pytest.approx(55.0, rel=0.05)
    assert multi.shared("no_existe", 1.0) == 1.0
    for fit in multi.days:  # todas las comidas y todos los días con los mismos valores
        np.testing.assert_allclose(fit.meal_f, multi.shared("f"))
        assert fit.params["Gb"] == pytest.approx(multi.shared("Gb"))
    i = list(multi.shared_names).index("p3")
    assert multi.shared_ci_low[i] <= multi.shared_values[i] <= multi.shared_ci_high[i]


def test_D11_rolling_validation_with_shared_unknowns():
    days, x0 = [], None
    for k in range(4):
        day, truth = _common_meals_day(800 + k, x0=x0)
        days.append(day)
        x0 = truth["x_end"]
    settings = FitSettings(n_starts=1)
    serial = rolling_validation(days, default_params(), settings, window_days=3, share_unknowns=True)
    parallel = rolling_validation(days, default_params(), settings, window_days=3, share_unknowns=True, n_jobs=2)
    assert len(serial) == len(parallel) == 3
    for a, b in zip(serial, parallel):
        assert a.prediction.rmsd == pytest.approx(b.prediction.rmsd)
        # el día predicho usa el f común de la ventana
        np.testing.assert_allclose(a.prediction.meal_f, a.fit.meal_f[0])
    # con el modelo correcto y comidas comunes, predecir el día siguiente es fácil
    assert np.median([o.prediction.rmsd for o in serial]) < 15
    with pytest.raises(ValueError):
        rolling_validation(days, default_params(), settings, mode="paper", share_unknowns=True)
    assert PREDICTION_SETTINGS.meal_prior_sd is None and PREDICTION_WINDOW_DAYS == 14


def test_D11_trend_correction_helps_when_the_model_is_off():
    day, truth = synthetic_day(TRUE, sessions=EXERCISE, sensor=SensorModel(noise="none", rounding=False))
    wrong = update(truth["params"], Gb=80.0)  # el modelo cree que la glucosa basal es mucho menor
    level = horizon_forecast(day, wrong, truth["meal_f"], truth["meal_tau"], trend_decay=None)
    trend = horizon_forecast(day, wrong, truth["meal_f"], truth["meal_tau"])
    assert trend.rmsd[30] < level.rmsd[30] and trend.rmsd[60] < level.rmsd[60]


def test_sample_params_from_fit_uncertainty():
    day, _ = _random_day(3)
    fit = fit_day(day, default_params(), FitSettings(n_starts=2))
    samples = fit.sample_params(np.random.default_rng(0), 300)
    p3 = np.array([s["p3"] for s in samples])
    assert np.all((p3 >= 1e-6) & (p3 <= 1e-4))
    assert p3.std() > 0
    # p3 se muestrea en escala logarítmica: la mediana de ln(p3) debe estar cerca del estimado,
    # medida en unidades de su propia incertidumbre (con un solo día puede ser enorme).
    i = fit.names.index("p3")
    se = np.sqrt(fit.cov_theta[i, i])
    assert abs(np.median(np.log(p3 / 1e-5)) - fit.theta[i]) < 0.2 * se + 0.02


def test_meal_prior_and_named_settings():
    day, _ = _random_day(4)
    fit = fit_day(day, default_params(), FitSettings(n_starts=1))
    f, tau = meal_prior([fit])
    assert 0.2 < f < 2.0 and 10 <= tau <= 150
    assert PAPER_SETTINGS.use_sensor_delay is False and RECOMMENDED_SETTINGS.meal_prior_sd == (0.3, 0.4)


def test_glycemic_metrics():
    g = np.r_[np.full(80, 120.0), np.full(10, 60.0), np.full(5, 50.0), np.full(5, 260.0)]
    m = glycemic_metrics(g)
    assert m["tir_pct"] == pytest.approx(80.0)
    assert m["tbr70_pct"] == pytest.approx(15.0) and m["tbr54_pct"] == pytest.approx(5.0)
    assert m["tar180_pct"] == pytest.approx(5.0) and m["tar250_pct"] == pytest.approx(5.0)
    assert kovatchev_risk(112.5)[0] < 0.01
    assert not meets_project_goal(g)
    assert meets_project_goal(np.full(100, 130.0))


def test_p3_prior_is_off_by_default_and_pulls_p3_toward_its_reference():
    """Resorte opcional sobre p3 (docs/rangos_parametros.md): apagado no cambia nada; muy fuerte deja p3 en p3_ref."""
    from t1dsim.fit import DayProblem
    day, _ = _random_day(5)
    assert FitSettings().p3_prior_sd is None
    off = DayProblem(day, default_params(), FitSettings())
    assert off.prior_residuals(off.theta0()[None]) is None
    ref = 1.0e-5
    strong = fit_day(day, default_params(), FitSettings(n_starts=1, p3_prior_sd=1e-3, p3_ref=ref))
    assert strong.value("p3") == pytest.approx(ref, rel=0.02)
