"""Población virtual amplia para el modelo de Deichmann (entrenamiento y prueba del RL frente al MPC).

El modelo de Deichmann no tiene edad ni altura: sus parámetros fisiológicos son el **peso** (BW), la
**sensibilidad a la insulina** p3, la **efectividad de la glucosa** p1, la **glucosa basal** Gb, la **basal**
(que fija Ib) y la **respuesta al ejercicio** (b, q1, q2, q3l, q4l). Cada paciente sale de una de dos fuentes:

* **adulto**: un conjunto de los 261 estimados en el estudio de validación T1D-V1 (``params_T1D-V1_pred.csv``;
  p1, p3 y los parámetros del ejercicio varían juntos), con peso de 50 a 100 kg y basal de 0,2 a 0,4 U/kg/día;
* **niño**: uno de los 5 niños del artículo, con p1 y p3 perturbados (σ log 0,3), peso de 25 a 60 kg y basal de
  0,25 a 0,5 U/kg/día.

En los dos, Gb ~ U(100, 140) mg/dL y los carbohidratos del día ~ U(120, 250) g. Cada paciente tiene su
calculadora calibrada en su gemelo (la base del MPC y del RL) y, para los de prueba, la «calculadora inteligente»
(calibrada con la regla de 3 lecturas, topes realistas y ≤ 2 rescates al día).

Las semillas de **entrenamiento** y de **prueba** son distintas: la prueba nunca se usa para entrenar.
"""

import json
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

from mpc.config import CalculatorSettings
from mpc.virtual_patients import VirtualPatient, _consistent
from t1dsim.params import load_original, load_original_table, update

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "docs" / "experimentos_rl" / "poblacion.json"
SEEDS = {"train": 7_100_000, "test": 7_200_000}
ADULT_KEYS = ("p1", "p3", "b", "q1", "q2", "q3l", "q4l")


def make_patient(split, i):
    rng = np.random.default_rng([SEEDS[split], i])
    if rng.uniform() < 0.6:
        sets = load_original_table("T1D-V1_pred")
        row = sets[int(rng.integers(len(sets)))]
        params = load_original("T1D-V1")
        params = update(params, **{k: row[k] for k in ADULT_KEYS})
        BW, per_kg, source = rng.uniform(50, 100), rng.uniform(0.2, 0.4), "adulto"
    else:
        c = int(rng.integers(1, 6))
        params = load_original(f"patient{c}")
        params = update(params, p1=params["p1"] * float(np.exp(rng.normal(0, 0.3))),
                        p3=params["p3"] * float(np.exp(rng.normal(0, 0.3))))
        BW, per_kg, source = rng.uniform(25, 60), rng.uniform(0.25, 0.5), "niño"
    params = update(params, BW=float(BW), Gb=float(rng.uniform(100, 140)))
    basal = float(BW * per_kg)
    carbs = float(rng.uniform(120, 250))
    name = f"{split}-{i:03d}"
    return VirtualPatient(name=name, params=_consistent(params, basal), basal_u_per_day=basal, daily_carbs=carbs,
                          info={"fuente": source, "basal_por_kg": float(per_kg)})


def attributes(p):
    pr = p.params
    return {"paciente": p.name, "grupo": p.info.get("fuente", ""), "peso": pr["BW"], "p1": pr["p1"], "p3": pr["p3"],
            "Gb": pr["Gb"], "basal": p.basal_u_per_day, "basal_por_kg": p.basal_u_per_day / pr["BW"],
            "carbs_dia": p.daily_carbs, "b_ejercicio": pr["b"], "icr": p.calc.icr, "cf": p.calc.cf}


def _calibrate(task):
    split, i, smart = task
    from mpc.calibration import calibrate_calculator
    from mpc.config import SafetyConfig
    from t1dsim.test_world import TEST_SENSOR
    p = make_patient(split, i)
    calc, _ = calibrate_calculator(p)
    out = {"libre": {"icr": calc.icr, "cf": calc.cf}}
    if smart:
        real_stock = SafetyConfig(stock=True, max_injections_stock=6, max_snacks_per_day=3, snacks_exclude_rescues=True)
        sp = p.with_calc(replace(p.calc, rescue_smart=True, rescue_confirm=3, rescue_skip_rising=True))
        c2, _ = calibrate_calculator(sp, safety=real_stock, sensor=TEST_SENSOR, rescue_max=2.0)
        out["inteligente"] = {"icr": c2.icr, "cf": c2.cf}
    return f"{split}|{i}", out


def build_cache(n_train, n_test, procs=4):
    """Calibra las calculadoras de la población (en paralelo) y las guarda en ``poblacion.json``."""
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    tasks = [("test", i, True) for i in range(n_test) if f"test|{i}" not in cache]
    tasks += [("train", i, False) for i in range(n_train) if f"train|{i}" not in cache]
    with ProcessPoolExecutor(max_workers=procs, mp_context=multiprocessing.get_context("spawn")) as pool:
        for k, (key, out) in enumerate(pool.map(_calibrate, tasks)):
            cache[key] = out
            if (k + 1) % 10 == 0 or k + 1 == len(tasks):
                CACHE.parent.mkdir(parents=True, exist_ok=True)
                CACHE.write_text(json.dumps(cache, indent=0))
                print(f"  {k + 1}/{len(tasks)} calibradas", flush=True)
    return cache


def population(split, n, calc="libre", calc_over=None):
    """Los ``n`` primeros pacientes de ``split`` con su calculadora (``libre`` o ``inteligente``)."""
    cache = json.loads(CACHE.read_text())
    out = []
    for i in range(n):
        key = f"{split}|{i}"
        if key not in cache or calc not in cache[key]:
            continue
        p = make_patient(split, i)
        out.append(p.with_calc(CalculatorSettings(**cache[key][calc], **(calc_over or {}))))
    return out


if __name__ == "__main__":
    import sys
    build_cache(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 4)
