"""Persona del Hovorka extendido de py-mgipsim (mpc/mgipsim.py) y su mundo en el corredor común (mpc/bench.py)."""

import numpy as np
import pytest

from mpc import bench
from mpc.bench import EVAL, TUNE, MGIPsimBenchWorld, UVAWorld, variant
from mpc.closed_loop import SESSION_TYPES, make_day_plan
from mpc.mgipsim import (IIG, MMOL_PER_G, PATIENTS, MGIPsimPatient, MGIPsimWorld, ac_to_hr, basal_equilibrium,
                         basal_u_per_h, initial_state, load_demographics, load_params, param_array, rhs)
from mpc.practice import (MGIPSIM_OFFSET, PracticeSettings, mgipsim_person, mgipsim_persons, practice_day,
                          rules_calculator, run_practice_day)
from mpc.strategies import CalculatorStrategy
from t1dsim.exercise_hr import HRProfile, hr_to_ac
from t1dsim.sensor import SensorModel

QUICK = PracticeSettings()


def test_port_matches_py_mgipsim_reference():
    """Valores del original (``reference/mgipsim/verificar_port.py``, commit b985f8c; diferencia ≤ 1e-15)."""
    p, basal = load_params("Patient_7"), basal_u_per_h("Patient_7")
    pt = MGIPsimPatient(p, basal)
    ref = {120: 132.274769, 330: 104.571867, 600: 98.505502, 760: 84.460824, 1439: 94.344567}
    got = {}
    for k in range(1, 1440):
        t = k - 1
        slow = 80.0 / 40 if 60 <= t < 100 else 0.0
        hr = 160.0 if 300 <= t < 345 else None
        extra = 5.0 if t == 60 else (4.0 if t == 500 else 0.0)
        pt.step(15.0 if t == 700 else 0.0, slow, hr, extra)
        if k in ref:
            got[k] = float(pt.x[IIG] * 18.0)
    for k, v in ref.items():
        assert got[k] == pytest.approx(v, abs=1e-5), k


@pytest.mark.parametrize("name", PATIENTS)
def test_basal_of_the_file_is_the_equilibrium_at_6_mmol(name):
    p = load_params(name)
    assert basal_equilibrium(p) * 60 / 1000 == pytest.approx(basal_u_per_h(name), rel=1e-6)
    x0 = initial_state(p, basal_u_per_h(name) * 1000 / 60)
    u = np.array([0.0, 0.0, p["HRrest"], basal_u_per_h(name) * 1000 / 60])
    assert np.abs(rhs(x0.copy(), param_array(p), u)).max() < 1e-9          # el estado inicial es un equilibrio


def test_rest_stays_at_108_and_exercise_lowers_glucose():
    p, basal = load_params("Patient_1"), basal_u_per_h("Patient_1")
    rest, run = MGIPsimPatient(p, basal), MGIPsimPatient(p, basal)
    for t in range(240):
        rest.step()
        run.step(hr=150.0 if 30 <= t < 90 else None)
    assert rest.blood_glucose == pytest.approx(108.0, abs=1e-6)
    assert run.blood_glucose < rest.blood_glucose - 3


def test_carbs_and_insulin_move_glucose_the_right_way():
    p, basal = load_params("Patient_3"), basal_u_per_h("Patient_3")
    a, b, c = (MGIPsimPatient(p, basal) for _ in range(3))
    for t in range(180):
        a.step(slow_g_min=2.0 if t < 30 else 0.0)
        b.step(slow_g_min=2.0 if t < 30 else 0.0, insulin_u_min=3.0 if t == 0 else 0.0)
        c.step(fast_g_min=2.0 if t < 30 else 0.0)
    assert a.blood_glucose > b.blood_glucose > 108.0 - 30
    assert a.blood_glucose > 140
    assert MMOL_PER_G == pytest.approx(5.5507, abs=1e-3)


def test_ac_to_hr_inverts_hr_to_ac():
    prof = HRProfile(hr_rest=60.0, hr_max=190.0)
    hr = np.array([90.0, 120.0, 150.0, 180.0])
    assert np.allclose(ac_to_hr(hr_to_ac(hr, prof), 60.0, 190.0), hr)
    assert ac_to_hr(np.array([0.0]), 60.0, 190.0)[0] == pytest.approx(60.0)


def test_world_runs_a_day_with_exercise():
    person = mgipsim_person(0)
    plan = practice_day(person, "aerobic_high", 21, QUICK)
    assert plan.actual
    tdd = 2 * person.base.basal_u_per_day
    out = run_practice_day(person, CalculatorStrategy(person.patient(rules_calculator(tdd))), plan, QUICK)
    assert np.all(np.isfinite(out.G)) and 15 < out.G.min() and out.G.max() < 600
    assert out.insulin_bolus > 0 and out.events.boluses and out.events.sessions
    s = plan.actual[0]
    assert out.ac[s.t_start:s.t_end].max() > 0 and out.ac[:s.t_start].max() == 0   # el reloj ve la sesión real
    # otro sensor: misma glucosa en sangre, otras lecturas
    w1 = person.world(plan, QUICK)
    w2 = person.world(plan, QUICK, sensor=SensorModel(noise_scale=3.0))
    assert w1.read(300) != w2.read(300) and w1.G[300] == w2.G[300]


def test_world_meals_are_slow_and_rescues_fast():
    person = mgipsim_person(1)
    plan = make_day_plan(np.random.default_rng(4), person.base, "none", seed=4)
    w = MGIPsimWorld(person.ext["params"], person.ext["basal_u_per_h"], plan, np.random.default_rng(0))
    m = plan.meals[0]
    assert w.slow[m.t] > 0 and w.fast[m.t] == 0 and w.slow.sum() == pytest.approx(sum(x.grams_true for x in plan.meals))
    w.add_carbs(300, 15.0, 20.0, "rescue")
    assert w.fast[300] == 15.0 and w.log.meals[-1][-1] == "rescue"


def test_persons_native_and_sampled_cohort():
    persons = mgipsim_persons(24)
    assert len(persons) == 24 and len({p.index for p in persons}) == 24
    assert all(p.model == "mgipsim" and p.truth is None and p.sessions == SESSION_TYPES for p in persons)
    assert persons[0].index == MGIPSIM_OFFSET and persons[0].ext["base"] == "Patient_1"
    assert persons[0].base.basal_u_per_day == pytest.approx(24 * load_demographics("Patient_1")["basal"])
    sampled = persons[21]
    assert sampled.ext["base"] == "Patient_2" and sampled.ext["params"]["kb1"] != load_params("Patient_2")["kb1"]
    assert basal_equilibrium(sampled.ext["params"]) * 60 / 1000 == pytest.approx(sampled.ext["basal_u_per_h"])
    again = mgipsim_person(21)
    assert again.ext["params"] == sampled.ext["params"]                  # la misma k da la misma persona


def test_bench_world_days_seeds_and_calculators():
    w = MGIPsimBenchWorld(n=22)
    assert len(w.subjects()) == 22 and w.label("mgipsim#0021")[1] == "mgipsim sorteado"
    days = w.days("mgipsim#0003", 3, EVAL)
    assert len(days) == 3 * len(SESSION_TYPES) and {s for s, _, _ in days} == set(SESSION_TYPES)
    seeds = [seed for s in w.subjects() for _, _, seed in w.days(s, 3, EVAL) + w.days(s, 3, TUNE)]
    assert len(seeds) == len(set(seeds))
    uva = [seed for s in UVAWorld(per_group=10).subjects() for _, _, seed in UVAWorld(per_group=10).days(s, 30, EVAL)]
    assert not set(seeds) & set(uva)
    assert w.days("mgipsim#0003", 2, EVAL, sessions=("none",)) == [d for d in w.days("mgipsim#0003", 2, EVAL)
                                                                   if d[0] == "none"]
    names = [v.name for v in bench.calculator_variants("mgipsim")]
    assert "Habitual (titulada)" in names and "Habitual (titulada)" not in [v.name for v in
                                                                             bench.calculator_variants("deichmann")]
    assert w.calc_key("mgipsim#0000", variant("Reglas 500/1800")) is None
    assert w.calc_key("mgipsim#0000", variant("Calculadora inteligente")).startswith("mgipsim#0000|inteligente|")
    assert "mgipsim" in bench.WORLDS


def test_uva_world_keeps_its_seeds_and_keys():
    """El mundo UVA/Padova, ahora sobre ExternalWorld, conserva semillas y claves (reutiliza las cachés)."""
    w = UVAWorld(per_group=1)
    assert w.subjects() == ["child#001", "adolescent#001", "adult#001"]
    assert w.days("adult#001", 2, EVAL) == [("none", 0, 730_000 + 1000 * 100), ("none", 1, 730_000 + 1000 * 100 + 1)]
    assert w.label("child#001")[1] == "child"
    assert w.calc_key("adult#001", variant("Calculadora calibrada + stock")).startswith("adult#001|calibrada_stock|")


def test_sampled_cohort_has_plausible_basals():
    from mpc.practice import MGIPSIM_BASAL_RANGE, mgipsim_sampled_params
    lo, hi = MGIPSIM_BASAL_RANGE
    basals = [24 * mgipsim_person(k).ext["basal_u_per_h"] for k in range(20, 220)]
    assert all(lo <= b <= hi for b in basals)
    # un rango estrecho obliga a volver a sortear y sigue siendo determinista
    a = mgipsim_sampled_params("Patient_4", 77, basal_range=(20.0, 22.0))
    b = mgipsim_sampled_params("Patient_4", 77, basal_range=(20.0, 22.0))
    assert a == b and 20.0 <= 24 * a[1] <= 22.0
