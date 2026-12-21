"""Decisión M29: stock de inyecciones e ingestas, horizontes de día y de noche, ventana del objetivo,
precio sombra, presupuesto diario de hipoglicemia y experimento del gemelo oráculo."""

from dataclasses import replace

import numpy as np

from mpc.actions import Action
from mpc.closed_loop import make_day_plan, run_day
from mpc.config import CalculatorSettings, MPCConfig, SafetyConfig
from mpc.controller import MPCController
from mpc.events import Event, horizon_for, is_night
from mpc.record import PatientRecord
from mpc.rollout import RolloutResult
from mpc.shield import apply_shield
from mpc.strategies import CalculatorStrategy, MPCStrategy
from mpc.virtual_patients import cohort, real_patient
from t1dsim.config import ModelConfig
from t1dsim.params import default_params
from t1dsim.steady_state import ub_from_Ib

PARAMS = default_params()
BASAL = ub_from_Ib(PARAMS["Ib"], PARAMS) * 1440 / 1e6
CALC = CalculatorSettings(icr=10.0, cf=30.0)
STOCK = SafetyConfig(stock=True, max_injections_stock=8, max_snacks_per_day=4)


def record(tod0=360.0, cgm=250.0, t_now=600, boluses=(), carbs=()):
    rec = PatientRecord(params=PARAMS, basal_u_per_day=BASAL, tod0=tod0)
    for k in range(7):
        rec.add_cgm(t_now - 5 * (6 - k), cgm)
    for t, u in boluses:
        rec.add_bolus(t, u)
    for t, g, kind in carbs:
        rec.add_carbs(t, g, kind)
    return rec


def test_pending_meals_counts_typical_meals_not_yet_eaten():
    # 6:00 + 600 min = 16:00: falta la cena (20:00); el desayuno y el almuerzo ya pasaron
    rec = record(t_now=600)
    assert rec.pending_meals(600, (450.0, 810.0, 1200.0), 90, start_tod=360.0) == 1
    # a las 7:00 (t = 60) faltan las tres; si ya se registró el desayuno, faltan dos
    rec = record(t_now=60)
    assert rec.pending_meals(60, (450.0, 810.0, 1200.0), 90, start_tod=360.0) == 3
    rec.add_carbs(80, 40.0, "meal")
    assert rec.pending_meals(80, (450.0, 810.0, 1200.0), 90, start_tod=360.0) == 2


def test_stock_reserves_injections_for_pending_meals():
    # 16:00 con 7 bolos hoy: queda 1 del stock de 8, reservado para la cena → no se corrige
    rec = record(t_now=600, boluses=[(30 * k, 1.0) for k in range(7)])
    ev = Event("review", 600)
    res = apply_shield([Action(2.0, 0.0)], ev, rec, replace(STOCK, min_gap_correction=0), CALC)
    assert not res.allowed and "reservan" in list(res.blocked.values())[0]
    # el bolo de la cena sí se permite (usa la inyección reservada)
    res = apply_shield([Action(4.0, 0.0)], Event("meal", 600, meal_grams=40.0), rec, STOCK, CALC)
    assert res.allowed
    # con 8 bolos, una corrección ya no; el bolo de una comida nunca se bloquea (M8)
    rec.add_bolus(500, 1.0)
    res = apply_shield([Action(2.0, 0.0)], ev, rec, replace(STOCK, min_gap_correction=0), CALC)
    assert not res.allowed and "agotado" in list(res.blocked.values())[0]
    res = apply_shield([Action(4.0, 0.0)], Event("meal", 600, meal_grams=40.0), rec, STOCK, CALC)
    assert res.allowed


def test_stock_day_starts_at_six_not_midnight():
    # un bolo a las 23:00 y otro a la 1:00 cuentan en el mismo día del stock (que empieza a las 6:00)
    rec = record(tod0=360.0, t_now=1200, boluses=[(1020, 1.0), (1140, 1.0)])
    assert rec.injections_today(1200, start_tod=360.0) == 2
    assert rec.injections_today(1200) == 1   # calendario: solo el de la 1:00


def test_snack_stock_keeps_one_for_a_rescue_and_never_blocks_rescues():
    carbs = [(100 * k, 10.0, "snack") for k in range(3)]
    rec = record(cgm=120.0, t_now=400, carbs=carbs)
    res = apply_shield([Action(0.0, 10.0)], Event("review", 400), rec, STOCK, CALC)
    assert not res.allowed and "ingestas" in list(res.blocked.values())[0]
    res = apply_shield([Action(0.0, 15.0)], Event("alarm", 400), rec, STOCK, CALC)
    assert res.allowed


def test_night_horizon_applies_at_bedtime_and_night_reviews():
    cfg = replace(MPCConfig(), horizon_meal=60, horizon_review=60, horizon_night=180)
    assert horizon_for(Event("review", 0), cfg, tod_now=600.0) == 60
    assert horizon_for(Event("review", 0), cfg, tod_now=60.0) == 180
    assert horizon_for(Event("bedtime", 0), cfg, tod_now=1350.0) == 180
    assert is_night(1400.0, cfg) and is_night(300.0, cfg) and not is_night(600.0, cfg)
    # sin horizon_night, como antes: la hora de dormir va hasta las 7:00
    assert horizon_for(Event("bedtime", 0), MPCConfig(), tod_now=1350.0) == int((420 - 1350) % 1440)


def test_stats_objective_window_excess_and_projected_tail():
    G = np.full((2, 3, 301), 120.0)
    G[0, :, 1:61] = 200.0          # acción 0: 60 min a 200 al principio
    G[1, :, 200:261] = 300.0       # acción 1: 61 min a 300 al final
    res = RolloutResult(actions=[Action(), Action(1.0)], G=G, insulin=np.zeros((2, 3)), carbs=np.zeros((2, 3)),
                        rescues=np.zeros((2, 3)), G_proj=np.array([[120.0] * 3, [60.0] * 3]))
    st = res.stats()
    assert st["J"][0] == 60 and st["J"][1] == 61
    assert res.stats(window=120)["J"][1] == 0          # fuera de la ventana del objetivo
    ex = res.stats(objective="excess")["J"]
    assert ex[1] > ex[0]                               # 300 pesa más que 200
    tail = res.stats(tail=60)
    assert tail["violations"][1] == 3 and tail["violations"][0] == 0   # la cola proyectada a 60 es hipoglicemia


def test_shadow_price_grows_as_stock_runs_out():
    cfg = replace(MPCConfig(), injection_price=30.0, snack_price=30.0)
    ctrl = MPCController(cfg, STOCK, CALC)
    acts = [Action(), Action(2.0), Action(0.0, 10.0)]
    early = ctrl.prices(acts, Event("review", 600), record(t_now=600))
    late = ctrl.prices(acts, Event("review", 600), record(t_now=600, boluses=[(10 * k, 1.0) for k in range(5)]))
    assert early[0] == 0 and early[1] > 0 and early[2] > 0
    assert late[1] > early[1]


def test_daily_tbr_budget_tightens_after_a_hypo():
    p = cohort()[5]
    s = MPCStrategy(p, cfg=replace(MPCConfig(), constraint="tbr", tbr_daily_budget=True))
    s.start(360.0, G0=120.0)
    for t in range(0, 301, 5):
        s.record.add_cgm(t, 120.0)
    calm = s.tbr_limit(300)
    for t in range(305, 366, 5):
        s.record.add_cgm(t, 60.0)
    assert s.tbr_limit(365) < calm


def test_oracle_day_announces_true_grams_and_runs_with_test_world_twin():
    p = cohort()[5]
    seed = 4242
    real = real_patient(p, np.random.default_rng([seed, 1]))
    plan = make_day_plan(np.random.default_rng([seed, 2]), p, "none", seed=seed)
    calc = CalculatorStrategy(p)
    seen = []
    orig = calc.announce_meal
    calc.announce_meal = lambda t, g, **kw: (seen.append(g), orig(t, g, **kw))
    run_day(p, real, calc, plan, oracle_info=True)
    assert seen == [m.grams_true for m in plan.meals]
    # el gemelo oráculo planifica con los parámetros reales y los módulos del mundo de prueba
    mpc = MPCStrategy(replace(p, params=real), cfg=replace(MPCConfig(), constraint="tbr", n_scenarios=4, n_certify=8),
                      model_config=ModelConfig.test_world())
    mpc.start(plan.tod0, G0=120.0)
    assert mpc.estimator.config.glucagon and mpc.controller.config.circadian


def test_base_policy_does_not_count_on_snacks_the_stock_would_block():
    p = cohort()[5]
    s = MPCStrategy(p, cfg=replace(MPCConfig(), constraint="tbr"), safety=STOCK)
    s.start(360.0, G0=120.0)
    ev = Event("review", 900)                 # 21:00: la colación de las 22:30 cae en el horizonte
    assert s.base_plan(ev, 300).bedtime is not None
    for k in range(3):                         # 3 ingestas extra: con la reserva de 1, no queda stock
        s.record.add_carbs(600 + 10 * k, 10.0, "snack")
    assert s.base_plan(ev, 300).bedtime is None


# ---------------------------------------------------------------------- M30: rescates
def test_smart_rule_of_15_waits_while_glucose_rises():
    p = cohort()[5]
    smart = replace(p.calc, rescue_smart=True)
    s = CalculatorStrategy(p.with_calc(smart))
    s.start(360.0)
    s.record.add_carbs(100, 15.0, "rescue")
    for k, g in enumerate((55, 58, 61, 64)):      # 15 min después sigue bajo 70, pero sube 0,6 mg/dL/min
        s.record.add_cgm(100 + 5 * k, g)
    assert not s.wants_alarm(115)
    plain = CalculatorStrategy(p)
    plain.start(360.0)
    plain.record.carbs, plain.record.cgm = list(s.record.carbs), list(s.record.cgm)
    assert plain.wants_alarm(115)                 # la regla de siempre repite el rescate


def test_rescue_limit_enters_screen_and_certificate():
    cfg = replace(MPCConfig(), constraint="tbr", rescue_limit=0.5)
    ctrl = MPCController(cfg, SafetyConfig(), CALC)
    st = {"tbr70_mean": np.zeros(2), "tbr54_mean": np.zeros(2), "tbr70_sd": np.zeros(2), "tbr54_sd": np.zeros(2),
          "rescues_mean": np.array([0.1, 1.2]), "rescues_sd": np.zeros(2)}
    assert list(ctrl._screen(st)) == [True, False]
    assert list(ctrl._certificate(st, 200)[1]) == [True, False]


def test_rescue_budget_tightens_after_rescues():
    p = cohort()[5]
    s = MPCStrategy(p, cfg=replace(MPCConfig(), constraint="tbr", rescue_budget=3.0))
    s.start(360.0, G0=120.0)
    fresh = s.rescue_limit(300, 300)
    for k in range(3):
        s.record.add_carbs(100 + 15 * k, 15.0, "rescue")
    assert s.rescue_limit(300, 300) < fresh


def test_current_tuning_is_the_confirmed_variant(monkeypatch):
    """El ajuste R1 (R1_*) es la variante «R1 + rescates ≤ 3» confirmada en 300 días."""
    from pathlib import Path

    import numba
    # el script fija NUMBA_NUM_THREADS al importarse: se deja el valor actual para no romper las demás pruebas
    monkeypatch.setenv("NUMBA_NUM_THREADS", str(numba.config.NUMBA_NUM_THREADS))
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parent.parent / "scripts" / "control_mpc"))
    from mpc_experiments import rescue_specs
    from mpc.config import R1_CALC as CURRENT_CALC, R1_MPC as CURRENT_MPC, R1_SAFETY as CURRENT_SAFETY
    sp = next(s for s in rescue_specs() if s["name"] == "R1 + rescates ≤ 3")
    assert replace(MPCConfig(), **sp["cfg"]) == CURRENT_MPC
    assert replace(SafetyConfig(), **sp["safety"]) == CURRENT_SAFETY
    assert sp["calc_over"] == CURRENT_CALC


def test_current_tuning_is_the_final_preset():
    """El ajuste actual (CURRENT_*) es el preset «MPC final»."""
    from mpc.config import CURRENT_CALC, CURRENT_MPC, CURRENT_SAFETY
    from mpc.presets import get_preset
    p = get_preset("MPC final")
    assert p.mpc_config() == CURRENT_MPC
    assert p.safety == CURRENT_SAFETY
    assert p.calc_over == CURRENT_CALC
