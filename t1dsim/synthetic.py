"""Días sintéticos con parámetros conocidos.

Sirven para probar la personalización (¿recupera los parámetros verdaderos?) y para
demostraciones, sin usar datos de participantes.
"""

import numpy as np

from .data.schema import DayData
from .inputs import Bolus, ExerciseSession, Meal, build_inputs
from .integrate import simulate
from .sensor import SensorModel, cgm_readings
from .steady_state import Ib_from_ub, initial_states, ub_from_Ib

DEFAULT_MEALS = [(60, 45.0, 0.9, 50.0), (360, 70.0, 0.8, 60.0), (720, 60.0, 1.0, 45.0)]  # (min, g, f, tau)
DEFAULT_BOLUSES = [(55, 3.0), (355, 4.5), (715, 3.5)]


def synthetic_day(params, meals=DEFAULT_MEALS, boluses=DEFAULT_BOLUSES, sessions=(), n_minutes=1440,
                  sensor=None, seed=0, G0=None, x0=None, name="sintético", tod0=360.0, ub=None):
    """Simula un día y devuelve ``(DayData, verdad)``.

    ``meals``: [(minuto, gramos, f, tau_m)] verdaderos (el DayData solo trae minuto y gramos).
    ``sessions``: [(inicio, fin, AC, tipo)]. ``verdad`` trae la glucosa en sangre y el estado final.
    """
    sensor = sensor or SensorModel()
    ub = ub_from_Ib(params["Ib"], params) if ub is None else ub
    params = dict(params, Ib=Ib_from_ub(ub, params))
    inputs = build_inputs(n_minutes, boluses=[Bolus(t, u) for t, u in boluses],
                          meals=[Meal(t, g, f, tau) for t, g, f, tau in meals],
                          sessions=[ExerciseSession(a, b, ac, kind) for a, b, ac, kind in sessions], ub=ub, tod0=tod0)
    if x0 is None:
        x0 = initial_states(params, n=1, ub=ub, G0=G0)
    res = simulate(np.atleast_2d(x0), params, inputs)
    base = res.Gcgm[0] if sensor.delay else res.G[0]
    times, values = cgm_readings(base, sensor, seed=seed)
    ok = np.isfinite(values[0])
    ac = inputs[:, 2].copy()
    day = DayData(name=name, n_minutes=n_minutes, cgm_t=times[ok], cgm=values[0, ok],
                  boluses=list(boluses), meals=[(t, g) for t, g, _, _ in meals], ub=ub, ac=ac,
                  weight=params["BW"], sessions=[(a, b, kind) for a, b, _, kind in sessions], tod0=tod0,
                  Ib=params["Ib"])
    truth = {"params": params, "G": res.G[0], "Gcgm": res.Gcgm[0], "x_end": res.final[0],
             "meal_f": np.array([m[2] for m in meals]), "meal_tau": np.array([m[3] for m in meals])}
    return day, truth
