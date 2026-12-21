"""Figuras del informe final (archivo/documentos_previos/informe_final.md), desde las simulaciones guardadas.

1. ``final_mundos.png``: tiempo en rango contra tiempo bajo 70 de la mejor calculadora y del MPC final en los tres
   mundos (prueba de Deichmann, UVA/Padova y la cohorte de 96 pacientes).
2. ``final_cohorte.png``: la cohorte por perfil de ejercicio, en dos paneles (tiempo bajo 70, y diferencia de tiempo
   en rango con su intervalo de 95 %).

Uso:  python archivo/scripts/informe_final_figuras.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from mpc.bench import EVAL  # noqa: E402

bench.OUT = bench.ROOT / "archivo" / "experimentos_intermedios"   # estos experimentos están archivados

OUT = ROOT / "archivo" / "experimentos_intermedios" / "figuras"
CALC, MPC = "#2a78d6", "#eb6834"          # paleta de referencia: azul (calculadora), naranja (MPC)
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "figure.facecolor": SURFACE,
                     "axes.facecolor": SURFACE})

# (título, experimento, mundo, mejor calculadora, MPC final, filtro de grupo)
WORLDS = [
    ("Mundo de prueba (Deichmann)\n6 pacientes, 180 días", "fase3/rescate_fijo_noche", "deichmann",
     "Calculadora inteligente", "MPC mejor · rescate fijo 15 g"),
    ("UVA/Padova\n15 personas, 60 días", "fase5/uva", "uva", "Habitual (titulada)", "MPC final"),
    ("Cohorte virtual\n96 pacientes, 288 días", "fase6/cohorte", "cohorte", "Calculadora inteligente", "MPC final"),
]
PROFILES = ("sedentario", "moderado", "activo")


def summary(table, name, ref=None):
    s = bench.stats(table[name])
    d = bench.paired(table[name], table[ref]) if ref else None
    return s, d


def style(ax):
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def fig_worlds():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.9), sharey=False)
    for ax, (title, exp, world, calc, mpc) in zip(axes, WORLDS):
        table, _ = bench.select(bench.load_runs(exp), world, EVAL)
        pts = []
        for name, color, label in ((calc, CALC, "Mejor calculadora"), (mpc, MPC, "MPC final")):
            s, _ = summary(table, name)
            ax.scatter(s["tbr70"], s["tir"], s=90, color=color, edgecolor=SURFACE, linewidth=2, zorder=3,
                       label=label)
            pts.append((s["tbr70"], s["tir"], label, color))
        for k, (x, y, label, _) in enumerate(pts):   # calculadora bajo el punto, MPC sobre él: no se tapan
            ax.annotate(f"{label}\nTIR {y:.1f} %, bajo 70 {x:.1f} %".replace(".", ","), (x, y),
                        textcoords="offset points", xytext=(0, -30 if k == 0 else 12), ha="center", fontsize=8.5,
                        color=INK)
        ax.axvline(4.0, color=INK2, linewidth=1, linestyle="--")
        ax.text(4.0, ax.get_ylim()[0], " meta 4 %", color=INK2, fontsize=8, va="bottom")
        xs = [p[0] for p in pts] + [4.0]
        ys = [p[1] for p in pts]
        ax.set_xlim(0, max(xs) * 1.35)
        ax.set_ylim(min(ys) - 6, max(ys) + 6)
        ax.set_title(title, fontsize=10, color=INK)
        ax.set_xlabel("Tiempo bajo 70 mg/dL (%)")
        style(ax)
    axes[0].set_ylabel("Tiempo en rango 70–180 (%)")
    axes[0].legend(loc="lower right", frameon=False, fontsize=8.5)
    fig.suptitle("Arriba y a la izquierda es mejor: más tiempo en rango con menos hipoglucemia (simulado)",
                 fontsize=10.5, color=INK, x=0.02, ha="left")
    fig.tight_layout()
    fig.savefig(OUT / "final_mundos.png", dpi=200)
    plt.close(fig)


def fig_cohort():
    rows = bench.load_runs("fase6/cohorte")
    calc, mpc = "Calculadora inteligente", "MPC final"
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6))
    labels = ["Toda la cohorte"] + [p.capitalize() for p in PROFILES]
    groups = [rows] + [[r for r in rows if r["grupo"] == p] for p in PROFILES]
    w = 0.36
    for i, g in enumerate(groups):
        table, _ = bench.select(g, "cohorte", EVAL)
        sc, _ = summary(table, calc)
        sm, d = summary(table, mpc, calc)
        for off, s, color in ((-w / 2 - 0.01, sc, CALC), (w / 2 + 0.01, sm, MPC)):
            a1.bar(i + off, s["tbr70"], width=w, color=color)
            a1.text(i + off, s["tbr70"] + 0.06, f"{s['tbr70']:.1f}".replace(".", ","), ha="center", fontsize=8.5,
                    color=INK)
        a2.errorbar(d[0], i, xerr=[[d[0] - d[1]], [d[2] - d[0]]], fmt="o", color=MPC, ecolor=MPC, capsize=4,
                    markersize=8)
        a2.text(d[2] + 0.15, i, f"{d[0]:+.1f} [{d[1]:+.1f}; {d[2]:+.1f}]".replace(".", ","), va="center",
                fontsize=8.5, color=INK)
    a1.set_xticks(range(len(labels)), labels)
    a1.set_ylabel("Tiempo bajo 70 mg/dL (%)")
    a1.set_title("Hipoglucemia", fontsize=10, color=INK)
    from matplotlib.patches import Patch
    a1.legend(handles=[Patch(color=CALC, label="Calculadora inteligente"), Patch(color=MPC, label="MPC final")],
              frameon=False, fontsize=8.5, loc="upper left")
    a2.axvline(0, color=INK2, linewidth=1)
    a2.set_yticks(range(len(labels)), labels)
    a2.invert_yaxis()
    a2.set_xlim(-4, 6)
    a2.set_xlabel("Δ tiempo en rango, MPC − calculadora (puntos, IC 95 %)")
    a2.set_title("Tiempo en rango", fontsize=10, color=INK)
    for ax in (a1, a2):
        style(ax)
    fig.tight_layout()
    fig.savefig(OUT / "final_cohorte.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    fig_worlds()
    fig_cohort()
    print("→ archivo/experimentos_intermedios/figuras/final_mundos.png, archivo/experimentos_intermedios/figuras/final_cohorte.png")
