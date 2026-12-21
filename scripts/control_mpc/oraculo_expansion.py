"""Expansión del experimento del gemelo oráculo (M29): con el MPC actual y como fronteras TIR–hipoglicemia.

El oráculo original (``scripts/control_mpc/mpc_experiments.py``, etapa «oraculo») se corrió con el MPC de M26 (``REF``),
antes de los ajustes M29–M30. Aquí se repite en 90 días (6 pacientes × 5 tipos de sesión × 3 días, semillas de evaluación;
los 30 del día 0 son los mismos del oráculo original) con dos preguntas:

1. **Oráculo con el MPC actual.** Niveles O0–O3 con el «MPC final» (``mpc.config.CURRENT_MPC``,
   ``CURRENT_SAFETY`` y ``CURRENT_CALC``). ¿Sigue siendo cierto que un modelo perfecto no le sube el TIR?
2. **Fronteras.** Comparar puntos (TIR, tiempo bajo 70) con riesgos distintos no dice qué estrategia es mejor.
   Cada estrategia se corre con varios niveles de agresividad y se traza su curva TIR contra tiempo bajo 70:
   * MPC final O0 (gemelo nominal) y O1 (el gemelo es el paciente real): límite de tiempo bajo 70 por decisión
     ``tbr70_max`` ∈ {2, 4, 8, 12} % (y bajo 54, un cuarto de eso);
   * calculadora calibrada en el gemelo (calc-O0) y en el paciente real del día (calc-O1): dosis × k,
     k ∈ {0,8; 0,9; 1; 1,1; 1,25} (ICR y CF divididos por k).
   Si la curva del oráculo queda sobre la del gemelo, el modelo sí vale algo aunque en un punto no se note.

Cada día simulado se guarda en ``resultados/oraculo/runs.csv`` (se puede cortar y retomar).

Uso:  python scripts/control_mpc/oraculo_expansion.py [--procesos 4] [--solo 1|2] [--reporte]
"""
import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import multiprocessing  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import asdict  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT))

import mpc_experiments as mx  # noqa: E402
from mpc.closed_loop import SESSION_TYPES  # noqa: E402
from mpc.config import CURRENT_CALC, CURRENT_MPC, CURRENT_SAFETY, MPCConfig, SafetyConfig  # noqa: E402

OUT = ROOT / "resultados" / "oraculo"
RUNS = OUT / "runs.csv"
CALIB = OUT / "calibracion.json"   # calculadoras «oráculo» de los días nuevos (las del día 0 están en mx.CALIB)
PATIENTS = range(6)
DAYS = 3                                   # días por paciente y tipo de sesión (el día 0 = los 30 del oráculo original)
TBR_LEVELS = (0.02, 0.04, 0.08, 0.12)      # límite de tiempo bajo 70 por decisión (MPC final: 0,04)
DOSE_FACTORS = (0.8, 0.9, 1.0, 1.1, 1.25)  # calculadora: dosis × k


def _diff(obj, default):
    """Campos de un dataclass que difieren del valor por defecto (como dict, para ``mx.spec``)."""
    d0 = asdict(default)
    return {k: v for k, v in asdict(obj).items() if k != "scenarios" and v != d0[k]}


FINAL_CFG = _diff(CURRENT_MPC, MPCConfig())
FINAL_SAFETY = _diff(CURRENT_SAFETY, SafetyConfig())


def mpc_final(name, oracle, tbr70=0.04):
    cfg = {**FINAL_CFG, "tbr70_max": tbr70, "tbr54_max": tbr70 / 4.0}
    return mx.spec(name, cfg=cfg, safety=FINAL_SAFETY, oracle=oracle,
                   calc="oracle_day" if oracle >= 1 else "nominal", calc_over=CURRENT_CALC)


def calc(name, oracle_calc, k):
    sp = mx.spec(name, "calc", calc="oracle_day" if oracle_calc else "nominal")
    sp["dose_k"] = k
    return sp


def specs_exp1():
    return [mpc_final(f"MPC final-O{o}", o) for o in range(4)]


def specs_exp2():
    out = []
    for t in TBR_LEVELS:
        if t == 0.04:
            continue  # ya está en la expansión 1
        for o in (0, 1):
            out.append(mpc_final(f"MPC final-O{o} · TBR {round(100 * t)} %", o, t))
    for o in (0, 1):
        for k in DOSE_FACTORS:
            out.append(calc(f"calc-O{o} · dosis ×{k:g}", o, k))
    return out


def load_runs():
    if not RUNS.exists():
        return []
    with open(RUNS, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for key in mx.FIELDS:
            if key not in ("etapa", "variante", "paciente", "sesion"):
                r[key] = float(r[key])
    return rows


def calibrations(processes):
    """Calculadora calibrada en el paciente real de cada día (la usan calc-O1 y el MPC oráculo)."""
    calib = json.loads(mx.CALIB.read_text(encoding="utf-8"))
    if CALIB.exists():
        calib.update(json.loads(CALIB.read_text(encoding="utf-8")))
    need = [(k, mx.day_seed(mx.EVAL_BASE, k, j, d)) for d in range(DAYS) for k in PATIENTS for j in range(len(SESSION_TYPES))]
    todo = [(k, s) for k, s in need if f"oracle_day|{s}" not in calib]
    if todo:
        print(f"calibrando {len(todo)} calculadoras oráculo", flush=True)
        own = json.loads(CALIB.read_text(encoding="utf-8")) if CALIB.exists() else {}
        with ProcessPoolExecutor(max_workers=processes, mp_context=multiprocessing.get_context("spawn")) as pool:
            futs = {pool.submit(mx.calibrate_task, ("oracle_day", k, {}, s)): s for k, s in todo}
            for f in as_completed(futs):
                own[f"oracle_day|{futs[f]}"] = f.result()[2]
        OUT.mkdir(parents=True, exist_ok=True)
        CALIB.write_text(json.dumps(own, indent=1), encoding="utf-8")
        calib.update(own)
    return calib


def run(specs, processes):
    calib = calibrations(processes)
    done = {(r["variante"], int(r["seed"])) for r in load_runs()}
    tasks = []
    for day in range(DAYS):
        for k in PATIENTS:
            for j in range(len(SESSION_TYPES)):
                seed = mx.day_seed(mx.EVAL_BASE, k, j, day)
                for sp in specs:
                    if (sp["name"], seed) in done:
                        continue
                    c = dict(calib[f"oracle_day|{seed}"] if sp["calc"] == "oracle_day" else calib[f"nominal|libre|{k}"])
                    kd = sp.get("dose_k", 1.0)
                    c = {"icr": round(c["icr"] / kd, 2), "cf": round(c["cf"] / kd, 2)}
                    tasks.append(("expansion", sp, k, j, day, mx.EVAL_BASE, c))
    print(f"{len(specs)} estrategias; faltan {len(tasks)} días simulados", flush=True)
    if not tasks:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    new = not RUNS.exists()
    t0 = time.time()
    with open(RUNS, "a", newline="", encoding="utf-8") as fh, \
            ProcessPoolExecutor(max_workers=processes, mp_context=multiprocessing.get_context("spawn")) as pool:
        w = csv.DictWriter(fh, fieldnames=mx.FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        # Primero los MPC (caros), así el tiempo restante se estima bien
        tasks.sort(key=lambda t: t[1]["kind"] != "mpc")
        futs = [pool.submit(mx.one_task, t) for t in tasks]
        for i, f in enumerate(as_completed(futs)):
            try:
                row = f.result()
            except Exception as exc:  # una simulación que falla no detiene el resto
                print(f"  error: {exc!r}", flush=True)
                continue
            w.writerow(row)
            fh.flush()
            if (i + 1) % 10 == 0 or i + 1 == len(tasks):
                el = time.time() - t0
                print(f"  {i + 1}/{len(tasks)} ({el / 60:.0f} min; faltan ~{el / (i + 1) * (len(tasks) - i - 1) / 60:.0f})",
                      flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--solo", choices=["1", "2"], default=None)
    ap.add_argument("--reporte", action="store_true")
    args = ap.parse_args()
    if not args.reporte:
        specs = []
        if args.solo != "2":
            specs += specs_exp1()
        if args.solo != "1":
            specs += specs_exp2()
        run(specs, args.procesos)
    from oraculo_expansion_reporte import report
    report()


if __name__ == "__main__":
    main()
