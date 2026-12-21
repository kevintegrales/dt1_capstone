"""Corredor común de experimentos (fase 1): cualquier estrategia de ``mpc/presets.py`` en cualquier mundo.

Ejemplos:

    # las calculadoras y el MPC elegido, 2 días por paciente y tipo de sesión, días de evaluación
    python scripts/control_mpc/bench.py --experimento base --mundo deichmann --estrategias "calculadoras;MPC mejor" --dias 2

    # lo mismo con personas UVA/Padova (la primera vez ajusta el gemelo de cada persona: tarda)
    python scripts/control_mpc/bench.py --experimento base --mundo uva --estrategias "calculadoras;MPC mejor" --dias 10

    # solo el resumen de lo ya simulado
    python scripts/control_mpc/bench.py --experimento base --reporte

    # personas del Hovorka extendido de py-mgipsim (con ejercicio): los 20 pacientes del original, 2 días por tipo
    python scripts/control_mpc/bench.py --experimento mgipsim --mundo mgipsim --estrategias "calculadoras;MPC mejor" --dias 2

    # cohorte ampliada de mGIPsim: 20 del original + 80 sorteados alrededor de ellos
    python scripts/control_mpc/bench.py --experimento mgipsim_cohorte --mundo mgipsim --cohorte-mgipsim 100 --dias 1

    # reutilizar lo ya simulado por scripts/control_mpc/mpc_experiments.py y scripts/control_mpc/uva_gemelo.py (300 y 150 días)
    python scripts/control_mpc/bench.py --experimento base --importar

Cada día simulado queda en ``resultados/<experimento>/runs.csv``. Si la corrida se corta, el mismo comando
sigue donde quedó. El resumen (``resumen.md``) compara cada estrategia contra la **mejor calculadora** de ese mundo.
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")   # un proceso por día simulado; numba en un hilo
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")   # y el álgebra lineal del ajuste del gemelo también (si no, los procesos se pisan)

import argparse  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from mpc.bench import EVAL, TUNE  # noqa: E402

WORLD_TITLE = {"deichmann": "Mundo de Deichmann", "cohorte": "Cohorte de Deichmann", "uva": "UVA/Padova",
               "mgipsim": "mGIPsim (Hovorka extendido)"}


def parse_variants(text, world):
    out = []
    for name in [x.strip() for x in text.split(";") if x.strip()]:
        out += bench.calculator_variants(world) if name == "calculadoras" else [bench.variant(name)]
    return out


def report(experiment, seeds=EVAL):
    rows = bench.load_runs(experiment)
    lines = [f"# Experimento «{experiment}»", "",
             "Generado por `scripts/control_mpc/bench.py`. Resultados **simulados**. Cada estrategia vive los mismos días; la "
             "diferencia de tiempo en rango es pareada y su intervalo remuestrea pacientes completos. ★ es la mejor "
             "calculadora de ese mundo: la de más tiempo en rango entre las que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 %.",
             "", "Metas: «sí» si además el peor paciente queda bajo 4 %; «promedio» si solo el promedio cumple. "
             "Carga realista: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día en promedio.", ""]
    for world in bench.WORLDS:
        table, n = bench.select(rows, world, seeds)
        if not table:
            continue
        patients = len({k[0] for k in next(iter(table.values()))})
        lines += [f"## {WORLD_TITLE.get(world, world)}", "", f"{n} días de {seeds} en {patients} pacientes.", ""]
        lines += bench.markdown_table(table)[0] + [""]
    path = bench.OUT / experiment / "resumen.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\n→ {path.relative_to(ROOT)}")


def main():
    for stream in (sys.stdout, sys.stderr):      # consola de Windows (cp1252): los símbolos como ★ o ≤ fallan
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--experimento", required=True, help="nombre: los resultados van a resultados/<nombre>/")
    ap.add_argument("--mundo", choices=list(bench.WORLDS), default="deichmann")
    ap.add_argument("--estrategias", default="calculadoras;MPC mejor",
                    help="nombres de mpc/presets.py separados por «;» («calculadoras» = todas las calculadoras)")
    ap.add_argument("--dias", type=int, default=2, help="días por paciente (y por tipo de sesión en deichmann y mgipsim)")
    ap.add_argument("--semillas", choices=[TUNE, EVAL], default=EVAL, help="días de ajuste o de evaluación")
    ap.add_argument("--pacientes", type=int, default=None, help="solo los primeros N (prueba rápida)")
    ap.add_argument("--por-grupo", type=int, default=5, help="uva: personas por grupo de edad (máx. 10)")
    ap.add_argument("--cohorte-mgipsim", type=int, default=20,
                    help="mgipsim: personas (las 20 del original; más de 20 agrega una cohorte sorteada)")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--minutos", type=float, default=None, help="cortar la simulación tras este tiempo")
    ap.add_argument("--reporte", action="store_true", help="no simular: solo escribir el resumen")
    ap.add_argument("--importar", action="store_true",
                    help="copiar al experimento las simulaciones de evaluación de los scripts anteriores y resumir")
    args = ap.parse_args()
    if args.importar:
        print(f"{bench.import_legacy(args.experimento)} días importados")
    elif not args.reporte:
        world_kw = {"uva": {"per_group": args.por_grupo}, "mgipsim": {"n": args.cohorte_mgipsim}}.get(args.mundo, {})
        subjects = bench.get_world(args.mundo, **world_kw).subjects()[:args.pacientes]
        bench.run_experiment(args.experimento, args.mundo, parse_variants(args.estrategias, args.mundo), args.dias,
                             seeds=args.semillas, subjects=subjects, processes=args.procesos, minutes=args.minutos,
                             world_kw=world_kw, log=lambda m: print(m, flush=True))
    report(args.experimento, args.semillas)


if __name__ == "__main__":
    main()
