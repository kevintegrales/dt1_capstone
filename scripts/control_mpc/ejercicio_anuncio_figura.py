"""Figura del documento «¿Sirve anunciar el ejercicio?»: bajo 70 en la ventana del ejercicio por tipo de sesión.

Uso:  python scripts/control_mpc/ejercicio_anuncio_figura.py   (lee resultados/ejercicio/anuncio/runs.csv)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import numpy as np  # noqa: E402

import _style as st  # noqa: E402

st.FIG_DIR = ROOT / "resultados" / "ejercicio" / "figuras"
import ejercicio_anuncio as E  # noqa: E402
from mpc import bench  # noqa: E402
from mpc.closed_loop import SESSION_LABELS  # noqa: E402

COLORS = {"al inicio del día": st.RAMP3[2], "45 min antes": st.RAMP3[1], "sin anunciar": st.RAMP3[0]}
# Qué se anuncia (al inicio del día): de más a menos información, una sola tonalidad de oscura a clara
INFO = (("al inicio del día", "todo", st.SEQ[11]), ("hora y tipo", "hora y tipo", st.SEQ[8]),
        ("hora y aeróbico/intervalos/fuerza", "hora y aeróbico/intervalos/fuerza", st.SEQ[5]),
        ("sin anunciar", "nada", st.SEQ[2]))


def info_figure():
    """Bajo 70 en la ventana según qué se anuncia de la sesión."""
    plt = st.plt
    rows = bench.load_runs(E.EXPERIMENT)
    table, _ = bench.select(rows, "deichmann", bench.EVAL, names=[v.name for v in E.variants()])
    keys = next(iter(table.values()))
    by_type = {s: [k for k, r in keys.items() if r["sesion"] == s] for s in E.SESSIONS}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
    w = 0.2
    x = np.arange(len(E.SESSIONS))
    for ax, strategy in zip(axes, E.STRATEGIES):
        for i, (label, legend, color) in enumerate(INFO):
            rs = table[E.name(strategy, label)]
            vals = [np.mean([rs[k]["tbr70_ej"] for k in by_type[s]]) for s in E.SESSIONS]
            ax.bar(x + (i - 1.5) * w, vals, w * 0.92, color=color, label=legend, zorder=2)
            for xi, v in zip(x + (i - 1.5) * w, vals):
                ax.text(xi, v + 0.4, f"{v:.0f}", ha="center", va="bottom", fontsize=6, color=st.INK2)
        ax.set_title(strategy, loc="left")
        ax.set_xticks(x)
        ax.set_xticklabels([SESSION_LABELS[s].replace("aeróbico ", "aeróbico\n") for s in E.SESSIONS])
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("% del tiempo bajo 70 mg/dL\n(sesión + 4 h)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, title="Se anuncia al inicio del día:", title_fontsize=7.5, loc="lower center", ncol=4,
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    st.save(fig, "ejercicio_anuncio_info.png")


def main():
    st.setup()
    plt = st.plt
    rows = bench.load_runs(E.EXPERIMENT)
    table, _ = bench.select(rows, "deichmann", bench.EVAL, names=[v.name for v in E.variants()])
    keys = next(iter(table.values()))
    by_type = {s: [k for k, r in keys.items() if r["sesion"] == s] for s in E.SESSIONS}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7), sharey=True)
    w = 0.26
    x = np.arange(len(E.SESSIONS))
    for ax, strategy in zip(axes, E.STRATEGIES):
        for i, (label, _) in enumerate(E.LEADS):
            rs = table[E.name(strategy, label)]
            vals = [np.mean([rs[k]["tbr70_ej"] for k in by_type[s]]) for s in E.SESSIONS]
            ax.bar(x + (i - 1) * w, vals, w * 0.92, color=COLORS[label], label=label, zorder=2)
            for xi, v in zip(x + (i - 1) * w, vals):
                ax.text(xi, v + 0.4, f"{v:.0f}", ha="center", va="bottom", fontsize=6.5, color=st.INK2)
        ax.set_title(strategy, loc="left")
        ax.set_xticks(x)
        ax.set_xticklabels([SESSION_LABELS[s].replace("aeróbico ", "aeróbico\n") for s in E.SESSIONS])
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("% del tiempo bajo 70 mg/dL\n(sesión + 4 h)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, title="La sesión se anuncia:", title_fontsize=7.5, loc="lower center", ncol=3,
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    st.save(fig, "ejercicio_anuncio.png")
    info_figure()


if __name__ == "__main__":
    main()
