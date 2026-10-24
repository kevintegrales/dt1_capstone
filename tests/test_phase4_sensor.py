"""Fase 4: sensor CGM con retardo, ruido de Breton-Kovatchev y muestreo (pruebas S del plan)."""

import numpy as np
import pytest

from t1dsim import default_params, initial_state, simulate, update
from t1dsim.inputs import build_inputs
from t1dsim.sensor import SensorModel, SensorNoise, cgm_readings
from t1dsim.simulator import Simulator
from t1dsim.steady_state import ub_from_Ib


def _basal_inputs(n, params, **kw):
    return build_inputs(n, ub=ub_from_Ib(params["Ib"], params), **kw)


def test_delay_reaches_63_percent_at_tau_s():
    """Un escalón en lo que ve el sensor (residuo de 50 mg/dL) con la glucosa en sangre quieta."""
    for tau in (5.0, 10.0, 15.0):
        params = update(default_params(), tau_s=tau)
        res = simulate(initial_state(params), params, _basal_inputs(60, params, ran=50.0))
        rise = res.Gcgm[0] - res.G[0]
        assert rise[int(tau)] == pytest.approx(0.632 * 50.0, rel=0.01)


def test_sensor_does_not_change_blood_glucose():
    p10 = default_params()
    p5 = update(p10, tau_s=5.0)
    inp = _basal_inputs(600, p10, ac=np.r_[np.zeros(100), np.full(60, 4000.0), np.zeros(440)])
    g10 = simulate(initial_state(p10), p10, inp).G
    g5 = simulate(initial_state(p5), p5, inp).G
    assert np.array_equal(g10, g5)


def _theory_johnson(m):
    """Media y desviación estándar teóricas del ruido Johnson SU con el AR(1) estacionario."""
    var_e = m.pacf ** 2 / (1 - m.pacf ** 2)
    a, c = 1.0 / m.delta, -m.gamma / m.delta
    mean = m.xi + m.lam * np.sinh(c) * np.exp(a ** 2 * var_e / 2)
    e_sinh2 = (np.cosh(2 * c) * np.exp(2 * a ** 2 * var_e) - 1) / 2
    sd = m.lam * np.sqrt(e_sinh2 - (np.sinh(c) * np.exp(a ** 2 * var_e / 2)) ** 2)
    return mean, sd


def test_johnson_noise_statistics():
    m = SensorModel()
    noise = SensorNoise(m, np.random.default_rng(1))
    noise._extend(200_000)
    knots = np.array(noise._knots[1000:])
    mean, sd = _theory_johnson(m)
    assert knots.mean() == pytest.approx(mean, abs=0.2)
    assert knots.std() == pytest.approx(sd, rel=0.03)
    latent = m.gamma + m.delta * np.arcsinh((knots - m.xi) / m.lam)
    assert np.corrcoef(latent[:-1], latent[1:])[0, 1] == pytest.approx(m.pacf, abs=0.02)


def test_ar1_noise_statistics():
    m = SensorModel(noise="ar1", ar1_sigma=8.0, pacf=0.6)
    noise = SensorNoise(m, np.random.default_rng(2))
    noise._extend(100_000)
    knots = np.array(noise._knots)
    assert knots.std() == pytest.approx(8.0, rel=0.03)
    assert np.corrcoef(knots[:-1], knots[1:])[0, 1] == pytest.approx(0.6, abs=0.02)


def test_noiseless_sensor_returns_rounded_glucose():
    base = np.linspace(80, 200, 61)
    times, values = cgm_readings(base, SensorModel(noise="none", sample_min=5))
    np.testing.assert_array_equal(times, np.arange(0, 61, 5))
    np.testing.assert_array_equal(values[0], np.round(base[times]))


def test_sampling_range_and_reproducibility():
    base = np.r_[np.full(200, 30.0), np.full(200, 450.0), np.full(200, 120.0)]
    t15, v15 = cgm_readings(base, SensorModel(sample_min=15), seed=7)
    assert np.all(np.diff(t15) == 15)
    assert np.nanmin(v15) >= 40 and np.nanmax(v15) <= 400
    _, again = cgm_readings(base, SensorModel(sample_min=15), seed=7)
    np.testing.assert_array_equal(v15, again)
    _, other = cgm_readings(base, SensorModel(sample_min=15), seed=8)
    assert not np.array_equal(v15[0, 30:], other[0, 30:])


def test_noise_does_not_depend_on_reading_order():
    m = SensorModel()
    a = SensorNoise(m, np.random.default_rng(3))
    b = SensorNoise(m, np.random.default_rng(3))
    late_first = a.noise_at([1000, 1005])
    early = b.noise_at(np.arange(0, 1010, 5))
    np.testing.assert_allclose(late_first, early[[200, 201]])


def test_simulator_cgm_window_and_dropouts():
    sim = Simulator(default_params(), horizon=400, sensor=SensorModel(dropout=0.2), seed=11)
    sim.add_meal(30, 50)
    sim.advance(300)
    times, cgm = sim.cgm_history(180)
    assert len(times) == 36 and times[-1] == 300
    assert np.isnan(cgm).any() and np.isfinite(cgm).sum() > 20
    # misma semilla => mismas lecturas
    sim2 = Simulator(default_params(), horizon=400, sensor=SensorModel(dropout=0.2), seed=11)
    sim2.add_meal(30, 50)
    sim2.advance(300)
    np.testing.assert_array_equal(cgm, sim2.cgm_history(180)[1])
