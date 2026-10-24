"""Fase 3: insulina con lápiz (bolos y basal constante), IOB y COB (pruebas I del plan)."""

import numpy as np
import pytest

from t1dsim import S, U, default_params, initial_state, simulate, update
from t1dsim.inputs import Bolus, Meal, build_inputs, meal_ra, round_to_pen, ub_from_daily_basal
from t1dsim.insulin_carbs import cob_from_meals, iob_curve, iob_from_boluses
from t1dsim.simulator import Simulator
from t1dsim.steady_state import Ib_from_ub


def test_bolus_is_one_minute_pulse_with_full_dose():
    inp = build_inputs(100, boluses=[Bolus(10, 3.0), Bolus(50, 1.5)])
    assert inp[:, U["u"]].sum() * 1.0 == pytest.approx(4.5e6)
    assert inp[10, U["u"]] == pytest.approx(3e6)


def test_pen_rounding():
    assert round_to_pen(2.3, 0.5) == 2.5
    assert round_to_pen(2.3, 1.0) == 2.0
    assert round_to_pen(2.75, 0.5) == 3.0


def test_meal_appearance_integrates_to_f_times_D():
    ra = meal_ra(3000, [0], [60e3], [0.8], [55.0])
    assert ra.sum() == pytest.approx(0.8 * 60e3, rel=1e-3)


def test_constant_mdi_basal_is_an_equilibrium():
    params = default_params()
    ub = ub_from_daily_basal(20.0)  # 20 U/día de basal de acción prolongada
    params = update(params, Ib=Ib_from_ub(ub, params), Gb=110.0)
    x0 = initial_state(params, ub=ub)
    res = simulate(x0, params, build_inputs(2880, ub=ub))
    assert np.max(np.abs(res.G[0] - 110.0)) < 0.01
    assert res.state("I")[0, -1] == pytest.approx(params["Ib"], rel=1e-6)


def test_iob_matches_model_insulin_compartments():
    params = update(default_params(), Ib=0.0)  # sin basal: x1 + x2 viene solo del bolo
    x0 = initial_state(params, ub=0.0)
    boluses = [(30, 4.0), (300, 2.0)]
    inp = build_inputs(900, boluses=[Bolus(t, u) for t, u in boluses], ub=0.0)
    res = simulate(x0, params, inp)
    model_units = (res.state("x1")[0] + res.state("x2")[0]) / 1e6
    iob = iob_curve(901, boluses, params)
    # En el minuto mismo del bolo el modelo aún no recibe el pulso (dura ese minuto); la IOB ya
    # cuenta la dosis. Desde el minuto siguiente, la diferencia es la del pulso de 1 min frente a
    # un bolo instantáneo.
    after = np.ones(901, dtype=bool)
    after[[t for t, _ in boluses]] = False
    assert np.max(np.abs(model_units - iob)[after]) < 0.015 * 4.0
    assert iob_from_boluses(30, boluses, params) == pytest.approx(4.0)
    assert np.all(np.diff(iob[31:300]) < 0)
    assert iob[-1] < 0.25 * iob[301]


def test_insulin_superposition():
    params = update(default_params(), Ib=0.0)
    x0 = initial_state(params, ub=0.0)

    def insulin(boluses):
        res = simulate(x0, params, build_inputs(600, boluses=boluses, ub=0.0))
        return res.states[0, :, [S["x1"], S["x2"], S["I"]]]

    both = insulin([Bolus(20, 3.0), Bolus(200, 2.0)])
    np.testing.assert_allclose(both, insulin([Bolus(20, 3.0)]) + insulin([Bolus(200, 2.0)]), rtol=1e-9, atol=1e-6)


def test_cob():
    meals = [(100, 60.0)]
    assert cob_from_meals(100, meals) == pytest.approx(60.0)
    assert cob_from_meals(99, meals) == 0.0
    assert cob_from_meals(100 + 600, meals) < 0.01
    # Lo que deja de estar activo es lo que aparece en la sangre
    ra = meal_ra(400, [100], [60e3], [1.0], [40.0])
    absorbed = ra[100:300].sum() / 1e3
    assert cob_from_meals(100, meals) - cob_from_meals(300, meals) == pytest.approx(absorbed, rel=0.02)


def test_simulator_observation_uses_informed_values():
    sim = Simulator(default_params(), horizon=600)
    sim.add_meal(60, 60, rows=None, informed_grams=45)  # la foto subestimó la comida
    sim.add_bolus(60, 3.0)
    sim.advance(120)
    obs = sim.observe()
    p = default_params()
    assert obs["iob"][0] == pytest.approx(iob_from_boluses(120, [(60, 3.0)], p))
    assert obs["cob"][0] == pytest.approx(cob_from_meals(120, [(60, 45.0)]))
    assert obs["last_bolus_min_ago"][0] == 60
    sim.schedule([Meal(200, 30), Bolus(200, 1.0)])
    sim.advance(200)
    assert len(sim.logs[0].meals) == 2
