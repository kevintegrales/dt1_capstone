"""Figura resumen de las pruebas finales para el paper (archivo/documentos_previos/paper/figuras/pruebas_finales.png).

No simula nada: copia los números de resultados/prueba_final/todo/analisis.md (T1 y T11, fases 1 + 2,
300 personas por mundo). Resultados simulados. Uso: python archivo/documentos_previos/paper/figura_pruebas_finales.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MUNDOS = ["Cohorte\n(Deichmann)", "UVA/Padova", "mGIPsim"]
# Δ TIR contra la ★ realista [IC 95 %]
# El MPC es la versión entregada («MPC noche», T11).
DTIR = {"MPC": [(7.1, 5.8, 8.5), (-1.8, -2.5, -1.1), (-5.6, -6.1, -5.0)]}
BAJO70 = {"★ realista": [4.08, 3.26, 4.70], "MPC": [0.90, 0.73, 2.00]}
S2 = {"★ realista": [66, 63, 45], "MPC": [100, 99, 79]}   # % de personas dentro de S1

COL = {"★ realista": "#8a8a8a", "MPC": "#257de0"}
MARK = {"★ realista": "D", "MPC": "o"}
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2})
fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4), gridspec_kw={"width_ratios": [1.15, 1, 1]})
x = range(len(MUNDOS))
off = {"★ realista": -0.15, "MPC": 0.15}

ax = axes[0]
for name, vals in DTIR.items():
    for i, (m, lo, hi) in enumerate(vals):
        xi = i
        ax.plot([xi, xi], [lo, hi], color=COL[name], lw=2, solid_capstyle="round")
        ax.plot(xi, m, MARK[name], color=COL[name], ms=7, mec="white", mew=1.5,
                label=name if i == 0 else None)
ax.axhline(0, color="#999999", lw=1)
ax.axhline(-2, color="#999999", lw=1, ls="--")
ax.text(2.45, -2.3, "margen −2", color=TXT2, fontsize=7.5, ha="right", va="top")
ax.set_title("A · Δ TIR contra la ★ realista (puntos)", fontsize=9.5, color=TXT, loc="left")

for ax, data, title, meta, lab in ((axes[1], BAJO70, "B · Tiempo bajo 70 mg/dL (%)", 4, "meta ≤ 4 %"),
                                   (axes[2], S2, "C · Personas dentro de S1 (%)", 95, "meta ≥ 95 %")):
    for name, vals in data.items():
        ax.plot([i + off[name] for i in x], vals, MARK[name], color=COL[name], ms=7, mec="white", mew=1.5, ls="none",
                label=name)
    ax.axhline(meta, color="#999999", lw=1, ls="--")
    ax.text(2.45, meta, lab, color=TXT2, fontsize=7.5, ha="right", va="bottom")
    ax.set_title(title, fontsize=9.5, color=TXT, loc="left")
    ax.set_ylim(bottom=0)

for ax in axes:
    ax.set_xticks(list(x), MUNDOS)
    ax.set_xlim(-0.5, 2.5)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

h, l = axes[1].get_legend_handles_labels()
fig.legend(h, ["★ realista (mejor calculadora sin alarmas de noche)", "MPC (versión entregada)"],
           loc="lower center", ncol=2, frameon=False, fontsize=8.5, labelcolor=TXT)
fig.tight_layout(rect=(0, 0.08, 1, 1))
out = Path(__file__).parent / "figuras" / "pruebas_finales.png"
fig.savefig(out, dpi=200, facecolor="white")
print(out)
