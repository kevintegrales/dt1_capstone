"""Barras de la presentación: calculadora con receta titulada vs MPC (Tabla 6.2 del Informe Final)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

OUT = Path(__file__).resolve().parent
GRIS, MORADO = "#9e9e9e", "#7b2d8e"
DATOS = {  # simulador: {métrica: (calculadora, MPC)}
    "uva": {"tbr70": (3.26, 0.73), "s2": (63, 99), "rescates": (1.68, 0.69), "tir": (77.5, 75.8)},
    "mgipsim": {"tbr70": (4.70, 2.00), "s2": (45, 79), "rescates": (2.76, 1.68), "tir": (80.9, 75.3)},
}
METRICAS = {  # título, decimales, máximo del eje (común a los dos simuladores)
    "tbr70": ("% del tiempo bajo 70 mg/dL", 2, 5.2),
    "s2": ("% de personas que cumplen ambas metas de hipoglicemia", 0, 100),
    "rescates": ("Rescates al día", 2, 3.05),
    "tir": ("% del tiempo en rango 70–180 mg/dL", 1, 90),
}
plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]

def fmt(v, d):
    return f"{v:.{d}f}".replace(".", ",")

for mundo, vals in DATOS.items():
    for clave, (titulo, dec, vmax) in METRICAS.items():
        fig, ax = plt.subplots(figsize=(6.2, 2.5), dpi=200)
        calc, mpc = vals[clave]
        for y, v, c in ((1, calc, GRIS), (0, mpc, MORADO)):
            ax.barh(y, v, height=0.55, color=c)
            ax.text(v + vmax * 0.02, y, fmt(v, dec), va="center", ha="left", fontsize=17, fontweight="bold",
                    color="#222")
        ax.set_xlim(0, vmax * 1.15)
        ax.set_ylim(-0.5, 1.5)
        ax.axis("off")
        fig.text(0.03, 0.93, titulo, fontsize=14, fontweight="bold", color="#111", va="top")
        fig.legend(handles=[Patch(color=GRIS, label="Calculadora con receta titulada"), Patch(color=MORADO, label="MPC")],
                   loc="lower left", bbox_to_anchor=(0.02, 0.0), ncol=2, frameon=False, fontsize=11,
                   handlelength=1.2, handleheight=1.2)
        fig.subplots_adjust(left=0.03, right=0.97, top=0.78, bottom=0.2)
        fig.savefig(OUT / f"{mundo}_{clave}.png", facecolor="white")
        plt.close(fig)
print(sorted(p.name for p in OUT.glob("*.png")))
