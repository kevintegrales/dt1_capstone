"""Fase 5: la versión final del MPC en otro simulador (UVA/Padova) y contra las calculadoras.

En el mundo UVA/Padova (simglucose) las personas siguen otro modelo que el del gemelo: de cada una solo se conoce su
historial de 28 días, con el que se ajusta el gemelo y se calibran las calculadoras. No hay ejercicio. Todas las
estrategias viven los mismos días, sin revisiones mientras la persona duerme. Resultados **simulados**.

Uso:  python archivo/scripts/fase5.py [--dias 4] [--por-grupo 5] [--procesos 4] [--reporte]
"""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from mpc.bench import EVAL, variant  # noqa: E402

bench.OUT = bench.ROOT / "archivo" / "experimentos_intermedios"   # estos experimentos están archivados

EXPERIMENT = "fase5/uva"
DOC = ROOT / "archivo" / "experimentos_intermedios" / "resultados_fase5.md"
QUIET = {"quiet_night": True}
NAMES = ("Reglas 500/1800", "Reglas 500/1500", "Habitual (titulada)", "Calculadora calibrada + stock",
         "Calculadora inteligente", "MPC mejor", "MPC final")


EXTRA = {   # las otras candidatas de la Fase 3, para ver cuál cambio pesa en este simulador
    "MPC mejor · TBR ≤ 6 % por decisión": dict(cfg={"tbr70_max": 0.06}),
    "MPC mejor · TBR ≤ 6 % y rescate fijo 15 g": dict(cfg={"tbr70_max": 0.06, "alarm_fixed_rescue": True}),
    "MPC mejor · rescate fijo 10 g": dict(cfg={"alarm_fixed_rescue": True}, calc={"rescue_grams": 10.0}),
}
ORDER = NAMES + tuple(EXTRA)


def variants():
    return ([variant(n, world=QUIET) for n in NAMES]
            + [variant(n, "MPC mejor", world=QUIET, **kw) for n, kw in EXTRA.items()])


def report():
    table, n = bench.select(bench.load_runs(EXPERIMENT), "uva", EVAL)
    if not table:
        return
    table = {name: table[name] for name in ORDER if name in table}
    calculators = [v.name for v in variants() if v.kind == "calc" and v.name in table]
    lines = ["# Fase 5: la versión final en UVA/Padova", "",
             "Generado por `archivo/scripts/fase5.py`. Resultados **simulados** en el simulador UVA/Padova (niños, adolescentes "
             "y adultos; sin ejercicio), días de evaluación, sin revisiones mientras la persona duerme. El gemelo y las "
             "calculadoras se ajustan solo con 28 días de historial de cada persona. ★ es la mejor calculadora: la de "
             "más tiempo en rango entre las que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 %.", "",
             "«MPC final» es el MPC mejor con rescate fijo de 15 g en la alarma (el MPC solo elige entre esperar e "
             "indicar esa cantidad). El límite de 6 % por decisión, que ayudaba en el mundo de Deichmann, aquí sube "
             "la hipoglucemia y los rescates, así que queda fuera de la versión final.", "", f"{n} días por estrategia.", ""]
    lines += bench.markdown_table(table, calculators)[0] + [""]
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {DOC.relative_to(ROOT)}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dias", type=int, default=4, help="días por persona")
    ap.add_argument("--por-grupo", type=int, default=5, help="personas por grupo de edad")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--reporte", action="store_true")
    args = ap.parse_args()
    if not args.reporte:
        bench.run_experiment(EXPERIMENT, "uva", variants(), args.dias, seeds=EVAL, processes=args.procesos,
                             world_kw={"per_group": args.por_grupo}, log=lambda m: print(m, flush=True))
    report()


if __name__ == "__main__":
    main()
