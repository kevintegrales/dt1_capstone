"""MPC: decisiones del controlador y día completo en lazo cerrado."""

from dataclasses import replace

import numpy as np

from mpc.actions import Action
from mpc.calibration import calibrate_calculator
from mpc.closed_loop import make_day_plan, run_day
from mpc.config import CalculatorSettings, MPCConfig
from mpc.events import Event
from mpc.strategies import CalculatorStrategy, MPCStrategy
from mpc.virtual_patients import VirtualPatient, cohort, real_patient
from t1dsim.inputs import ub_from_daily_basal
from t1dsim.layout import U
from t1dsim.params import default_params
from t1dsim.sensor import SensorModel
from t1dsim.simulator import Simulator
from t1dsim.steady_state import Ib_from_ub

FAST = MPCConfig(n_scenarios=12, n_certify=80)


def patient(Gb=120.0, basal=15.0, p1=None):
    params = default_params(Gb=Gb, **({"p1": p1} if p1 is not None else {}))
    params["Ib"] = float(Ib_from_ub(ub_from_daily_basal(basal), params))
    return VirtualPatient("prueba", params, basal, daily_carbs=180.0, calc=CalculatorSettings(icr=12.0, cf=40.0))


def follow(strategy, p, minutes, G0=None, bolus=None):
    """El gemelo sigue a un paciente idéntico (sensor sin ruido) durante ``minutes``."""
    world = Simulator(p.params, horizon=minutes + 600, sensor=SensorModel(noise="none"))
    world.reset(ub=ub_from_daily_basal(p.basal_u_per_day), G0=G0)
    if bolus:
        world.add_bolus(*bolus)
        strategy.estimator.add_bolus(*bolus)
        strategy.record.add_bolus(*bolus)
    for t in range(0, minutes + 1, 5):
        world.advance_to(t)
        strategy.observe(t, float(world.Gcgm_hist[0, t]), world.timeline[0, max(0, t - 5):t, U["AC"]] if t else None)
    return world


def test_waits_when_glucose_is_stable_in_range():
    p = patient()
    mpc = MPCStrategy(p, cfg=FAST)
    mpc.start(360.0, G0=120.0)
    follow(mpc, p, 60, G0=120.0)
    dec = mpc.decide(Event("review", 60))
    assert dec.action == Action() and dec.certified
    assert dec.G_nominal.min() > 100 and "Probabilidad" in dec.text


def test_corrects_persistent_hyperglycemia():
    p = patient(Gb=240.0, p1=1e-4)          # basal insuficiente: la glucosa se queda alta
    mpc = MPCStrategy(p, cfg=FAST)
    mpc.start(360.0, G0=240.0)
    follow(mpc, p, 60, G0=240.0)
    dec = mpc.decide(Event("review", 60))
    assert dec.action.dose > 0 and dec.action.carbs == 0 and dec.certified
    wait = [c for c in dec.candidates if c["dosis"] == 0 and c["carbohidratos"] == 0]
    assert not wait or wait[0]["J_min"] >= dec.J


def test_alarm_gives_carbs_and_no_insulin():
    p = patient(p1=1e-4)
    mpc = MPCStrategy(p, cfg=FAST)
    mpc.start(360.0, G0=110.0)
    follow(mpc, p, 120, G0=110.0, bolus=(0, 8.0))  # una dosis grande sin comida hace bajar la glucosa
    assert mpc.wants_alarm(120)
    dec = mpc.decide(Event("alarm", 120))
    assert dec.action.dose == 0 and dec.action.carbs > 0


def test_meal_decision_is_safe_and_fast():
    p = patient()
    mpc = MPCStrategy(p, cfg=MPCConfig())
    mpc.start(360.0, G0=120.0)
    follow(mpc, p, 30, G0=120.0)
    mpc.announce_meal(30, 60.0)
    dec = mpc.decide(Event("meal", 30, meal_grams=60.0))
    assert 0 < dec.action.dose <= 60.0 / p.calc.icr + 3
    assert dec.G_nominal.min() >= 54 and dec.certified
    assert dec.elapsed_s < 20 and dec.n_simulations >= 186 * 20


def test_fallback_flag_uses_the_calculator():
    p = patient()
    mpc = MPCStrategy(p, cfg=FAST, fallback={"no_exercise": True})
    mpc.start(360.0, G0=150.0)
    follow(mpc, p, 30, G0=150.0)
    mpc.announce_meal(30, 48.0)
    dec = mpc.decide(Event("meal", 30, meal_grams=48.0))
    assert dec.fallback and dec.action.dose == 4.0 + 1.0       # 48/12 + (150 − 120)/40 = 4.75 → 5 U


def test_closed_loop_day_same_plan_for_both_strategies():
    p = cohort()[5]
    rng = np.random.default_rng(0)
    real = real_patient(p, rng)
    plan = make_day_plan(np.random.default_rng(1), p, "aerobic_low", seed=1)
    out_calc = run_day(p, real, CalculatorStrategy(p), plan)
    out_mpc = run_day(p, real, MPCStrategy(p, cfg=FAST), plan)
    for out in (out_calc, out_mpc):
        assert out.G.shape == (1441,) and np.isfinite(out.metrics["tir_pct"])
        assert {d["evento"] for d in out.decisions} >= {"meal", "review", "bedtime", "pre_exercise"}
    assert out_calc.cgm.shape == out_mpc.cgm.shape
    np.testing.assert_allclose(out_calc.G[:plan.meals[0].t], out_mpc.G[:plan.meals[0].t], atol=20)


def test_calibration_finds_a_feasible_calculator():
    p = patient()
    calc, table = calibrate_calculator(p, sessions=("none", "aerobic_low"))
    best = [r for r in table if r["icr"] == calc.icr and r["cf"] == calc.cf][0]
    assert best["tbr70_pct"] <= 4.0
    assert len(table) >= 7
    noisy_plan = make_day_plan(np.random.default_rng(5), p, "none", seed=5)
    out = run_day(p, p.params, CalculatorStrategy(replace(p, calc=calc)), noisy_plan, sensor=SensorModel())
    assert out.metrics["tir_pct"] > 50


def test_tbr_constraint_certifies_and_explains():
    p = patient()
    mpc = MPCStrategy(p, cfg=MPCConfig(n_scenarios=12, n_certify=80, constraint="tbr"))
    mpc.start(360.0, G0=120.0)
    follow(mpc, p, 30, G0=120.0)
    mpc.announce_meal(30, 60.0)
    dec = mpc.decide(Event("meal", 30, meal_grams=60.0))
    assert dec.certified and 0 < dec.action.dose
    assert dec.p_hypo_upper < 0.04 and "Tiempo esperado bajo 70" in dec.text


def test_tbr_constraint_never_doses_when_low():
    p = patient(p1=1e-4)
    mpc = MPCStrategy(p, cfg=MPCConfig(n_scenarios=12, n_certify=80, constraint="tbr"))
    mpc.start(360.0, G0=110.0)
    follow(mpc, p, 120, G0=110.0, bolus=(0, 8.0))
    dec = mpc.decide(Event("alarm", 120))
    assert dec.action.dose == 0 and dec.action.carbs > 0


def test_meal_announced_before_eating_allows_a_pre_bolus():
    p = cohort()[5]
    plan = make_day_plan(np.random.default_rng(3), p, "none", seed=3)
    real = real_patient(p, np.random.default_rng(4))
    out = run_day(p, real, CalculatorStrategy(p), plan, announce_lead=20)
    meal_decisions = [d for d in out.decisions if d["evento"] == "meal"]
    assert [d["t"] for d in meal_decisions] == [max(0, m.t - 20) for m in plan.meals]
    assert all(d["dosis"] > 0 for d in meal_decisions)          # el bolo queda 20 min antes de comer
    same = run_day(p, real, CalculatorStrategy(p), plan)          # sin anticipación, como antes
    assert [d["t"] for d in same.decisions if d["evento"] == "meal"] == [m.t for m in plan.meals]
