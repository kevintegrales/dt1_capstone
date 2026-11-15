"""Comidas anticipadas (fase 3): escenarios con comidas habituales aún no anunciadas y días con comidas irregulares."""

import numpy as np

from mpc.bench import DeichmannWorld, patient_calc, variant
from mpc.closed_loop import irregular_meals, make_day_plan
from mpc.config import CalculatorSettings, MPCConfig, ScenarioSettings
from mpc.rollout import BasePlan, rollout
from mpc.actions import Action
from mpc.scenarios import ExpectedMeal, PlanningProblem, sample_scenarios
from mpc.virtual_patients import hupa_0027
from t1dsim.inputs import build_inputs, ub_from_daily_basal
from t1dsim.layout import U
from t1dsim.simulator import Simulator


def _problem(expected):
    p = hupa_0027()
    sim = Simulator(p.params, horizon=400)
    sim.reset(ub=ub_from_daily_basal(p.basal_u_per_day))
    base = build_inputs(300, ub=ub_from_daily_basal(p.basal_u_per_day))
    return PlanningProblem(t0=0, horizon=300, x0=sim.x[0].copy(), cov=None, d0=0.0, params=p.params, base_inputs=base,
                           base_plan=BasePlan(), expected_meals=expected), p


def test_expected_meal_enters_scenarios_with_probability_and_gets_a_bolus():
    meal = ExpectedMeal(t=60, t_sd=20, t_max=120, grams=60, grams_log_sd=0.2, prob=0.7)
    problem, p = _problem([meal])
    scen = sample_scenarios(problem, 400, np.random.default_rng(0), ScenarioSettings())
    t_m, grams = scen.expected[0]
    assert t_m[0] == 60 and grams[0] == 60                    # nominal: llega a su hora con sus gramos
    assert 0.6 < np.mean(t_m >= 0) < 0.8                      # presente en ≈ 70 % de los escenarios
    assert np.all(t_m[t_m >= 0] % 15 == 0) and t_m[t_m >= 0].max() <= 120
    ra = scen.inputs[:, :, U["Ra"]].sum(axis=1)
    assert np.all(ra[t_m < 0] == 0) and np.all(ra[t_m >= 0] > 0)

    none, _ = _problem([])
    scen0 = sample_scenarios(none, 20, np.random.default_rng(0), ScenarioSettings())
    scen1 = sample_scenarios(problem, 20, np.random.default_rng(0), ScenarioSettings())
    calc, cfg = CalculatorSettings(icr=10.0, cf=40.0), MPCConfig()
    r0 = rollout([Action()], scen0, none, calc, cfg)
    r1 = rollout([Action()], scen1, problem, calc, cfg)
    assert np.all(r0.insulin == 0)
    here = scen1.expected[0][0] >= 0
    assert np.all(r1.insulin[0][here] > 0) and np.all(r1.insulin[0][~here] == 0)   # bolo solo donde hay comida


def test_irregular_meals_keep_the_rest_of_the_day():
    p = hupa_0027()
    plan = make_day_plan(np.random.default_rng([5, 2]), p, "aerobic_low", seed=5)
    same = irregular_meals(plan, np.random.default_rng(1), skip=0.0, shift_sd=0.0)
    assert [(m.t, m.grams_true) for m in same.meals] == [(m.t, m.grams_true) for m in plan.meals]
    counts = []
    for i in range(200):
        new = irregular_meals(plan, np.random.default_rng(i), skip=0.12, shift_sd=40.0)
        counts.append(len(new.meals))
        assert new.actual == plan.actual and all(m.t % 5 == 0 for m in new.meals)
        assert len({m.t for m in new.meals}) == len(new.meals)
    assert 0.80 < np.mean(counts) / 3 < 0.95


def test_world_learns_meal_slots_and_rescue_per_weight():
    w = DeichmannWorld()
    slots = w.meal_slots(5, (("shift_sd", 40.0), ("skip", 0.12)))
    assert len(slots) == 3 and all(0.5 < s.prob < 0.95 for s in slots)
    assert patient_calc(CalculatorSettings(), {"rescue_g_per_kg": 0.3}, 35.0).rescue_grams == 10.0
    v = variant("x", "MPC mejor", cfg={"anticipate_meals": True}, world={"meals": {"skip": 0.12, "shift_sd": 40.0}})
    assert dict(v.world)["meals"] == (("shift_sd", 40.0), ("skip", 0.12))
