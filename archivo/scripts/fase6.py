"""Fase 6: la versión final del MPC en una cohorte grande de pacientes virtuales, en tres perfiles de ejercicio.

Los pacientes se sortean alrededor de los seis de siempre (otra sensibilidad, peso, basal, glucosa basal y
carbohidratos) y se reparten en tres perfiles: sedentario (sin ejercicio), moderado (ejercicio la mitad de los días)
y activo (ejercicio casi todos los días). Cada día tiene los efectos ocultos del mundo de prueba y no hay revisiones
mientras la persona duerme. Resultados **simulados**.

Uso:  python archivo/scripts/fase6.py [--pacientes 96] [--dias 3] [--procesos 4] [--reporte]

Costo: calibrar las calculadoras toma unos 13 min de un núcleo por paciente y cada día de MPC, cerca de 90 s. Con
4 núcleos, 96 pacientes × 3 días son unas 7 h; 300 pacientes, unas 22 h. Los pacientes son los mismos al agrandar la
cohorte (el paciente i no depende del total), así que se puede partir chico y seguir después. Se puede
cortar y retomar: lo ya simulado queda en archivo/experimentos_intermedios/fase6/cohorte/runs.csv.
"""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from mpc.bench import EVAL, PROFILES, variant  # noqa: E402

bench.OUT = bench.ROOT / "archivo" / "experimentos_intermedios"   # estos experimentos están archivados

EXPERIMENT = "fase6/cohorte"
DOC = ROOT / "archivo" / "experimentos_intermedios" / "resultados_fase6.md"
NAMES = ("Reglas 500/1800", "Calculadora inteligente", "MPC final")


def variants():
    return [variant(n, world={"quiet_night": True}) for n in NAMES]


def section(rows, title):
    table, n = bench.select(rows, "cohorte", EVAL)
    if not table:
        return []
    table = {name: table[name] for name in NAMES if name in table}
    patients = len({r["paciente"] for r in rows})
    calculators = [v.name for v in variants() if v.kind == "calc" and v.name in table]
    return [f"## {title}", "", f"{patients} pacientes, {n} días por estrategia.", ""] + \
        bench.markdown_table(table, calculators)[0] + [""]


def report():
    rows = bench.load_runs(EXPERIMENT)
    if not rows:
        return
    lines = ["# Fase 6: cohorte de pacientes virtuales", "",
             "Generado por `archivo/scripts/fase6.py`. Resultados **simulados**: pacientes sorteados alrededor de los seis del "
             "mundo de prueba, días de evaluación con sus efectos ocultos, sin revisiones mientras la persona duerme. "
             "Las calculadoras se calibran por paciente. ★ es la mejor calculadora: la de más tiempo en rango entre las "
             "que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 %. «Peor paciente» es el de más tiempo bajo 70 de la cohorte.", "",
             "Perfiles: sedentario, sin ejercicio; moderado, ejercicio la mitad de los días; activo, ejercicio el 85 % "
             "de los días.", ""]
    lines += section(rows, "Toda la cohorte")
    for profile in PROFILES:
        lines += section([r for r in rows if r["grupo"] == profile], f"Perfil {profile}")
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {DOC.relative_to(ROOT)}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pacientes", type=int, default=96)
    ap.add_argument("--dias", type=int, default=3, help="días por paciente")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--reporte", action="store_true")
    args = ap.parse_args()
    if not args.reporte:
        bench.run_experiment(EXPERIMENT, "cohorte", variants(), args.dias, seeds=EVAL, processes=args.procesos,
                             world_kw={"n": args.pacientes}, log=lambda m: print(m, flush=True))
    report()


if __name__ == "__main__":
    main()
