"""Pruebas del RL: el entorno por eventos, la máscara del escudo y que Δ = 0 reproduce la calculadora."""

import numpy as np
import pytest

pytest.importorskip("gymnasium")

from mpc.closed_loop import make_day_plan, run_day  # noqa: E402
from mpc.events import Event  # noqa: E402
from mpc.strategies import CalculatorStrategy  # noqa: E402
from mpc.virtual_patients import cohort, real_patient  # noqa: E402
from rl.agent import ACTIONS, N_ACTIONS, RLStrategy  # noqa: E402
from rl.env import RL_SAFETY, GlucoseEventEnv, cohort_calcs  # noqa: E402


def test_env_day_runs_and_reports():
    env = GlucoseEventEnv(seed=3)
    obs, _ = env.reset()
    assert obs.shape == env.observation_space.shape and np.all(np.isfinite(obs))
    done, steps = False, 0
    while not done:
        m = env.action_masks()
        assert m.shape == (N_ACTIONS,) and m.any()
        obs, r, done, _, info = env.step(env.calc_action())
        assert np.isfinite(r)
        steps += 1
    assert 30 < steps < 120      # ~50 decisiones al día (revisión cada 30 min + eventos)
    assert 0 <= info["day"]["tir"] <= 100


def test_mask_respects_event():
    p = cohort()[0].with_calc(cohort_calcs()[0])
    s = RLStrategy(p, safety=RL_SAFETY)
    s.start(360.0)
    for t in range(0, 61, 5):
        s.observe(t, 60.0)
    _, m, cands, _ = s.prepare(Event("alarm", 60))
    assert all(cands[i].dose == 0 and cands[i].delay == 0 for i in np.flatnonzero(m))
    _, m, cands, _ = s.prepare(Event("review", 60))
    assert all(cands[i].dose == 0 for i in np.flatnonzero(m))   # CGM bajo: el escudo no deja corregir


def test_delta_zero_reproduces_calculator():
    """La política «Δ = 0» (acción de la calculadora) da el mismo día que la calculadora con el mismo escudo."""
    k = 1
    p = cohort()[k].with_calc(cohort_calcs()[k])
    seed = 123
    real = real_patient(p, np.random.default_rng([seed, 1]))
    plan = make_day_plan(np.random.default_rng([seed, 2]), p, "aerobic_low", seed=seed)

    class Base(RLStrategy):
        def prepare(self, event):
            out = super().prepare(event)
            self._ev, self._out = event, out
            return out

    rl = Base(p, safety=RL_SAFETY)
    rl.policy = lambda obs, mask: rl.calc_index(rl._ev, rl._out[2], mask, rl._out[3])
    a = run_day(p, real, rl, plan)
    b = run_day(p, real, CalculatorStrategy(p, safety=RL_SAFETY), plan)
    assert a.metrics["tir_pct"] == pytest.approx(b.metrics["tir_pct"])
    assert a.insulin_bolus == pytest.approx(b.insulin_bolus)


def test_action_table():
    assert N_ACTIONS == 126 and len(set(ACTIONS)) == N_ACTIONS
