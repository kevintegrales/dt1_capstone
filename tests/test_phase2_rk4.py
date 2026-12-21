"""Fase 2: RK4 de paso fijo vectorizado, avance por tramos y clonación (pruebas R1-R5 del plan).

R1 (RK4 contra el integrador de referencia en todos los escenarios) está cubierta en
test_phase1_vanilla.py: cada caso se compara con ambos métodos. R6 (tiempos) se mide con
scripts/gemelo/timing.py y se reporta en el documento explicativo.
"""

import numpy as np
from helpers import run_fig4

from t1dsim import datasets as ds, simulate
from t1dsim.simulator import Simulator


def test_R1_rk4_vs_odeint_high_intensity_and_depletion():
    """El caso más exigente: 180 min al 60 % (depleción) y 30 min al 90 % (alta intensidad)."""
    for idx in (4, 7, 9):
        name, start, duration, ac, _ = ds.fig4_scenarios()[idx]
        rk4, _ = run_fig4(name, start, duration, ac)
        ref, _ = run_fig4(name, start, duration, ac, method="odeint")
        assert np.max(np.abs(rk4.G_hist - ref.G_hist)) < 0.5


def test_R2_step_size():
    for case in (ds.patient_day_case(5, 2), ds.validation_case("RabasaLhoret_8")):
        g1 = simulate(case.x0, case.params, case.inputs, h=1.0).G
        g05 = simulate(case.x0, case.params, case.inputs, h=0.5).G
        assert np.max(np.abs(g1 - g05)) < 0.5


def test_R3_batch_equals_one_by_one():
    cases = [ds.patient_day_case(p, d) for p in (1, 2, 3, 4, 5) for d in (1, 2)]
    x0 = np.vstack([c.x0 for c in cases])
    inputs = np.stack([c.inputs for c in cases])
    batch = simulate(x0, [c.params for c in cases], inputs)
    for i, c in enumerate(cases):
        single = simulate(c.x0, c.params, c.inputs)
        assert np.max(np.abs(batch.G[i] - single.G[0])) < 1e-10
        assert np.max(np.abs(batch.final[i] - single.final[0])) < 1e-8


def _demo_sim():
    sim = Simulator(ds.fig4_params(), horizon=1440)
    sim.add_meal(60, 40)
    sim.add_bolus(60, 2.5)
    sim.add_exercise(240, 300, 4317.0)
    sim.add_meal(420, 60)
    sim.add_bolus(420, 3.0)
    return sim


def test_R4_advancing_in_chunks_equals_one_go():
    one = _demo_sim()
    one.advance(900)
    chunks = _demo_sim()
    for step in (1, 59, 100, 5, 235, 500):
        chunks.advance(step)
    assert chunks.t == one.t == 900
    assert np.max(np.abs(chunks.G_hist[:, :901] - one.G_hist[:, :901])) < 1e-10
    assert np.max(np.abs(chunks.x - one.x)) < 1e-8


def test_R5_clone_state_reproduces_trajectory():
    sim = _demo_sim()
    sim.advance(300)
    saved = sim.get_state()
    sim.advance(600)
    first = sim.G_hist.copy()
    sim.set_state(saved)
    assert sim.t == 300
    sim.advance(600)
    assert np.array_equal(first, sim.G_hist, equal_nan=True)  # NaN = minutos aún no simulados


def test_replicate_and_independent_rows():
    sim = _demo_sim()
    sim.advance(120)
    many = sim.replicate(4)
    assert many.N == 4
    many.add_bolus(130, [0.0, 1.0, 2.0, 3.0])  # una acción distinta por escenario
    many.advance(240)
    G = many.G_hist[:, 360]
    assert np.all(np.diff(G) < 0)  # más insulina => menos glucosa
    sim.advance(240)
    assert abs(sim.G_hist[0, 360] - G[0]) < 1e-10  # la fila sin bolo extra = el original


def test_low_glucose_is_flagged_not_stopped():
    sim = Simulator(ds.fig4_params(), horizon=600)
    sim.add_bolus(0, 15.0)  # sobredosis a propósito
    res = sim.advance(600)
    assert res.below(40.0)[0]
    assert np.all(np.isfinite(sim.G_hist[0, :601]))
    assert res.clip_count[0] == 0 or sim.G_hist[0, 600] >= 0
