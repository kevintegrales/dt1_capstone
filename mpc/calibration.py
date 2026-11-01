"""Calibración de la calculadora por paciente (decisión M9: línea base fuerte).

Se buscan el ICR y el CF que maximizan el tiempo en rango con TBR < 70 ≤ 4 %, simulando la
calculadora en lazo cerrado sobre el **gemelo nominal** (el modelo del planificador, sin los
efectos del mundo de prueba y con el sensor del planificador). Se usan días de calibración
(con y sin ejercicio) generados con semillas distintas de las de la evaluación.

Punto de partida: las reglas clínicas del 500 y del 1800, ICR = 500/TDD y CF = 1800/TDD, con
TDD ≈ 2 × basal diaria. Primero se recorre el ICR con el CF inicial y luego el CF con el
mejor ICR (grillas geométricas amplias, porque los pacientes difieren mucho).
"""

from dataclasses import replace

import numpy as np

from t1dsim.config import VANILLA
from t1dsim.metrics import glycemic_metrics
from t1dsim.sensor import SensorModel

from .closed_loop import make_day_plan, run_day
from .strategies import CalculatorStrategy

ICR_FACTORS = (0.15, 0.2, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0)
CF_FACTORS = (0.35, 0.5, 0.7, 1.0, 1.4, 2.0, 2.8)
CALIBRATION_SESSIONS = ("none", "aerobic_low", "aerobic_high", "intervals")
CALIBRATION_SEED = 10_000


def _score(outcomes, tbr_max=4.0, rescue_max=None):
    G = np.concatenate([o.G for o in outcomes])
    m = glycemic_metrics(G)
    m["rescates_dia"] = float(np.mean([sum(1 for d in o.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0)
                                       for o in outcomes]))
    feasible = m["tbr70_pct"] <= tbr_max and (rescue_max is None or m["rescates_dia"] <= rescue_max)
    return (feasible, m["tir_pct"] if feasible else -m["tbr70_pct"] - 10 * m["rescates_dia"]), m


def _days(patient, calc, plans, worlds=None, config=VANILLA, sensor=None, safety=None):
    strat = CalculatorStrategy(patient.with_calc(calc), safety=safety)
    worlds = worlds or [patient.params] * len(plans)
    return [run_day(patient, w, strat, plan, config=config, sensor=sensor or SensorModel())
            for w, plan in zip(worlds, plans)]


def calibrate_calculator(patient, sessions=CALIBRATION_SESSIONS, seed=CALIBRATION_SEED, tbr_max=4.0, worlds=None,
                         config=VANILLA, sensor=None, safety=None, rescue_max=None):
    """Devuelve (CalculatorSettings calibrado, tabla de lo probado).

    Por defecto se calibra en el gemelo nominal. Con ``worlds`` (parámetros de pacientes, uno por
    día de calibración), ``config`` y ``sensor`` se calibra en otro mundo: p. ej. en el paciente
    real del mundo de prueba (calculadora oráculo del experimento del gemelo oráculo).
    ``safety``: escudo de la calculadora (p. ej. con stock de inyecciones). ``rescue_max``: además del
    tiempo bajo 70, a lo más estos rescates al día en promedio (M32).
    """
    tdd = 2.0 * patient.basal_u_per_day
    icr0, cf0 = 500.0 / tdd, 1800.0 / tdd
    plans = [make_day_plan(np.random.default_rng([seed, i]), patient, s, seed=seed + i) for i, s in enumerate(sessions)]
    table = []

    def evaluate(icr, cf):
        calc = replace(patient.calc, icr=round(icr, 1), cf=round(cf, 1))
        key, m = _score(_days(patient, calc, plans, worlds, config, sensor, safety), tbr_max, rescue_max)
        table.append({"icr": calc.icr, "cf": calc.cf, **{k: m[k] for k in ("tir_pct", "tbr70_pct", "tar180_pct")}})
        return key, calc

    best_key, best = max((evaluate(icr0 * f, cf0) for f in ICR_FACTORS), key=lambda kc: kc[0])
    for f in CF_FACTORS:
        key, calc = evaluate(best.icr, cf0 * f)
        if key > best_key:
            best_key, best = key, calc
    return best, table
