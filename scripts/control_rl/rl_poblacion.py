"""RL frente al MPC y las calculadoras en una **población amplia** (``rl/population.py``), en dos mundos de Deichmann.

* **original**: el paciente «real» es el modelo de Deichmann del artículo, con parámetros distintos del gemelo
  (incertidumbre del ajuste) y el sensor de siempre; solo falla la estimación del paciente.
* **modificado**: el mundo de prueba (glucagón, sensibilidad intradiaria, absorción acelerada por ejercicio, otro
  sensor), igual que en la evaluación del MPC.

Por paciente de prueba: 5 tipos de día × ``--dias``. Las mismas semillas para todas las estrategias. Se guarda
cada día con los atributos del paciente (peso, p1, p3, Gb, basal, …) para ver dónde gana o pierde cada estrategia.

Uso:  python scripts/control_rl/rl_poblacion.py --pacientes 60 --dias 2 --estrategias "..." [--mundos original,modificado]
Escribe ``resultados/rl/poblacion_runs.csv`` (se reanuda si se corta).
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import multiprocessing  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

RUNS = Path(os.environ.get("RL_POB_RUNS", ROOT / "resultados" / "rl" / "poblacion_runs.csv"))
SEED_BASE = 8_000_000
BEST_MPC = "MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2"
MODELS = {"RL v1": "modelos_rl/v1/final", "RL v2": "modelos_rl/v2/final", "RL v3": "modelos_rl/v3/final", "RL v4": "modelos_rl/v4/final", "RL v1-K": "modelos_rl/v1k/final"}
DEFAULT = ["Reglas 500/1800", "Calculadora inteligente", "Base del RL", "MPC R1 (M30)", BEST_MPC, "RL v1", "RL v2"]
FIELDS = ["mundo", "estrategia", "paciente", "grupo", "peso", "p1", "p3", "Gb", "basal", "basal_por_kg", "carbs_dia",
          "b_ejercicio", "sesion", "dia", "seed", "tir", "tbr70", "tbr54", "tar180", "tar250", "cv", "insulina",
          "carbs", "inyecciones", "ingestas", "rescates"]
_MODEL = {}


def strategy(name, i, patient_libre, patient_smart):
    from mpc.config import SafetyConfig
    from mpc.practice import rules_calculator
    from mpc.presets import PRESETS, grid_presets
    from mpc.strategies import CalculatorStrategy, MPCStrategy
    from rl.agent import RLStrategy, sb3_policy
    from rl.env import RL_SAFETY, SMART3
    import mpc_experiments as mx
    if name == "Reglas 500/1800":
        c = rules_calculator(2.0 * patient_libre.basal_u_per_day, 500.0, 1800.0)
        return CalculatorStrategy(patient_libre.with_calc(c)), patient_libre
    if name == "Calculadora inteligente":
        real_stock = SafetyConfig(stock=True, max_injections_stock=6, max_snacks_per_day=3, snacks_exclude_rescues=True)
        return CalculatorStrategy(patient_smart, safety=real_stock), patient_smart
    base = patient_libre.with_calc(replace(patient_libre.calc, **SMART3))
    if name == "Base del RL":
        from rl_evaluate import BaseRL, calc_policy_factory
        s = BaseRL(base, safety=RL_SAFETY)
        s.policy = calc_policy_factory(s)
        return s, base
    if name.startswith("RL"):
        if name == "RL presets":   # la política del tipo del paciente, elegida con el p1 y el p3 de su gemelo
            from rl.presets import model_path, preset_of
            path = str(ROOT / model_path(preset_of(patient_libre.params)))
        else:
            path = str(ROOT / MODELS[name])
        if path not in _MODEL:
            from sb3_contrib import MaskablePPO
            _MODEL[path] = MaskablePPO.load(path, device="cpu")
        return RLStrategy(base, safety=RL_SAFETY, policy=sb3_policy(_MODEL[path])), base
    p = {**PRESETS, **{g.name: g for g in grid_presets()}}[name]
    pt = patient_libre.with_calc(replace(patient_libre.calc, **p.calc_over))
    return MPCStrategy(pt, cfg=p.mpc_config(), safety=p.safety, anaerobic=mx.anaerobic_library(5000 + i)), pt


def one_task(task):
    world, name, i, j, day = task
    import torch
    torch.set_num_threads(1)
    from mpc.closed_loop import SESSION_TYPES, make_day_plan, run_day
    from mpc.virtual_patients import real_patient
    from rl.population import attributes, make_patient, population
    from t1dsim.config import VANILLA
    from t1dsim.sensor import SensorModel
    libre = population("test", i + 1)[-1]
    smart = population("test", i + 1, calc="inteligente")[-1]
    assert libre.name == make_patient("test", i).name
    strat, pt = strategy(name, i, libre, smart)
    seed = SEED_BASE + 1000 * i + 10 * j + day
    real = real_patient(libre, np.random.default_rng([seed, 1]), modules=(world == "modificado"))
    plan = make_day_plan(np.random.default_rng([seed, 2]), libre, SESSION_TYPES[j], seed=seed)
    kw = {} if world == "modificado" else {"config": VANILLA, "sensor": SensorModel()}
    out = run_day(pt, real, strat, plan, **kw)
    m = out.metrics
    att = attributes(libre)
    att.pop("icr"), att.pop("cf")
    return {"mundo": world, "estrategia": name, **att, "sesion": SESSION_TYPES[j], "dia": day, "seed": seed,
            "tir": m["tir_pct"], "tbr70": m["tbr70_pct"], "tbr54": m["tbr54_pct"], "tar180": m["tar180_pct"],
            "tar250": m["tar250_pct"], "cv": m["cv_pct"], "insulina": out.insulin_bolus, "carbs": out.carbs_extra,
            "inyecciones": out.injections, "ingestas": out.intakes,
            "rescates": sum(1 for d in out.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pacientes", type=int, default=60)
    ap.add_argument("--dias", type=int, default=2)
    ap.add_argument("--estrategias", default=";".join(DEFAULT))
    ap.add_argument("--mundos", default="modificado,original")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    args = ap.parse_args()
    t0 = time.time()
    done = set()
    if RUNS.exists():
        done = {(r["mundo"], r["estrategia"], r["paciente"], int(r["seed"])) for r in csv.DictReader(open(RUNS))}
    names = [n for n in args.estrategias.split(";") if n]
    names = [n for n in names if not n.startswith("RL") or n == "RL presets" or (ROOT / (MODELS[n] + ".zip")).exists()]
    tasks = []
    for day in range(args.dias):           # por día primero: si se corta, todas las estrategias tienen los mismos días
        for i in range(args.pacientes):
            for j in range(5):
                for w in args.mundos.split(","):
                    for n in names:
                        if (w, n, f"test-{i:03d}", SEED_BASE + 1000 * i + 10 * j + day) not in done:
                            tasks.append((w, n, i, j, day))
    print(f"{len(tasks)} días por simular ({', '.join(names)})", flush=True)
    new = not RUNS.exists()
    fh = open(RUNS, "a", newline="")
    w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
    if new:
        w.writeheader()
    with ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn")) as pool:
        futs = [pool.submit(one_task, t) for t in tasks]
        for k, f in enumerate(as_completed(futs)):
            w.writerow(f.result())
            if (k + 1) % 100 == 0:
                fh.flush()
                print(f"[{(time.time() - t0) / 60:5.1f} min] {k + 1}/{len(tasks)}", flush=True)
    fh.close()
    print(f"listo en {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
