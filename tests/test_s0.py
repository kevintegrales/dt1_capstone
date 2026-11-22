"""S0 de las pruebas finales: noche, personalización, anclaje en todos los mundos y análisis por prueba."""

from types import SimpleNamespace

import numpy as np

from mpc import bench
from mpc.closed_loop import DayPlan, MealPlan, add_afternoon_meal, shift_bedtime
from mpc.config import MPCConfig, SafetyConfig
from pruebas_finales.analizar import wilson
from pruebas_finales.correr import REALISTIC, battery


def test_new_options_are_off_by_default():
    assert MPCConfig().dose_cap_factor is None and MPCConfig().alarm_cgm_max_night is None
    assert SafetyConfig().bedtime_snack_reserved is False


def test_battery_is_anchored_with_spontaneous_wake_and_has_t11_t12():
    for world in ("cohorte", "uva", "mgipsim"):
        tests = {tid: vs for tid, _, _, vs in battery(world)}
        assert {"T1", "T2", "T3", "T7", "T11", "T12"} <= set(tests)
        names = [v.name for vs in tests.values() for v in vs]
        assert len(names) == len(set(names))
        for vs in tests.values():
            for v in vs:
                w = dict(v.world)
                assert w.get("spontaneous_wake") and w.get("quiet_night")
                if v.kind == "mpc":
                    assert w.get("anchor") and dict(v.cfg).get("dose_cap_factor")
        realistic = [v for v in tests["T1"] if REALISTIC in v.name]
        assert len(realistic) == 3 and all(dict(v.world)["night_alarms"] is False for v in realistic)


def _plan():
    meals = [MealPlan(t=t, grams_true=g, grams_announced=g, f=0.9, tau=40.0) for t, g in ((60, 50.0), (450, 80.0),
                                                                                          (810, 70.0))]
    return DayPlan(session_type="none", meals=meals, planned=[], actual=[], anaerobic=[], seed=1)


def test_personal_plan_changes():
    p = _plan()
    assert shift_bedtime(p, 1410.0).bedtime == 1410 - 360
    q = add_afternoon_meal(p, np.random.default_rng(0))
    assert len(q.meals) == 4
    assert abs(sum(m.grams_true for m in q.meals) - sum(m.grams_true for m in p.meals)) < 1.0
    assert any(630 <= m.t <= 690 for m in q.meals)   # 16:30–17:30


def test_night_metrics_count_level2_events_and_spontaneous_wakes():
    G = np.full(1441, 120.0)
    G[1000:1020] = 50.0                                # 20 min bajo 54 de noche
    out = SimpleNamespace(G=G, bedtime=960, decisions=[{"t": 1015, "evento": "alarm", "dosis": 0.0, "carbohidratos": 15.0,
                                                        "espontaneo": True}])
    n = bench._night(out)
    assert n["evento54_noche"] == 1.0 and n["despertares_espontaneos"] == 1 and n["alarmas_noche"] == 1
    G[1000:1010] = 120.0                               # solo 10 min: no es evento
    assert bench._night(SimpleNamespace(G=G, bedtime=960, decisions=[]))["evento54_noche"] == 0.0


def test_wilson_interval():
    lo, hi = wilson(95, 100)
    assert 88 < lo < 90 and 97 < hi < 99
