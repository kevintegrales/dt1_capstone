"""Imputación de comidas no anotadas (t1dsim/imputation.py)."""

import numpy as np

from t1dsim.data.schema import DayData
from t1dsim.fit import DayProblem, FitSettings
from t1dsim.imputation import ImputationRules, PersonProfile, find_missing_meals, impute_days, learn_profile
from t1dsim.params import load_original


def day(cgm, boluses=(), meals=(), name="d"):
    t = np.arange(0, 1440, 15)
    return DayData(name=name, n_minutes=1440, cgm_t=t, cgm=np.broadcast_to(np.asarray(cgm, float), t.shape).copy(),
                   boluses=list(boluses), meals=list(meals), ub=10000.0, ac=np.zeros(1440), weight=70.0,
                   info={"basal_u_dia": 20.0})


def rising(t_bolus, g0=110.0, rise=60.0):
    """CGM plano en g0 que sube ``rise`` mg/dL en la hora siguiente al bolo y se queda arriba."""
    t = np.arange(0, 1440, 15)
    return g0 + rise * np.clip((t - t_bolus) / 60.0, 0.0, 1.0)


PROFILE = PersonProfile(grams_per_unit=10.0, prebolus_min=10.0, cf=40.0, max_grams=80.0, n_pairs=50)


def test_bolus_with_rise_and_no_meal_is_imputed():
    days, found, s = impute_days([day(rising(600), boluses=[(600, 4.0)])], PROFILE)
    assert s["candidatos"] == 1 and s["imputadas"] == 1
    assert days[0].meals == [(610, 40.0)]                   # 4 U × 10 g/U, a la hora del bolo + el pre-bolo típico
    assert days[0].info["comidas_imputadas"] == [0]


def test_real_correction_is_left_alone():
    falling = 220.0 - 60.0 * np.clip((np.arange(0, 1440, 15) - 600) / 120.0, 0.0, 1.0)
    days, found, s = impute_days([day(falling, boluses=[(600, 4.0)])], PROFILE)
    assert found == [] and s["sin_subida"] == 1 and days[0].meals == []


def test_logged_meal_or_small_bolus_is_not_a_candidate():
    d1 = day(rising(600), boluses=[(600, 4.0)], meals=[(650, 30.0)])      # hay comida a 50 min
    d2 = day(rising(600), boluses=[(600, 2.0)])                           # bolo chico
    for d in (d1, d2):
        assert find_missing_meals([d], PROFILE)[1]["candidatos"] == 0


def test_correction_part_is_discounted():
    # glucosa 200: (200 − 120)/40 = 2 U son corrección; de 5 U quedan 3 U × 10 g/U = 30 g
    found, _ = find_missing_meals([day(rising(600, g0=200.0), boluses=[(600, 5.0)])], PROFILE)
    assert found[0]["gramos"] == 30.0
    # si todo el bolo se explica como corrección, no se imputa nada
    found, s = find_missing_meals([day(rising(600, g0=280.0), boluses=[(600, 3.0)])], PROFILE)
    assert found == [] and s["sin_gramos"] == 1


def test_meal_after_midnight_counts_as_nearby():
    late = day(rising(1410), boluses=[(1410, 4.0)], name="a")
    nxt = day(170.0, meals=[(20, 40.0)], name="b")                        # comida 50 min después, ya en el otro día
    assert find_missing_meals([late, nxt], PROFILE)[1]["candidatos"] == 0
    assert find_missing_meals([late], PROFILE)[1]["candidatos"] == 1


def test_profile_learns_grams_per_unit_from_complete_meals():
    days = [day(110.0, boluses=[(480, 4.0), (780, 6.0)], meals=[(490, 40.0), (790, 60.0)]) for _ in range(3)]
    p = learn_profile(days)
    assert p.grams_per_unit == 10.0 and p.prebolus_min == 10.0 and p.n_pairs == 6
    assert p.cf == 1800.0 / 30.0                                          # 20 U de basal + 10 U de bolos al día


def test_imputed_meals_can_be_excluded_from_absorption_fit():
    days, _, _ = impute_days([day(rising(600), boluses=[(600, 4.0), (900, 4.0)], meals=[(905, 40.0)])], PROFILE)
    base = load_original("T1D-V1")
    free = DayProblem(days[0], base, FitSettings())
    fixed = DayProblem(days[0], base, FitSettings(fit_imputed_meals=False))
    assert {"f_0", "f_1"} <= set(free.names)
    assert "f_0" not in fixed.names and "tau_0" not in fixed.names and "f_1" in fixed.names
    _, f, tau = fixed.unpack(fixed.theta0())
    assert len(f) == 2 and f[0] == 1.0                                    # la imputada queda con la referencia
