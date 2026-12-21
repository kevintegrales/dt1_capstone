"""Figura del informe de experimentos (M29–M30): TIR contra tiempo bajo 70 de las estrategias confirmadas.

Lee resultados/diseno_mpc/runs.csv (semillas de evaluación) y escribe archivo/experimentos_intermedios/figuras/mpc_experimentos.png.
Uso:  python archivo/scripts/mpc_experiments_figure.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT))

from mpc_experiments import load_runs  # noqa: E402

MPC, CALC = "#2a78d6", "#eb6834"   # paleta de referencia validada (azul, naranja)
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"

# (etapa, variante, etiqueta): todas en los mismos 60 días de evaluación
POINTS = [
    ("confirmacion", "calc + stock", "Calculadora"),
    ("confirmacion", "MPC ref + stock", "MPC de referencia"),
    ("confirmacion", "presupuesto diario", "Presupuesto diario"),
    ("confirmacion", "presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón",
     "Presupuesto + 65 + 1 h + glucagón"),
    ("rescates_conf", "R0: MPC ref", "R0: referencia + regla + alarma"),
    ("rescates_conf", "R1 + rescates ≤ 3", "R1: presupuesto + rescates ≤ 3"),
    ("rescates_conf", "R2 + rescates ≤ 2", "R2: presupuesto + 65 + rescates ≤ 2"),
]


OFFSETS = {"MPC de referencia": (-6, 14), "R0: referencia + regla + alarma": (7, -10)}


def main():
    rows = load_runs()
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
    ax.axvspan(4.0, 6.0, color="#f0efec", zorder=0)
    ax.text(4.08, 81.6, "sobre la meta\nde 4 % bajo 70", fontsize=7.5, color=MUTED, va="bottom")
    for etapa, name, label in POINTS:
        sel = [r for r in rows if r["etapa"] == etapa and r["variante"] == name]
        if not sel:
            continue
        x = np.mean([r["tbr70"] for r in sel])
        y = np.mean([r["tir"] for r in sel])
        resc = np.mean([r["rescates"] for r in sel])
        is_calc = name.startswith("calc")
        ax.scatter(x, y, s=64, color=CALC if is_calc else MPC, marker="s" if is_calc else "o",
                   edgecolor="#fcfcfb", linewidth=2, zorder=3)
        dx, dy = OFFSETS.get(label, (7, 0))
        ax.annotate(f"{label}\n{resc:.1f} rescates/día", (x, y), xytext=(dx, dy), textcoords="offset points",
                    fontsize=7.5, color=INK, va="center", ha="left" if dx >= 0 else "right")
    ax.set_xlim(0, 6.0)
    ax.set_ylim(70, 86)
    ax.set_xlabel("Tiempo bajo 70 mg/dL [%]", fontsize=9, color=MUTED)
    ax.set_ylabel("Tiempo en rango 70–180 [%]", fontsize=9, color=MUTED)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(color=GRID, linewidth=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.scatter([], [], s=40, color=CALC, marker="s", label="Calculadora")
    ax.scatter([], [], s=40, color=MPC, marker="o", label="MPC")
    ax.legend(loc="upper right", fontsize=8, frameon=False)
    ax.set_title("Estrategias confirmadas en 60 días nuevos (6 pacientes, con stock)", fontsize=9.5, color=INK,
                 loc="left")
    fig.tight_layout()
    out = ROOT / "archivo" / "experimentos_intermedios" / "figuras" / "mpc_experimentos.png"
    fig.savefig(out)
    print(f"Listo: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
