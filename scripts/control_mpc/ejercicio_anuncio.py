"""¿Sirve anunciar el ejercicio antes de la sesión? El MPC final y la calculadora inteligente, mismos días.

Cuándo se entera la estrategia de la sesión (``run_day(session_lead=...)``):

* **al inicio del día** (como en todos los experimentos anteriores): la sesión está planificada desde las 6:00;
* **45 min antes**: justo a tiempo para el evento «antes del ejercicio», pero después del bolo de la comida;
* **sin anunciar**: la estrategia solo ve la actividad que mide el reloj mientras ocurre (no hay evento
  «antes del ejercicio» ni reducción del bolo).

Qué se anuncia de la sesión, siempre al inicio del día (``run_day(session_info=...)``):

* **todo** (lo de siempre): hora, duración, tipo e intensidad minuto a minuto;
* **hora y tipo**: el tipo de los cuatro (aeróbico suave, aeróbico intenso, intervalos, fuerza); la duración y la
  intensidad son las típicas de ese tipo (``closed_loop.TYPICAL_SESSION``);
* **hora y aeróbico/intervalos/fuerza**: del aeróbico no se sabe si es suave o intenso (se supone 70 % VO₂máx, 44 min).

«Más incertidumbre»: el MPC sortea la intensidad y la duración de la sesión con desviación 0,30 en vez de 0,15.

Solo días con ejercicio (los cuatro tipos de sesión del mundo de Deichmann). Además de las métricas del día se mide la
**ventana del ejercicio**: desde que empieza la sesión real hasta 4 h después de que termina.

Uso:  python scripts/control_mpc/ejercicio_anuncio.py [--dias 10] [--semillas evaluacion] [--procesos 4] [--minutos 60]
      python scripts/control_mpc/ejercicio_anuncio.py --reporte
"""

import argparse
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")   # un hilo por proceso: los procesos ya usan todos los núcleos
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from mpc import bench  # noqa: E402
from mpc.bench import EVAL, TUNE, variant  # noqa: E402
from mpc.closed_loop import SESSION_LABELS, SESSION_TYPES  # noqa: E402

EXPERIMENT = "ejercicio/anuncio"
DOC = ROOT / "resultados" / "ejercicio" / "resultados_ejercicio_anuncio.md"
STRATEGIES = ("MPC final", "Calculadora inteligente")
LEADS = (("al inicio del día", None), ("45 min antes", 45), ("sin anunciar", "nunca"))
SESSIONS = tuple(s for s in SESSION_TYPES if s != "none")
WIDE = {"scenarios": {"exercise_intensity_log_sd": 0.30, "exercise_duration_log_sd": 0.30}}
INFO = (("hora y tipo", "hora_tipo", False), ("hora y tipo, más incertidumbre", "hora_tipo", True),
        ("hora y aeróbico/intervalos/fuerza", "hora_tipo3", False),
        ("hora y aeróbico/intervalos/fuerza, más incertidumbre", "hora_tipo3", True))


def name(strategy, label):
    return f"{strategy} · {label}"


def variants():
    return [variant(name(s, label), s, world={"session_lead": lead} if lead is not None else None)
            for s in STRATEGIES for label, lead in LEADS] + [
        variant(name(s, label), s, world={"session_info": info}, cfg=WIDE if wide else None)
        for s in STRATEGIES for label, info, wide in INFO if not (wide and s != "MPC final")]


def _mean(rs, k):
    v = [r[k] for r in rs if r[k] == r[k]]
    return float(np.mean(v)) if v else float("nan")


def report(seeds):
    rows = bench.load_runs(EXPERIMENT)
    table, n = bench.select(rows, "deichmann", seeds, names=[v.name for v in variants()])
    if not table:
        print("sin resultados")
        return
    order = [v.name for v in variants() if v.name in table]
    by_type = {}
    for (p, seed), r in next(iter(table.values())).items():
        by_type.setdefault(r["sesion"], []).append((p, seed))
    lines = ["# ¿Sirve anunciar el ejercicio antes de la sesión?", "",
             f"Generado por `scripts/control_mpc/ejercicio_anuncio.py`. Resultados **simulados** en el mundo de Deichmann "
             f"(6 pacientes, efectos ocultos del mundo de prueba), días de **{seeds}**, solo días con ejercicio: "
             f"{n} días por estrategia ({', '.join(f'{len(v)} de {SESSION_LABELS[k]}' for k, v in sorted(by_type.items()))}). "
             "Todas las variantes viven los mismos días (mismas comidas, misma sesión real, mismo ruido).", "",
             "Cuándo se entera la estrategia de la sesión: **al inicio del día** (lo de todos los experimentos "
             "anteriores; la sesión empieza 60 a 120 min después de una comida, así que el bolo de esa comida ya la "
             "considera), **45 min antes** (después del bolo de la comida, a tiempo para el evento «antes del ejercicio») y **sin anunciar** "
             "(solo la actividad que mide el reloj mientras ocurre).", "",
             "**Ventana del ejercicio**: desde que empieza la sesión real hasta 4 h después de que termina. Las "
             "diferencias son pareadas contra la misma estrategia con la sesión anunciada al inicio del día; el "
             "intervalo de 95 % remuestrea pacientes completos.", "",
             "## Resumen", "",
             "| Estrategia | TIR día | Bajo 70 día | Bajo 54 día | Rescates/día | Bolos (U/día) | "
             "TIR ventana | Bajo 70 ventana | Bajo 54 ventana | Glucosa mínima ventana | Rescates en la ventana | "
             "Días con rescate en la ventana |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for nm in order:
        rs = list(table[nm].values())
        lines.append(f"| {nm} | {_mean(rs, 'tir'):.1f} % | {_mean(rs, 'tbr70'):.1f} % | {_mean(rs, 'tbr54'):.2f} % | "
                     f"{_mean(rs, 'rescates'):.2f} | {_mean(rs, 'insulina'):.1f} | {_mean(rs, 'tir_ej'):.1f} % | "
                     f"{_mean(rs, 'tbr70_ej'):.1f} % | {_mean(rs, 'tbr54_ej'):.2f} % | {_mean(rs, 'gmin_ej'):.0f} | "
                     f"{_mean(rs, 'rescates_ej'):.2f} | {100 * np.mean([r['rescates_ej'] > 0 for r in rs]):.0f} % |")
    lines += ["", "## Diferencias contra anunciarla al inicio del día", "",
              "| Estrategia | Δ TIR día | Δ bajo 70 día | Δ bajo 70 ventana | Δ rescates en la ventana | Δ TIR ventana |",
              "|---|---|---|---|---|---|"]
    for nm in order:
        strategy = nm.split(" · ")[0]
        ref = table.get(name(strategy, LEADS[0][0]))
        if ref is None or nm == name(strategy, LEADS[0][0]):
            continue
        d = [bench.fmt_diff(bench.paired(table[nm], ref, k)) for k in ("tir", "tbr70", "tbr70_ej", "rescates_ej", "tir_ej")]
        lines.append(f"| {nm} | " + " | ".join(d) + " |")
    lines += ["", "## Por tipo de sesión: bajo 70 en la ventana del ejercicio (rescates en la ventana)", "",
              "| Estrategia | " + " | ".join(SESSION_LABELS[s] for s in SESSIONS if s in by_type) + " |",
              "|---|" + "---|" * sum(s in by_type for s in SESSIONS)]
    for nm in order:
        cells = []
        for s in SESSIONS:
            if s not in by_type:
                continue
            rs = [table[nm][k] for k in by_type[s]]
            cells.append(f"{_mean(rs, 'tbr70_ej'):.1f} % ({_mean(rs, 'rescates_ej'):.2f})")
        lines.append(f"| {nm} | " + " | ".join(cells) + " |")
    lines.append("")
    path = DOC if seeds == EVAL else DOC.with_name("resultados_ejercicio_anuncio_ajuste.md")
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {path.relative_to(ROOT)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dias", type=int, default=5, help="días por paciente y por tipo de sesión")
    ap.add_argument("--semillas", choices=[TUNE, EVAL], default=EVAL)
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--minutos", type=float, default=None, help="corta a los N minutos (se retoma con el mismo comando)")
    ap.add_argument("--reporte", action="store_true")
    args = ap.parse_args()
    if not args.reporte:
        bench.run_experiment(EXPERIMENT, "deichmann", variants(), args.dias, seeds=args.semillas, sessions=SESSIONS,
                             processes=args.procesos, minutes=args.minutos, log=lambda m: print(m, flush=True))
    report(args.semillas)


if __name__ == "__main__":
    main()
