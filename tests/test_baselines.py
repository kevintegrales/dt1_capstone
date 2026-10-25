"""Predictores de referencia (t1dsim.baselines)."""

import numpy as np
import pytest

from t1dsim.baselines import damped_trend, flat_line, linear_features, linear_reference, persistence
from t1dsim.data.schema import DayData


def _day(cgm_fn, meals=(), boluses=(), name="d"):
    t = np.arange(0, 1440, 15)
    return DayData(name=name, n_minutes=1440, cgm_t=t, cgm=cgm_fn(t.astype(float)), boluses=list(boluses),
                   meals=list(meals), ub=0.0, ac=np.zeros(1440), weight=70.0)


def test_flat_line_is_the_mean_of_previous_days():
    prev = [_day(lambda t: np.full(t.size, 100.0)), _day(lambda t: np.full(t.size, 140.0))]
    pred = flat_line(prev, _day(lambda t: np.full(t.size, 90.0)))
    np.testing.assert_allclose(pred, 120.0)


def test_persistence_and_damped_trend_on_a_straight_line():
    day = _day(lambda t: 100.0 + 0.2 * t)  # sube 0.2 mg/dL/min
    still = persistence(day, horizons=(30, 60))
    m, o = map(np.array, still[30])
    np.testing.assert_allclose(o - m, 6.0)
    trend = damped_trend(day, horizons=(30,), lookback=15, decay=15.0)
    m, o = map(np.array, trend[30])
    expected = 0.2 * 15.0 * (1 - np.exp(-2.0))
    assert m[0] == pytest.approx(o[0] - 6.0)  # primer origen: una sola lectura, sin pendiente
    np.testing.assert_allclose(m[1:] - (o[1:] - 6.0), expected)


def test_linear_reference_recovers_an_exact_linear_response():
    rng = np.random.default_rng(0)
    beta = np.r_[0.8, 0.5, 0.2, 0.1, -3.0, -2.0, -1.0, -0.5, 120.0, 10.0, -5.0, 2.0, 1.0]
    days = []
    for k in range(6):
        meals = [(int(rng.integers(300, 500)), 50.0), (int(rng.integers(700, 900)), 70.0)]
        boluses = [(m - 10, g / 10) for m, g in meals]
        tmp = _day(lambda t: np.zeros(t.size), meals, boluses, name=f"d{k}")
        tmp.cgm = linear_features(tmp) @ beta
        days.append(tmp)
    pred = linear_reference([(d, None) for d in days[:5]], days[5], ridge=0.0)
    np.testing.assert_allclose(pred, days[5].cgm, atol=1e-6)
    assert linear_features(days[5], days[4]).shape == (len(days[5].cgm), 13)


def test_damped_trend_uses_the_same_origins_as_horizon_forecast():
    from t1dsim import default_params
    from t1dsim.sensor import SensorModel
    from t1dsim.synthetic import synthetic_day
    from t1dsim.validation import horizon_forecast

    day, truth = synthetic_day(default_params(), sensor=SensorModel(noise="none", rounding=False))
    fc = horizon_forecast(day, truth["params"], truth["meal_f"], truth["meal_tau"])
    ref = damped_trend(day)
    assert all(len(ref[h][1]) == fc.n[h] for h in fc.horizons)
    assert fc.rmsd[60] == pytest.approx(0.0, abs=0.5)
