"""Sesiones anunciadas que no ocurren o se mueven de hora: el MPC final con anuncio completo, solo hora y tipo, y sin
anuncio, en los mismos días con ejercicio de ``scripts/control_mpc/ejercicio_anuncio.py``.

Desvíos de la sesión real respecto de la anunciada (``closed_loop.deviate_session``; lo que sabe el MPC no cambia):

* **no ocurre**: la persona no hace la sesión y no avisa;
* **se atrasa** de 60 a 120 min;
* **se adelanta** de 45 a 75 min.

La referencia «se cumple» son las mismas variantes del experimento ``ejercicio/anuncio`` (los mismos días). La ventana
del ejercicio va desde que empieza la sesión real (o la anunciada, si no ocurre) hasta 4 h después de que termina.

Uso:  python scripts/control_mpc/ejercicio_desvios.py [--dias 5] [--procesos 4]
      python scripts/control_mpc/ejercicio_desvios.py --reporte
"""

import argparse
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")   # un hilo por proceso: los procesos ya usan todos los núcleos
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import numpy as np  # noqa: E402

import ejercicio_anuncio as A  # noqa: E402
from mpc import bench  # noqa: E402
from mpc.bench import EVAL, variant  # noqa: E402
from mpc.closed_loop import SESSION_LABELS  # noqa: E402

EXPERIMENT = "ejercicio/desvios"
DOC = ROOT / "resultados" / "ejercicio" / "resultados_ejercicio_desvios.md"
MPC = "MPC final"
# (etiqueta, nombre de la variante en ejercicio/anuncio, cambios al mundo)
ANNOUNCE = (("todo", A.name(MPC, "al inicio del día"), {}),
            ("hora y tipo", A.name(MPC, "hora y tipo"), {"session_info": "hora_tipo"}),
            ("sin anunciar", A.name(MPC, "sin anunciar"), {"session_lead": "nunca"}))
DEVIATIONS = (("no ocurre", "no_ocurre"), ("se atrasa 1–2 h", "se_atrasa"), ("se adelanta 45–75 min", "se_adelanta"))
OK = "se cumple"
METRICS = (("tbr70_ej", "Bajo 70 ventana", "{:.1f} %"), ("tbr54_ej", "Bajo 54 ventana", "{:.2f} %"),
           ("rescates_ej", "Rescates ventana", "{:.2f}"), ("tar180_ej", "Sobre 180 ventana", "{:.1f} %"),
           ("tir", "TIR día", "{:.1f} %"), ("tbr70", "Bajo 70 día", "{:.1f} %"), ("rescates", "Rescates/día", "{:.2f}"),
           ("alarmas_noche", "Despertares/noche", "{:.2f}"))


def name(label, dev):
    return f"{MPC} · {label} · {dev}"


def variants():
    return [variant(name(label, dev), MPC, world={**w, "deviation": d}) for dev, d in DEVIATIONS
            for label, _, w in ANNOUNCE]


def load_table():
    """{(anuncio, desvío): {(paciente, semilla): fila}} en los días que tienen todas las combinaciones."""
    rows = bench.load_runs(EXPERIMENT)
    table, _ = bench.select(rows, "deichmann", EVAL, names=[v.name for v in variants()])
    base, _ = bench.select(bench.load_runs(A.EXPERIMENT), "deichmann", EVAL, names=[n for _, n, _ in ANNOUNCE])
    out = {}
    for label, ref, _ in ANNOUNCE:
        if ref in base:
            out[(label, OK)] = base[ref]
        for dev, _ in DEVIATIONS:
            if name(label, dev) in table:
                out[(label, dev)] = table[name(label, dev)]
    if not out:
        return {}, 0
    for rs in out.values():   # el experimento anterior no guardó «sobre 180»: es lo que queda fuera de 70–180 y bajo 70
        for r in rs.values():
            if r["tar180_ej"] != r["tar180_ej"]:
                r["tar180_ej"] = 100.0 - r["tir_ej"] - r["tbr70_ej"]
    shared = set.intersection(*(set(v) for v in out.values()))
    return {k: {d: v[d] for d in shared} for k, v in out.items()}, len(shared)


def _mean(rs, k):
    v = [r[k] for r in rs if r[k] == r[k]]
    return float(np.mean(v)) if v else float("nan")


def report():
    table, n = load_table()
    if not table:
        print("sin resultados")
        return
    devs = [OK] + [d for d, _ in DEVIATIONS]
    lines = ["# Sesiones anunciadas que no ocurren o se mueven de hora", "",
             f"Generado por `scripts/control_mpc/ejercicio_desvios.py`. Resultados **simulados**: MPC final en el mundo de Deichmann "
             f"(6 pacientes), días de evaluación con ejercicio, {n} días por combinación (los mismos días en todas). La "
             "sesión se anuncia a las 6:00 (todo, o solo hora y tipo) o no se anuncia; después la sesión real se cumple, "
             "no ocurre, se atrasa de 60 a 120 min o se adelanta de 45 a 75 min. El MPC no se entera del cambio: solo ve "
             "lo que mide el reloj. La ventana va desde que empieza la sesión real (la anunciada si no ocurre) hasta 4 h "
             "después de que termina. Diferencias pareadas; el intervalo de 95 % remuestrea pacientes.", ""]
    for key, title, fmt in METRICS:
        lines += [f"## {title}", "", "| Anuncio | " + " | ".join(devs) + " |", "|---|" + "---|" * len(devs)]
        for label, _, _ in ANNOUNCE:
            cells = [fmt.format(_mean(table[(label, d)].values(), key)) if (label, d) in table else "—" for d in devs]
            lines.append(f"| {label} | " + " | ".join(cells) + " |")
        lines.append("")
    lines += ["## Diferencia contra «sin anunciar» con el mismo desvío (bajo 70 en la ventana; rescates en la ventana)", "",
              "| Anuncio | " + " | ".join(devs) + " |", "|---|" + "---|" * len(devs)]
    for label, _, _ in ANNOUNCE[:2]:
        cells = []
        for d in devs:
            a, b = table.get((label, d)), table.get(("sin anunciar", d))
            cells.append("—" if a is None or b is None else
                         f"{bench.fmt_diff(bench.paired(a, b, 'tbr70_ej'))}; {bench.fmt_diff(bench.paired(a, b, 'rescates_ej'))}")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    lines += ["", "## Por tipo de sesión: bajo 70 en la ventana", ""]
    keys = next(iter(table.values()))
    for d in devs:
        lines += [f"**{d}**", "", "| Anuncio | " + " | ".join(SESSION_LABELS[s] for s in A.SESSIONS) + " |",
                  "|---|" + "---|" * len(A.SESSIONS)]
        for label, _, _ in ANNOUNCE:
            rs = table[(label, d)]
            cells = [f"{_mean([r for k, r in rs.items() if keys[k]['sesion'] == s], 'tbr70_ej'):.1f} %" for s in A.SESSIONS]
            lines.append(f"| {label} | " + " | ".join(cells) + " |")
        lines.append("")
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {DOC.relative_to(ROOT)}")


def figure():
    """Bajo 70 y sobre 180 en la ventana del ejercicio, por desvío y anuncio."""
    import _style as st
    st.FIG_DIR = ROOT / "resultados" / "ejercicio" / "figuras"
    st.setup()
    plt = st.plt
    table, _ = load_table()
    devs = [OK] + [d for d, _ in DEVIATIONS]
    colors = (st.SEQ[11], st.SEQ[7], st.SEQ[2])
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    w, x = 0.26, np.arange(len(devs))
    for ax, (key, title) in zip(axes, (("tbr70_ej", "Bajo 70 mg/dL en la ventana (%)"),
                                       ("tar180_ej", "Sobre 180 mg/dL en la ventana (%)"))):
        for i, ((label, _, _), c) in enumerate(zip(ANNOUNCE, colors)):
            vals = [_mean(table[(label, d)].values(), key) for d in devs]
            ax.bar(x + (i - 1) * w, vals, w * 0.92, color=c, label=label, zorder=2)
            for xi, v in zip(x + (i - 1) * w, vals):
                ax.text(xi, v + 0.5, f"{v:.0f}", ha="center", va="bottom", fontsize=6.5, color=st.INK2)
        ax.set_title(title, loc="left")
        ax.set_xticks(x)
        ax.set_xticklabels(["se cumple", "no ocurre", "se atrasa\n1–2 h", "se adelanta\n45–75 min"])
        ax.margins(y=0.12)
        ax.grid(axis="x", visible=False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, title="Anuncio a las 6:00:", title_fontsize=7.5, loc="lower center", ncol=3,
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    st.save(fig, "ejercicio_desvios.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dias", type=int, default=5, help="días por paciente y por tipo de sesión")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--reporte", action="store_true")
    ap.add_argument("--figura", action="store_true")
    args = ap.parse_args()
    if args.figura:
        figure()
        return
    if not args.reporte:
        bench.run_experiment(EXPERIMENT, "deichmann", variants(), args.dias, seeds=EVAL, sessions=A.SESSIONS,
                             processes=args.procesos, log=lambda m: print(m, flush=True))
    report()


if __name__ == "__main__":
    main()
