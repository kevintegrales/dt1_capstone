"""Evalúa una política RL en el mundo de prueba de Deichmann, en los **mismos 300 días** que el MPC.

Mismo protocolo que ``scripts/control_mpc/mpc_experiments.py`` (semillas de evaluación 500 000 + …): 6 pacientes × 5 tipos de
día × 10 días; el paciente «real» tiene parámetros distintos del gemelo y los efectos del mundo de prueba
(glucagón, sensibilidad intradiaria, absorción acelerada por ejercicio) y otro sensor. La política nunca vio ese
mundo al entrenar.

También evalúa la **base del RL** (la calculadora calibrada en el gemelo con la regla de los 15 inteligente y el
mismo escudo; es decir, la política con Δ = 0) para medir cuánto agrega el aprendizaje.

Con ``--uva``, evalúa en las 15 personas de UVA/Padova en los mismos días que ``scripts/control_mpc/uva_gemelo.py`` (necesita la
preparación cacheada en ``datos_locales/uva_gemelo/``).

Uso:  python scripts/control_rl/rl_evaluate.py --modelo modelos_rl/v1/final --nombre "RL v1" [--dias 10] [--base] [--uva]
Escribe ``resultados/rl/runs.csv`` y ``uva_runs.csv`` (mismas columnas que las del MPC).
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import multiprocessing  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc.closed_loop import SESSION_TYPES, make_day_plan, run_day  # noqa: E402
from mpc.virtual_patients import cohort, real_patient  # noqa: E402
from rl.agent import RLStrategy, sb3_policy  # noqa: E402
from rl.env import RL_SAFETY, cohort_calcs  # noqa: E402

RUNS = ROOT / "resultados" / "rl" / "runs.csv"
EVAL_BASE = 500_000
FIELDS = ["etapa", "variante", "paciente", "k", "sesion", "dia", "seed", "tir", "tbr70", "tbr54", "tar180", "tar250",
          "cv", "insulina", "carbs", "inyecciones", "ingestas", "rescates", "inyecciones_max_dia", "decisiones",
          "certificadas", "seg_mediana", "seg_max"]

_MODEL = {}


def day_seed(base, k, j, day):
    return base + 10_000 * (k + 1) + 100 * j + day   # igual que scripts/control_mpc/mpc_experiments.py


def calc_policy_factory(strategy):
    """Política «Δ = 0»: la acción de la calculadora que permite el escudo."""
    def policy(obs, mask):
        ev = strategy._event
        _, _, cands, shield = strategy._prep
        return strategy.calc_index(ev, cands, mask, shield)
    return policy


class BaseRL(RLStrategy):
    """La base del RL: misma observación, máscara y escudo, pero siempre elige la acción de la calculadora."""

    def prepare(self, event):
        out = super().prepare(event)
        self._event, self._prep = event, out
        return out


def one_task(task):
    model_path, name, k, j, day = task
    import torch
    torch.set_num_threads(1)
    p = cohort()[k].with_calc(cohort_calcs()[k])
    seed = day_seed(EVAL_BASE, k, j, day)
    real = real_patient(p, np.random.default_rng([seed, 1]))
    stype = SESSION_TYPES[j]
    plan = make_day_plan(np.random.default_rng([seed, 2]), p, stype, seed=seed)
    if model_path == "base":
        strat = BaseRL(p, safety=RL_SAFETY)
        strat.policy = calc_policy_factory(strat)
    else:
        if model_path == "presets":   # biblioteca de presets: la política del tipo del paciente (rl/presets.py)
            from rl.presets import model_path as preset_path, preset_of
            model_path = str(ROOT / preset_path(preset_of(p.params)))
        if model_path not in _MODEL:
            from sb3_contrib import MaskablePPO
            _MODEL[model_path] = MaskablePPO.load(model_path, device="cpu")
        strat = RLStrategy(p, safety=RL_SAFETY, policy=sb3_policy(_MODEL[model_path]))
    t0 = time.time()
    out = run_day(p, real, strat, plan)
    m = out.metrics
    secs = [d["segundos"] for d in out.decisions] or [0.0]
    by_day = {}
    for d in out.decisions:
        if d["dosis"] > 0:
            cal = int((plan.tod0 + d["t"] + d["instante"] - 360) // 1440)
            by_day[cal] = by_day.get(cal, 0) + 1
    return {"etapa": "rl", "variante": name, "paciente": p.name, "k": k, "sesion": stype, "dia": day, "seed": seed,
            "tir": m["tir_pct"], "tbr70": m["tbr70_pct"], "tbr54": m["tbr54_pct"], "tar180": m["tar180_pct"],
            "tar250": m["tar250_pct"], "cv": m["cv_pct"], "insulina": out.insulin_bolus, "carbs": out.carbs_extra,
            "inyecciones": out.injections, "ingestas": out.intakes,
            "rescates": sum(1 for d in out.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0),
            "inyecciones_max_dia": max(by_day.values(), default=0), "decisiones": len(out.decisions),
            "certificadas": float("nan"), "seg_mediana": float(np.median(secs)), "seg_max": float(np.max(secs)),
            "_wall": time.time() - t0}


def evaluate(model_path, name, days=10, procs=None, write=True):
    tasks = [(model_path, name, k, j, d) for d in range(days) for k in range(len(cohort()))
             for j in range(len(SESSION_TYPES))]
    pool = ProcessPoolExecutor(max_workers=procs or os.cpu_count(), mp_context=multiprocessing.get_context("spawn"))
    rows = list(pool.map(one_task, tasks, chunksize=4))
    pool.shutdown()
    if write:
        RUNS.parent.mkdir(parents=True, exist_ok=True)
        old = list(csv.DictReader(open(RUNS, newline=""))) if RUNS.exists() else []
        old = [r for r in old if r["variante"] != name]
        with open(RUNS, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(old + rows)
    return rows


# ---------------------------------------------------------------------------- UVA/Padova
UVA_RUNS = ROOT / "resultados" / "rl" / "uva_runs.csv"
UVA_FIELDS = ["persona", "grupo", "dia", "seed", "estrategia", "tir", "tbr70", "tbr54", "tar180", "tar250", "cv",
              "insulina", "carbs", "inyecciones", "ingestas", "rescates"]


def uva_task(task):
    """Un día de una persona UVA/Padova (mismos días que scripts/control_mpc/uva_gemelo.py) con la política RL o su base.

    Como el MPC, el RL usa el gemelo ajustado al historial de la persona y la calculadora calibrada en ese gemelo."""
    model_path, name, person_name, day = task
    import torch
    torch.set_num_threads(1)
    sys.path.insert(0, str(ROOT / "scripts" / "control_mpc"))
    import uva_gemelo as ug
    from dataclasses import replace
    from mpc.practice import EVALUATION_SEED, PracticeSettings, practice_day, run_practice_day
    from rl.env import SMART3
    prep, _ = ug.prepare_person(person_name)
    person, twin = prep.person, prep.twin
    patient = twin.with_calc(replace(twin.calc, **SMART3))
    if model_path == "base":
        strat = BaseRL(patient, safety=RL_SAFETY)
        strat.policy = calc_policy_factory(strat)
    else:
        if model_path not in _MODEL:
            from sb3_contrib import MaskablePPO
            _MODEL[model_path] = MaskablePPO.load(model_path, device="cpu")
        strat = RLStrategy(patient, safety=RL_SAFETY, policy=sb3_policy(_MODEL[model_path]))
    seed = EVALUATION_SEED + 1000 * person.index + day
    plan = practice_day(person, "none", seed, PracticeSettings())
    o = run_practice_day(person, strat, plan, PracticeSettings())
    m = o.metrics
    return {"persona": person.name, "grupo": ug.group_of(person), "dia": day, "seed": seed, "estrategia": name,
            "tir": m["tir_pct"], "tbr70": m["tbr70_pct"], "tbr54": m["tbr54_pct"], "tar180": m["tar180_pct"],
            "tar250": m["tar250_pct"], "cv": m["cv_pct"], "insulina": o.insulin_bolus, "carbs": o.carbs_extra,
            "inyecciones": o.injections, "ingestas": o.intakes,
            "rescates": sum(1 for d in o.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0)}


def evaluate_uva(model_path, name, days=10, procs=None, write=True):
    sys.path.insert(0, str(ROOT / "scripts" / "control_mpc"))
    import uva_gemelo as ug
    names = [n for g in ("child", "adolescent", "adult") for n in ug.GROUPS[g][:5]]   # las 15 del MPC
    tasks = [(model_path, name, n, d) for d in range(days) for n in names]
    pool = ProcessPoolExecutor(max_workers=procs or os.cpu_count(), mp_context=multiprocessing.get_context("spawn"))
    rows = list(pool.map(uva_task, tasks, chunksize=5))
    pool.shutdown()
    if write:
        old = list(csv.DictReader(open(UVA_RUNS, newline=""))) if UVA_RUNS.exists() else []
        old = [r for r in old if r["estrategia"] != name]
        with open(UVA_RUNS, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=UVA_FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(old + rows)
    return rows


def summary(rows):
    a = {k: np.array([r[k] for r in rows], float) for k in ("tir", "tbr70", "tbr54", "tar180", "rescates", "ingestas",
                                                             "inyecciones")}
    by_p = {}
    for r in rows:
        by_p.setdefault(r.get("paciente", r.get("persona")), []).append(r["tbr70"])
    worst = max(np.mean(v) for v in by_p.values())
    return (f"TIR {a['tir'].mean():.1f} %  <70 {a['tbr70'].mean():.2f} % (peor {worst:.2f})  <54 {a['tbr54'].mean():.2f} %"
            f"  >180 {a['tar180'].mean():.1f} %  rescates {a['rescates'].mean():.2f}  colaciones "
            f"{(a['ingestas'] - a['rescates']).mean():.2f}  bolos {a['inyecciones'].mean():.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", default=None, help="ruta del modelo (sin .zip)")
    ap.add_argument("--nombre", default=None)
    ap.add_argument("--base", action="store_true", help="evaluar la base del RL (calculadora con el mismo escudo)")
    ap.add_argument("--dias", type=int, default=10)
    ap.add_argument("--procesos", type=int, default=None)
    ap.add_argument("--no-guardar", action="store_true")
    ap.add_argument("--uva", action="store_true", help="evaluar en UVA/Padova (15 personas, sin ejercicio)")
    args = ap.parse_args()
    t0 = time.time()
    if args.uva:
        if args.base:
            rows = evaluate_uva("base", "Base del RL (calculadora, Δ = 0)", args.dias, args.procesos, not args.no_guardar)
            print(f"UVA base: {summary(rows)}  [{(time.time() - t0) / 60:.1f} min]")
        if args.modelo:
            name = args.nombre or Path(args.modelo).parent.name
            path = str(ROOT / args.modelo) if not Path(args.modelo).is_absolute() else args.modelo
            rows = evaluate_uva(path, name, args.dias, args.procesos, not args.no_guardar)
            print(f"UVA {name}: {summary(rows)}  [{(time.time() - t0) / 60:.1f} min]")
        return
    if args.base:
        rows = evaluate("base", "Base del RL (calculadora, Δ = 0)", args.dias, args.procesos, not args.no_guardar)
        print(f"base: {summary(rows)}  [{(time.time() - t0) / 60:.1f} min]")
    if args.modelo:
        name = args.nombre or Path(args.modelo).parent.name
        path = args.modelo if args.modelo == "presets" or Path(args.modelo).is_absolute() else str(ROOT / args.modelo)
        rows = evaluate(path, name,
                        args.dias, args.procesos, not args.no_guardar)
        print(f"{name}: {summary(rows)}  [{(time.time() - t0) / 60:.1f} min]")


if __name__ == "__main__":
    main()
