"""Utilidades compartidas por las pruebas."""

import numpy as np

from t1dsim import datasets as ds
from t1dsim.bolus_calculator import bolus_units
from t1dsim.simulator import Simulator


def run_fig4(name, start, duration, ac, method="rk4"):
    """Escenario de la Fig. 4: el simulador se pausa en cada comida y la calculadora decide el bolo."""
    sim = Simulator(ds.fig4_params(), horizon=ds.FIG4_N_MINUTES, method=method)
    for tm, grams in zip(ds.FIG4_MEAL_MINUTES, ds.FIG4_MEAL_GRAMS):
        sim.add_meal(tm, grams)
    if start is not None:
        sim.add_exercise(start, start + duration, ac)
    boluses = {}
    for tm, grams in zip(ds.FIG4_MEAL_MINUTES, ds.FIG4_MEAL_GRAMS):
        sim.advance_to(tm)
        dose = float(bolus_units(grams, sim.G[0]))
        sim.add_bolus(tm, dose)
        boluses[tm] = dose
    sim.advance_to(ds.FIG4_N_MINUTES)
    return sim, boluses


def rmsd_mard(simulated, observed):
    err = np.asarray(simulated) - np.asarray(observed)
    return float(np.sqrt(np.mean(err ** 2))), float(100 * np.mean(np.abs(err) / np.asarray(observed)))
