"""Estilo común de las figuras (paleta validada con el validador de la guía de visualización).

* Series (orden fijo): azul, naranjo, aqua. El aqua tiene bajo contraste con el fondo: las
  figuras que lo usan llevan leyenda.
* Magnitudes ordenadas (30/60/90 % VO2máx, dosis): una sola tonalidad azul, de clara a oscura.
* Referencias (código original, persistencia, reposo): gris.
* El texto nunca usa el color de una serie.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

FIG_DIR = Path(__file__).resolve().parent.parent / "docs" / "figuras"

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
GRID = "#e4e3df"
REF = "#a3a29c"        # referencia (gris)
REF_DARK = "#6f6e69"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
AQUA = "#1baf7a"
RAMP3 = ["#86b6ef", "#3987e5", "#184f95"]   # ordinal (validado)
SEQ = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7", "#3987e5", "#2a78d6",
       "#256abf", "#1c5cab", "#184f95", "#104281", "#0d366b"]
SHADE = "#f0efec"       # bandas de ejercicio


def setup():
    plt.rcParams.update({
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "axes.edgecolor": GRID,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "grid.linestyle": "-",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": INK2,
        "axes.titlecolor": INK,
        "axes.titlesize": 9,
        "axes.titleweight": "bold",
        "text.color": INK,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "font.size": 8.5,
        "lines.linewidth": 2.0,
        "lines.solid_capstyle": "round",
        "legend.frameon": False,
        "legend.fontsize": 8,
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
    })


def save(fig, name):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / name
    fig.savefig(path)
    plt.close(fig)
    print(f"  {path.relative_to(FIG_DIR.parent.parent)}")
    return path


def shade(ax, start, end, label=None):
    ax.axvspan(start, end, color=SHADE, zorder=0, lw=0, label=label)


def hline(ax, y, text=None, x=None):
    ax.axhline(y, color=REF_DARK, lw=0.8, zorder=1)
    if text:
        ax.text(x if x is not None else ax.get_xlim()[0], y, f" {text}", color=INK2, fontsize=7, va="bottom")


def hours_axis(ax, start_hour=6, n_minutes=1440, step_h=6):
    ticks = list(range(0, n_minutes + 1, step_h * 60))
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{(start_hour + t // 60) % 24}:00" for t in ticks])
