"""Pronóstico con distintos supuestos sobre el futuro (barrido de ventanas)."""

import numpy as np

from mpc.forecast import ukf_forecast, ukf_forecast_modes
from t1dsim.data.schema import DayData
from t1dsim.inputs import meal_ra
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, load_original


def _day():
    t = np.arange(0, 720, 15)
    cgm = 120 + 30 * np.sin(t / 120.0)
    return DayData(name="d", n_minutes=720, cgm_t=t, cgm=cgm, boluses=[(300, 4.0)], meals=[(300, 50.0)],
                   ub=15000.0, ac=np.zeros(720), weight=60.0)


def test_oracle_matches_ukf_forecast_and_future_changes_prediction():
    day, params = _day(), load_original("T1D-V1")
    h = (60, 120)
    ref = ukf_forecast(day, params, DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, horizons=h)
    nothing = lambda t: (np.zeros(120), np.zeros(120))  # noqa: E731
    rows = ukf_forecast_modes(day, params, DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, {"oraculo": None, "nada": nothing},
                              horizons=h)
    for k in h:
        assert np.allclose([r["oraculo"] for r in rows[k]], ref.pairs[k][0])
        assert np.allclose([r["obs"] for r in rows[k]], ref.pairs[k][1])
    before = [r for r in rows[120] if 180 <= r["t"] < 300]      # la comida de las 300 cae dentro del horizonte
    assert before and any(abs(r["oraculo"] - r["nada"]) > 1.0 for r in before)
    early = [r for r in rows[60] if r["t"] + 60 < 300]           # sin comida ni bolo en el horizonte: igual
    assert early and all(abs(r["oraculo"] - r["nada"]) < 1e-6 for r in early)


def test_meal_ra_single_curve_is_additive():
    both = meal_ra(300, [10, 100], [5e4, 3e4], 0.8, 45.0)
    assert np.allclose(both, meal_ra(300, [10], [5e4], 0.8, 45.0) + meal_ra(300, [100], [3e4], 0.8, 45.0))
