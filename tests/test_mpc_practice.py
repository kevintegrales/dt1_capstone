"""Validación «como en la práctica» (decisión M27) y persona del modelo UVA/Padova."""

from dataclasses import replace

import numpy as np
import pytest

from mpc.calculator import CalculatorPolicy, bolus_units
from mpc.closed_loop import make_day_plan, run_day
from mpc.events import Event
from mpc.practice import (PracticeSettings, fit_twin, history, make_persons, practice_day, rules_calculator,
                          run_practice_day, scaled, titrate, to_daydata, uva_persons)
from mpc.record import PatientRecord
from mpc.strategies import CalculatorStrategy
from mpc.uva_padova import UVAPadovaPatient, UVAPadovaWorld, basal_u_per_min, load_params, load_quest
from mpc.virtual_patients import cohort

QUICK = PracticeSettings(persons_per_base=1, titration_weeks=1, history_days=3, fit_window_days=3, fit_starts=1)


@pytest.fixture(scope="module")
def person():
    return make_persons(cohort()[5:6], QUICK)[0]   # HUPA-0027 · A


def test_persons_are_fixed_and_reproducible(person):
    again = make_persons(cohort()[5:6], QUICK)[0]
    assert again.params == person.params
    assert person.truth["p3"] != cohort()[5].params["p3"]       # no es el paciente base
    # El mismo plan da el mismo día (mismos parámetros del día y mismo sensor)
    plan = practice_day(person, "none", 123, QUICK)
    a = person.world(plan, QUICK).read(60)
    b = person.world(practice_day(person, "none", 123, QUICK), QUICK).read(60)
    assert a == b


def test_rules_calculator_uses_500_and_1800_without_exercise_rules():
    calc = rules_calculator(50.0)
    assert calc.icr == pytest.approx(10.0) and calc.cf == pytest.approx(36.0)
    assert rules_calculator(50.0, cf_rule=1500.0).cf == pytest.approx(30.0)
    assert not calc.riddell and not calc.pre_exercise_snack
    record = PatientRecord(params=cohort()[0].params, basal_u_per_day=10.0, tod0=360.0)
    action, _ = CalculatorPolicy(calc).decide(Event("pre_exercise", 0), record, 80.0)
    assert action.carbs == 0.0


def test_scaled_multiplies_the_dose():
    calc = rules_calculator(40.0)
    base = float(bolus_units(60.0, 200.0, 0.0, replace(calc, step=0.01)))
    double = float(bolus_units(60.0, 200.0, 0.0, replace(scaled(calc, 2.0), step=0.01)))
    assert double == pytest.approx(2 * base, rel=0.02)


def test_to_daydata_keeps_only_what_would_be_logged(person):
    plan = practice_day(person, "none", 7, QUICK)
    plan.hidden_snacks = [(300, 20.0)]
    out = run_practice_day(person, CalculatorStrategy(person.patient(rules_calculator(40.0))), plan, QUICK)
    day = to_daydata(out, plan, person, np.random.default_rng(0), log_time_sd=0.0)
    logged = dict(day.meals)
    for m in plan.meals:
        assert logged[m.t] == m.grams_announced            # gramos anunciados, no los verdaderos
    assert 300 not in logged                                 # la colación no anunciada no queda
    assert day.boluses == [(int(t), float(u)) for t, u in out.events.boluses if t < plan.n_minutes]
    assert day.cgm.size == plan.n_minutes // 5 + 1 and day.ac.size == plan.n_minutes


def test_titration_history_and_twin_fit(person):
    calc, visits = titrate(person, QUICK)
    assert len(visits) == 1 and visits[0]["factor"] == 1.0
    hist = history(person, calc, QUICK)
    assert len(hist.days) == 3 and hist.tdd > person.base.basal_u_per_day
    twin, detail = fit_twin(person, hist.days, QUICK)
    assert detail["ventanas"] == 1 and detail["rmsd"] < 30.0
    assert 0.3 < detail["p3"] / person.truth["p3"] < 3.0      # del orden correcto, sin conocer la verdad
    assert twin.params["p3"] == pytest.approx(detail["p3"])


def test_uva_padova_matches_simglucose_reference():
    """Valores de la copia del modelo, verificada contra simglucose 0.2.11 (diferencia 0 en 3 pacientes)."""
    p = UVAPadovaPatient(load_params("adult#001"))
    basal = basal_u_per_min(p.p)
    ref = {120: 184.479125, 480: 177.362416, 1000: 121.019603, 1440: 101.471945}
    got = {}
    for t in range(1440):
        cho = 60 if t in (60, 400) else (30 if t == 800 else 0)
        ins = basal + (6.0 if t in (55, 395) else 0) + (3.0 if t == 900 else 0)
        p.step(cho, ins)
        if t + 1 in ref:
            got[t + 1] = p.subcutaneous_glucose
    for t, v in ref.items():
        assert got[t] == pytest.approx(v, abs=1e-4)


def test_uva_padova_world_runs_a_day_and_refuses_exercise():
    person = uva_persons()[0]
    q = load_quest("adult#001")
    assert person.base.daily_carbs == pytest.approx((q["TDI"] - person.base.basal_u_per_day) * q["CR"], abs=1)
    plan = practice_day(person, "none", 11, QUICK)
    out = run_practice_day(person, CalculatorStrategy(person.patient(rules_calculator(q["TDI"]))), plan, QUICK)
    assert np.all(np.isfinite(out.G)) and 40 < out.G.min() and out.G.max() < 400
    assert out.insulin_bolus > 0 and out.events.boluses
    with pytest.raises(ValueError):
        exercise = make_day_plan(np.random.default_rng(1), person.base, "aerobic_low", seed=1)
        UVAPadovaWorld(person.uva, exercise, np.random.default_rng(0))


def test_run_day_accepts_another_world():
    """run_day solo usa la interfaz del mundo: con el mismo mundo da lo mismo que por defecto."""
    p = cohort()[0]
    plan = make_day_plan(np.random.default_rng(3), p, "none", seed=3)
    from mpc.closed_loop import SimWorld
    a = run_day(p, p.params, CalculatorStrategy(p), plan)
    b = run_day(p, None, CalculatorStrategy(p), plan, world=SimWorld(p, p.params, plan))
    assert np.array_equal(a.G, b.G) and np.array_equal(a.cgm, b.cgm)
