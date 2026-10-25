"""Fases 7-9: residuo anaeróbico, interfaz para MPC/RL y mundo de prueba (pruebas A, API y M del plan)."""

import time

import numpy as np
import pytest

from t1dsim import ModelConfig, datasets as ds, default_params, initial_state, simulate, update
from t1dsim.anaerobic import AnaerobicLibrary, fit_session, residual_shape
from t1dsim.bolus_calculator import bolus_units
from t1dsim.inputs import build_inputs
from t1dsim.sensor import SensorModel
from t1dsim.simulator import Simulator
from t1dsim.steady_state import ub_from_Ib
from t1dsim.synthetic import synthetic_day
from t1dsim.test_world import make_test_world


# --------------------------------------------------------------------------- Fase 7
def test_residual_shape():
    t = np.arange(0, 400)
    r = residual_shape(t, 100, 160, 30.0, 50.0)
    assert np.all(r[:100] == 0) and np.all(r[100:161] == 30.0)
    assert r[210] == pytest.approx(30.0 * np.exp(-1))


@pytest.mark.parametrize("A,T", [(35.0, 60.0), (-20.0, 120.0)])
def test_anaerobic_fit_recovers_A_and_T(A, T):
    rng = np.random.default_rng(0)
    t = np.arange(0, 600, 5.0)
    resid = residual_shape(t, 200, 245, A, T) + 4.0 + rng.normal(0, 3.0, t.size)  # +4: sesgo previo
    fit = fit_session(t, resid, 200, 245)
    assert fit.A == pytest.approx(A, abs=3.0)
    assert fit.T == pytest.approx(T, rel=0.25)
    assert fit.rmse_after < fit.rmse_before


def test_anaerobic_library_samples_pairs():
    lib = AnaerobicLibrary()
    for A, T in [(30, 40), (50, 90), (10, 20)]:
        lib.add("intervals", type("F", (), {"A": A, "T": T})())
    A, T = lib.sample("intervals", np.random.default_rng(1), n=200)
    assert set(zip(A, T)) <= {(30, 40), (50, 90), (10, 20)}
    A0, T0 = lib.sample("strength", np.random.default_rng(1), n=3)
    assert np.all(A0 == 0)


def test_anaerobic_residual_only_changes_what_the_sensor_sees():
    sim = Simulator(default_params(), horizon=900)
    sim.add_meal(30, 40)
    plain = sim.get_state()
    sim.add_anaerobic(300, 345, A=40.0, T=60.0)
    sim.advance(900)
    with_res = (sim.G_hist.copy(), sim.Gcgm_hist.copy())
    sim.set_state(plain)
    sim.advance(900)
    np.testing.assert_allclose(with_res[0], sim.G_hist)          # la glucosa en sangre no cambia
    assert (with_res[1] - sim.Gcgm_hist)[0, 345] > 30             # el sensor sí ve el residuo


# --------------------------------------------------------------------------- Fase 8
def test_reconstruction_forgets_the_initial_guess():
    """Reconstrucción por simulación: partiendo de glucosas iniciales distintas, 24 h después el estado coincide."""
    params = update(default_params(), p1=0.004)
    day, _ = synthetic_day(params, sessions=[(500, 560, 4317.0, "aerobic")], sensor=SensorModel(noise="none"))
    a = Simulator.from_history(params, day, until=1440, G0=80.0)
    b = Simulator.from_history(params, day, until=1440, G0=200.0)
    assert abs(a.G[0] - b.G[0]) < 1.0
    assert a.t == 1440 and a.timeline.shape[1] >= 1440 + 600


def test_observe_does_not_leak_hidden_information():
    sim = Simulator(default_params(), horizon=600, seed=3)
    sim.add_meal(60, 70, informed_grams=50)
    sim.add_bolus(60, 3.0)
    sim.add_bolus(200, 1.0, informed_units=0.0)  # bolo no registrado
    sim.advance(240)
    obs = sim.observe()
    assert not {"G", "state", "Z", "x"} & set(obs)
    assert obs["iob"][0] < 3.0  # solo el bolo registrado
    truth = sim.truth()
    assert "G" in truth and truth["G_hist"].shape[1] == 241


def test_two_day_episode_with_decisions_every_30_min():
    sim = Simulator(default_params(), horizon=2880, seed=0, tod0=360)
    meals = {60: 45, 420: 65, 780: 55, 1500: 45, 1860: 65, 2220: 55}
    for t, g in meals.items():
        sim.add_meal(t, g)
    sim.add_exercise(600, 660, 4317.0)
    for t in range(0, 2880, 30):
        if t in meals:
            sim.add_bolus(t, float(bolus_units(meals[t], sim.observe()["cgm"][0, -1])))
        sim.advance(30)
    assert sim.t == 2880
    assert np.all(np.isfinite(sim.G_hist[0]))
    assert len(sim.logs[0].boluses) == len(meals)


def test_mpc_sized_decision_runs_fast():
    sim = Simulator(ds.fig4_params(), horizon=360)
    sim.add_meal(0, 60)
    many = sim.replicate(198 * 20)
    many.add_bolus(0, np.tile(np.arange(11), 360)[:many.N])
    t0 = time.perf_counter()
    many.advance(360)
    assert time.perf_counter() - t0 < 30.0
    assert many.G.shape == (3960,)


def test_glucose_and_open_loop_state_indices():
    assert set(Simulator.GLUCOSE_STATES) | set(Simulator.OPEN_LOOP_STATES) == set(range(14))
    assert not set(Simulator.GLUCOSE_STATES) & set(Simulator.OPEN_LOOP_STATES)


# --------------------------------------------------------------------------- Fase 9
def _basal(params, n):
    return build_inputs(n, ub=ub_from_Ib(params["Ib"], params), tod0=360)


def test_modules_off_change_nothing():
    case = ds.patient_day_case(3, 1)
    vanilla = simulate(case.x0, case.params, case.inputs).G
    explicit = simulate(case.x0, case.params, case.inputs, config=ModelConfig()).G
    assert np.array_equal(vanilla, explicit)


def test_glucagon_raises_the_nadir_after_an_excessive_bolus():
    params = default_params()
    inp = build_inputs(600, ub=ub_from_Ib(params["Ib"], params))
    inp[10, 0] += 8e6  # 8 U sin comida
    x0 = initial_state(params)
    off = simulate(x0, params, inp).G[0].min()
    on = simulate(x0, params, inp, config=ModelConfig(glucagon=True)).G[0].min()
    assert on > off + 5


def test_circadian_sensitivity_makes_a_24h_cycle():
    params = update(default_params(), circ_A=0.3)
    res = simulate(initial_state(params), params, _basal(params, 4320), config=ModelConfig(circadian=True))
    G = res.G[0]
    day3 = G[2880:4320]
    assert day3.max() - day3.min() > 5.0
    assert np.max(np.abs(G[1440:2880] - G[2880:4320])) < 0.5  # periódico tras el primer día


def test_exercise_speeds_up_insulin_absorption():
    params = default_params()
    inp = _basal(params, 300)
    inp[0, 0] += 4e6  # bolo de 4 U...
    inp[20:80, 2] = 4317.0  # ...y luego 60 min de ejercicio
    x0 = initial_state(params)
    I_off = simulate(x0, params, inp).state("I")[0]
    I_on = simulate(x0, params, inp, config=ModelConfig(exercise_absorption=True)).state("I")[0]
    assert I_on.max() > I_off.max()
    assert np.argmax(I_on) <= np.argmax(I_off)


def test_make_test_world_from_fit_and_from_ranges():
    world = make_test_world(default_params(), n=5, seed=1)
    assert len(world.params) == 5 and world.config.glucagon and world.sensor.noise_scale == 1.25
    p3 = [p["p3"] for p in world.params]
    assert np.std(p3) > 0
    sim = world.simulator(horizon=300)
    sim.add_meal(30, 50)
    sim.advance(300)
    assert sim.G.shape == (5,)
    day, _ = synthetic_day(default_params(), seed=2)
    from t1dsim.fit import FitSettings, fit_day
    fit = fit_day(day, default_params(), FitSettings(n_starts=1))
    world = make_test_world(default_params(), n=3, seed=2, fit=fit)
    assert len(world.params) == 3
