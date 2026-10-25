"""MPC: acciones, calculadora con Riddell, escudo, Clopper–Pearson y rollout por lotes."""

import numpy as np
import pytest
from scipy.stats import beta

from mpc.actions import Action, enumerate_actions
from mpc.calculator import bolus_units, pre_exercise_carbs, riddell_reduction
from mpc.config import CalculatorSettings, MPCConfig, SafetyConfig, ScenarioSettings
from mpc.controller import clopper_pearson_upper
from mpc.events import Event, PlannedSession, horizon_for
from mpc.record import PatientRecord
from mpc.rollout import BasePlan, hypo_events, rollout
from mpc.scenarios import PlanningProblem, sample_scenarios
from mpc.shield import apply_shield
from t1dsim.exercise_hr import vo2pct_to_ac
from t1dsim.inputs import ub_from_daily_basal
from t1dsim.layout import U
from t1dsim.params import default_params
from t1dsim.simulator import Simulator
from t1dsim.steady_state import ub_from_Ib

CFG = MPCConfig()
CALC = CalculatorSettings(icr=10.0, cf=30.0)
SAFE = SafetyConfig()
PARAMS = default_params()
BASAL = ub_from_Ib(PARAMS["Ib"], PARAMS) * 1440 / 1e6


def record_with(cgm, t_now, boluses=(), carbs=(), sessions=()):
    rec = PatientRecord(params=PARAMS, basal_u_per_day=BASAL)
    for k, v in enumerate(cgm):  # lecturas cada 5 min terminando en t_now
        rec.add_cgm(t_now - 5 * (len(cgm) - 1 - k), v)
    for t, u in boluses:
        rec.add_bolus(t, u)
    for t, g, kind in carbs:
        rec.add_carbs(t, g, kind)
    for s in sessions:
        rec.add_session(s)
    return rec


# ---------------------------------------------------------------- acciones y eventos
def test_action_counts_match_the_proposal():
    assert len(enumerate_actions("review", CFG)) == 66                  # 11 dosis × 6 porciones
    meal = enumerate_actions("meal", CFG)
    assert len(meal) == 198 - 2 * 6                                     # sin repetir dosis 0 con δ = 15 y 30
    assert {a.delay for a in meal} == {0, 15, 30}
    alarm = enumerate_actions("alarm", CFG)
    assert len(alarm) == 6 and all(a.dose == 0 for a in alarm)
    assert Action().is_wait and "esperar" in Action().describe()
    assert "en 15 min" in Action(3, 0, 15).describe()


def test_horizons_by_event():
    session = PlannedSession(600, 660, 3000.0)
    assert horizon_for(Event("meal", 100), CFG, 420.0) == 300
    assert horizon_for(Event("pre_exercise", 555, session=session), CFG, 900.0) == 660 - 555 + 240
    assert horizon_for(Event("bedtime", 990), CFG, 1350.0) == 510        # 22:30 → 7:00
    assert horizon_for(Event("alarm", 0), CFG, 0.0) == 180
    # una sesión dentro del horizonte lo alarga hasta su fin + 4 h
    assert horizon_for(Event("meal", 500), CFG, 0.0, [session]) == 660 - 500 + 240


# ---------------------------------------------------------------- calculadora
def test_riddell_table():
    assert riddell_reduction(25, 30) == 0.25 and riddell_reduction(25, 60) == 0.50
    assert riddell_reduction(50, 30) == 0.50 and riddell_reduction(50, 60) == 0.75
    assert riddell_reduction(75, 30) == 0.75 and riddell_reduction(75, 60) == 0.75
    assert riddell_reduction(85, 30) == 0.0
    assert riddell_reduction(50, 30, kind="intervals") == 0.0 and riddell_reduction(30, 60, kind="strength") == 0.0


def test_bolus_formula():
    calc = CalculatorSettings(icr=10.0, cf=30.0, target=120.0, step=0.5)
    assert bolus_units(60, 120, 0, calc) == 6.0
    assert bolus_units(60, 180, 0, calc) == 8.0          # + (180 − 120)/30
    assert bolus_units(60, 180, 1.5, calc) == 6.5        # − IOB
    assert bolus_units(60, 120, 0, calc, reduction=0.5) == 3.0
    assert bolus_units(0, 60, 2.0, calc) == 0.0          # nunca negativo
    assert bolus_units(0, np.nan, 0, calc) == 0.0        # sin lectura no corrige
    np.testing.assert_array_equal(bolus_units([30, 60], [120, 150], [0, 0], calc), [3.0, 7.0])


def test_pre_exercise_carbs():
    assert pre_exercise_carbs(80) == 15 and pre_exercise_carbs(100) == 10 and pre_exercise_carbs(150) == 0


# ---------------------------------------------------------------- Clopper–Pearson y eventos de hipoglicemia
def test_clopper_pearson():
    assert clopper_pearson_upper(0, 200) == pytest.approx(1 - 0.05 ** (1 / 200), rel=1e-9)   # ≈ 1.49 %
    assert clopper_pearson_upper(0, 60) < 0.05 < clopper_pearson_upper(0, 50)              # hacen falta ~60
    assert clopper_pearson_upper(3, 200) == pytest.approx(beta.ppf(0.95, 4, 197))
    assert clopper_pearson_upper(4, 200) < 0.05 < clopper_pearson_upper(5, 200)
    assert clopper_pearson_upper(20, 20) == 1.0


def test_hypo_event_needs_15_minutes():
    g = np.full(100, 120.0)
    g[10:24] = 65.0                     # 14 min bajo 70
    assert not hypo_events(g, 70, 15) and hypo_events(g, 70, 1)
    g[24] = 65.0                        # 15 min
    assert hypo_events(g, 70, 15)


# ---------------------------------------------------------------- escudo
def _shield(event, rec):
    acts = enumerate_actions(event.kind, CFG)
    return apply_shield(acts, event, rec, SAFE, CALC)


def test_shield_low_or_falling_blocks_corrections():
    res = _shield(Event("review", 300), record_with([85, 85, 85], 300))
    assert all(a.dose == 0 for a in res.allowed) and any(a.carbs > 0 for a in res.allowed)
    assert any("bajo o bajando" in why for why in res.blocked.values())
    falling = _shield(Event("review", 300), record_with([200, 185, 170, 155, 140], 300))
    assert all(a.dose == 0 for a in falling.allowed)
    high = _shield(Event("review", 300), record_with([220, 222, 224], 300))
    assert any(a.dose > 0 for a in high.allowed)


def test_shield_gap_between_corrections():
    rec = record_with([220, 222, 224], 300, boluses=[(240, 2.0)])
    assert all(a.dose == 0 for a in _shield(Event("review", 300), rec).allowed)
    rec = record_with([220, 222, 224], 400, boluses=[(240, 2.0)])
    assert any(a.dose > 0 for a in _shield(Event("review", 400), rec).allowed)


def test_shield_meal_with_low_glucose_allows_only_the_carb_part():
    rec = record_with([85, 85, 85], 300)
    res = _shield(Event("meal", 300, meal_grams=60), rec)
    assert max(a.dose for a in res.allowed) == 6.0      # 60 g / ICR 10
    assert any(a.delay == 30 for a in res.allowed)


def test_shield_caps_iob_injections_and_extra_carbs():
    cap = SAFE.max_iob_fraction_of_basal * BASAL
    frac = record_with([250], 300, boluses=[(150, 1.0)]).iob(300)     # IOB que deja 1 U de hace 150 min
    rec = record_with([250, 250, 250], 300, boluses=[(150, (cap - 1.0) / frac)])
    res = _shield(Event("review", 300), rec)
    assert max(a.dose for a in res.allowed) <= 1.0
    # el tope de IOB no limita el bolo de una comida
    assert max(a.dose for a in _shield(Event("meal", 300, meal_grams=60), rec).allowed) > 1.0
    many = record_with([250, 250, 250], 300, boluses=[(t, 1.0) for t in range(0, 160, 20)])
    assert all(a.dose == 0 for a in _shield(Event("review", 300), many).allowed)
    eaten = record_with([120, 120, 120], 300, carbs=[(100, 50.0, "snack")])
    allowed = {a.carbs for a in _shield(Event("review", 300), eaten).allowed}
    assert 10.0 in allowed and 15.0 not in allowed
    alarm = _shield(Event("alarm", 300), eaten)          # los rescates nunca se bloquean
    assert {a.carbs for a in alarm.allowed} == set(CFG.carb_options)


def test_shield_after_anaerobic_session():
    strength = PlannedSession(200, 260, 1000.0, kind="strength")
    rec = record_with([230, 230, 230], 300, sessions=[strength])
    assert all(a.dose == 0 for a in _shield(Event("review", 300), rec).allowed)
    rec = record_with([320, 320, 320], 300, sessions=[strength])
    doses = [a.dose for a in _shield(Event("review", 300), rec).allowed]
    assert 0 < max(doses) <= 0.5 * (320 - 120) / 30 + 1e-9


# ---------------------------------------------------------------- rollout
def _problem(sim, H, base_plan=None):
    sim._ensure(sim.t + H)
    base = sim.timeline[0, sim.t:sim.t + H].copy()
    return PlanningProblem(t0=sim.t, horizon=H, x0=sim.x[0].copy(), cov=None, d0=0.0, params=sim.params(0),
                           base_inputs=base, base_plan=base_plan)


def _nominal(problem, n=1):
    st = ScenarioSettings(sample_state=False)
    return sample_scenarios(problem, n, np.random.default_rng(0), st)


def test_rollout_without_base_policy_equals_the_simulator():
    sim = Simulator(PARAMS, horizon=400)
    sim.add_meal(0, 50)
    sim.advance(60)
    problem = _problem(sim, 240)
    res = rollout([Action(3.0, 0, 15)], _nominal(problem), problem, CALC, CFG, base_policy=False)
    ref = sim.select([0])
    ref.add_bolus(75, 3.0)
    ref.advance(240)
    np.testing.assert_allclose(res.G[0, 0], ref.G_hist[0, 60:301], atol=1e-9)


def test_rollout_common_random_numbers_and_rescue():
    sim = Simulator(default_params(p1=1e-4), horizon=400)   # sin efectividad de la glucosa: no sube sola
    sim.reset(G0=62.0)
    problem = _problem(sim, 180)
    scen = sample_scenarios(problem, 8, np.random.default_rng(1), ScenarioSettings(sample_state=False))
    res = rollout([Action(), Action(), Action(0, 15)], scen, problem, CALC, CFG)
    np.testing.assert_array_equal(res.G[0], res.G[1])            # misma acción, mismos escenarios
    assert (res.rescues[0] >= 1).all() and (res.carbs[0] >= 15).all()
    assert res.rescues[2].sum() < res.rescues[0].sum()            # comer ahora evita rescates después


def test_rollout_base_policy_corrects_later():
    sim = Simulator(PARAMS, horizon=600)
    sim.reset(G0=280.0, ub=ub_from_daily_basal(BASAL))
    plan = BasePlan(reviews=[30, 60, 90], last_bolus=-np.inf)
    problem = _problem(sim, 300, plan)
    cfg = MPCConfig(base_corrections=True)
    res = rollout([Action()], _nominal(problem), problem, CALC, cfg)
    assert res.insulin[0, 0] > 0                                   # la calculadora corrige en una revisión
    assert rollout([Action()], _nominal(problem), problem, CALC, CFG).insulin[0, 0] == 0   # por defecto, no
    off = rollout([Action()], _nominal(problem), problem, CALC, cfg, base_policy=False)
    assert res.G[0, 0, -1] < off.G[0, 0, -1]


def test_scenarios_nominal_first_and_meal_uncertainty():
    sim = Simulator(PARAMS, horizon=400)
    sim.add_meal(0, 60)
    problem = _problem(sim, 240)
    problem.meals = [(0, 60.0, 1.0, 40.0)]
    scen = sample_scenarios(problem, 50, np.random.default_rng(3), ScenarioSettings(sample_state=False))
    np.testing.assert_allclose(scen.inputs[0], problem.base_inputs, atol=1e-9)  # escenario 0 = nominal
    total = scen.inputs[:, :, U["Ra"]].sum(axis=1)
    assert total.std() / total.mean() > 0.1
    assert np.all(scen.params[:, 0] > 0)


def test_scenario_exercise_variation():
    sim = Simulator(PARAMS, horizon=400)
    ac = float(vo2pct_to_ac(50))
    session = PlannedSession(60, 120, ac)
    sim.add_exercise(60, 120, ac)
    problem = _problem(sim, 300)
    problem.sessions = [session]
    scen = sample_scenarios(problem, 30, np.random.default_rng(4), ScenarioSettings(sample_state=False))
    work = scen.inputs[:, :, U["AC"]].sum(axis=1)
    assert work[0] == pytest.approx(ac * 60)
    assert work.std() > 0


def test_injection_cap_never_blocks_a_meal_bolus():
    full = record_with([150, 150, 150], 600, boluses=[(t, 1.0) for t in range(0, 400, 50)])
    assert full.injections_today(600) == SAFE.max_injections_per_day
    meal = _shield(Event("meal", 600, meal_grams=60), full)
    assert max(a.dose for a in meal.allowed) >= 6.0
    assert all(a.dose == 0 for a in _shield(Event("review", 600), full).allowed)


def test_no_micro_corrections_near_target():
    rec = record_with([140, 140, 140], 300)
    assert all(a.dose == 0 for a in _shield(Event("review", 300), rec).allowed)


def test_rollout_stats_time_below_70_and_54():
    from mpc.rollout import RolloutResult

    G = np.full((1, 2, 101), 120.0)
    G[0, 0, 1:21] = 60.0          # escenario 0: 20 de 100 min bajo 70 (ninguno bajo 54)
    G[0, 1, 1:11] = 50.0          # escenario 1: 10 min bajo 70 y bajo 54
    st = RolloutResult([Action()], G, np.zeros((1, 2)), np.zeros((1, 2)), np.zeros((1, 2))).stats()
    assert st["tbr70_mean"][0] == pytest.approx((0.20 + 0.10) / 2)
    assert st["tbr54_mean"][0] == pytest.approx((0.0 + 0.10) / 2)
    assert st["tbr70_sd"][0] == pytest.approx(np.std([0.2, 0.1], ddof=1))
