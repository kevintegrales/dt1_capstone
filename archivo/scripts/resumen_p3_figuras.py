"""Figuras del resumen de estudio para la Presentación 3 (archivo/documentos_previos/resumen_p3/).

Uso:  python archivo/scripts/resumen_p3_figuras.py

Las simulaciones usan el paciente estándar del código original (modelo de Deichmann sin cambios).
Los gráficos de resultados del MPC toman sus números de los documentos generados por los scripts
(resultados_mpc.md, informe_experimentos_mpc.md); cada lista dice de dónde sale.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
import _style  # noqa: E402
from _style import AQUA, BLUE, GRID, INK, INK2, ORANGE, RAMP3, REF, REF_DARK, SHADE, setup  # noqa: E402

from t1dsim import default_params  # noqa: E402
from t1dsim.layout import S  # noqa: E402
from t1dsim.simulator import Simulator  # noqa: E402

OUT = ROOT / "archivo" / "documentos_previos" / "resumen_p3" / "figuras"
_style.FIG_DIR = OUT
save = _style.save

MEAL_C = ORANGE
BOLUS_C = AQUA
RANGE_C = "#eef4ec"


# ---------------------------------------------------------------- utilidades
def run(events, horizon, tod0, exercise=None, record=False):
    """Simula el paciente estándar. events: lista de ("meal"|"bolus", minuto, cantidad)."""
    sim = Simulator(default_params(), horizon=horizon, tod0=tod0)
    for kind, t, q in events:
        (sim.add_meal if kind == "meal" else sim.add_bolus)(t, q)
    if exercise:
        sim.add_exercise(*exercise)
    if not record:
        sim.advance(horizon)
        return sim.G_hist[0], None
    states = [sim.x[0].copy()]
    for _ in range(horizon):
        sim.advance(1)
        states.append(sim.x[0].copy())
    return sim.G_hist[0], np.array(states)


def clock(ax, tod0, n, step_h=2, start_at=None):
    ticks = np.arange(0, n + 1, 60 * step_h)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{int(((tod0 + t) // 60) % 24)}:00" for t in ticks])
    ax.set_xlim(0, n)


def glucose_axes(ax, ymax=300):
    ax.axhspan(70, 180, color=RANGE_C, zorder=0, lw=0)
    ax.axhline(70, color=REF_DARK, lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.set_ylim(40, ymax)
    ax.set_ylabel("glucosa [mg/dL]")


def mark(ax, t, kind, text, y=None, ha="left"):
    color = MEAL_C if kind == "meal" else BOLUS_C
    ax.axvline(t, color=color, lw=1.6, ls="-" if kind == "meal" else (0, (4, 2)), zorder=2)
    top = ax.get_ylim()[1] if y is None else y
    ax.text(t + (4 if ha == "left" else -4), top - 4, text, fontsize=7, color=INK2, va="top", ha=ha)


# ---------------------------------------------------------------- figuras de simulación
def fig_eventos():
    """Tres experimentos: comida sola, bolo solo, comida + bolo (al comer o 20 min antes)."""
    n, tod0 = 420, 12 * 60
    t_meal = 30
    g_meal, _ = run([("meal", t_meal, 60)], n, tod0)
    g_bolus, _ = run([("bolus", t_meal, 4)], n, tod0)
    g_both, _ = run([("meal", t_meal, 60), ("bolus", t_meal, 4)], n, tod0)
    g_pre, _ = run([("meal", t_meal, 60), ("bolus", t_meal - 20, 4)], n, tod0)
    t = np.arange(n + 1)
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.3), sharey=True)
    titles = ["(a) Solo comida: 60 g de carbohidratos", "(b) Solo insulina: 4 U en ayunas",
              "(c) Comida + insulina"]
    for ax, title in zip(axes, titles):
        glucose_axes(ax, 280)
        ax.set_title(title, loc="left")
        clock(ax, tod0, n)
    axes[0].plot(t, g_meal, color=BLUE)
    mark(axes[0], t_meal, "meal", "come 60 g")
    axes[0].annotate("sube en ~1 h\ny vuelve lento\n(sin insulina extra)", xy=(115, 250), xytext=(200, 230),
                     fontsize=7, color=INK2, arrowprops=dict(arrowstyle="-", color=REF_DARK, lw=0.7))
    axes[1].plot(t, g_bolus, color=BLUE)
    mark(axes[1], t_meal, "bolus", "inyecta 4 U")
    i_min = int(np.argmin(g_bolus))
    axes[1].annotate(f"mínimo {g_bolus[i_min]:.0f} mg/dL\n~{(i_min - t_meal) / 60:.1f} h después", xy=(i_min, g_bolus[i_min]),
                     xytext=(i_min + 20, 150), fontsize=7, color=INK2,
                     arrowprops=dict(arrowstyle="-", color=REF_DARK, lw=0.7))
    axes[2].plot(t, g_meal, color=REF, lw=1.4, label="sin insulina")
    axes[2].plot(t, g_both, color=BLUE, label="bolo al comer")
    axes[2].plot(t, g_pre, color=RAMP3[2], lw=1.6, ls=(0, (5, 2)), label="bolo 20 min antes (prebolo)")
    mark(axes[2], t_meal, "meal", "come 60 g\n+ 4 U")
    axes[2].axvline(t_meal - 20, color=BOLUS_C, lw=1.0, ls=(0, (4, 2)))
    axes[2].legend(loc="upper right", fontsize=7)
    fig.text(0.5, -0.03, "línea continua naranja: comida · línea discontinua aqua: inyección de insulina rápida · "
             "franja verde: rango 70–180 mg/dL · línea punteada: 70 mg/dL", ha="center", fontsize=7.5, color=INK2)
    fig.tight_layout()
    save(fig, "glicemia_eventos.png")


def fig_dia():
    """Un día con tres comidas y sus bolos, con y sin ejercicio a las 17:00."""
    tod0, n = 6 * 60, 24 * 60
    meals = [(60, 50, 4.0, "desayuno\n50 g · 4 U"), (420, 70, 5.0, "almuerzo\n70 g · 5 U"),
             (840, 60, 5.0, "cena\n60 g · 5 U")]
    ev = [("meal", t, g) for t, g, _, _ in meals] + [("bolus", t, u) for t, _, u, _ in meals]
    g0, _ = run(ev, n, tod0)
    g1, _ = run(ev, n, tod0, exercise=(660, 720, 4317.0))  # 60 % VO2máx, 1 h
    t = np.arange(n + 1)
    fig, ax = plt.subplots(figsize=(10.5, 3.6))
    glucose_axes(ax, 260)
    ax.axvspan(660, 720, color=SHADE, zorder=0, lw=0)
    ax.text(690, 255, "trote 1 h\n60 % VO₂máx", ha="center", va="top", fontsize=7, color=INK2)
    ax.plot(t, g0, color=REF, lw=1.6, label="sin ejercicio")
    ax.plot(t, g1, color=BLUE, label="con ejercicio a las 17:00")
    for tm, _, _, lab in meals:
        mark(ax, tm, "meal", lab)
        ax.axvline(tm, color=BOLUS_C, lw=1.0, ls=(0, (4, 2)), ymax=0.25)
    night = slice(16 * 60 + 60, n)  # de 23:00 en adelante
    d = (g0 - g1)[night]
    ax.annotate(f"de noche sigue más baja\n(hasta {d.max():.0f} mg/dL menos):\nsensibilidad aumentada ($Z$)",
                xy=(1080, g1[1080]), xytext=(1110, 215), fontsize=7, color=INK2,
                arrowprops=dict(arrowstyle="-", color=REF_DARK, lw=0.7))
    i = int(np.argmin(g1[600:840])) + 600
    ax.annotate("sin reducir la insulina,\nel trote lleva a hipoglicemia", xy=(i, g1[i]), xytext=(470, 50),
                fontsize=7, color=INK2, arrowprops=dict(arrowstyle="-", color=REF_DARK, lw=0.7))
    clock(ax, tod0, n, step_h=3)
    ax.legend(loc="upper center", ncol=2, fontsize=7.5, bbox_to_anchor=(0.5, 1.12))
    save(fig, "dia_con_ejercicio.png")


def fig_cinetica():
    """Por qué la insulina llega tarde: cadena x1 → x2 → I → X frente a la absorción de la comida."""
    n, tod0 = 360, 12 * 60
    _, st = run([("bolus", 0, 5.0)], n, tod0, record=True)
    t = np.arange(n + 1)
    p = default_params()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.2))
    ax = axes[0]
    series = [("$x_1$: depósito bajo la piel", st[:, S["x1"]], RAMP3[0]),
              ("$x_2$: segundo depósito", st[:, S["x2"]], RAMP3[1]),
              ("$I$: insulina en la sangre", st[:, S["I"]] - st[0, S["I"]], RAMP3[2]),
              ("$X$: acción sobre la glucosa", st[:, S["X"]] - st[0, S["X"]], INK)]
    for lab, y, c in series:
        y = y / np.nanmax(y)
        ax.plot(t, y, color=c, label=lab, lw=1.8)
        k = int(np.nanargmax(y))
        ax.plot(k, 1, "o", color=c, ms=4)
    ax.axvline(0, color=BOLUS_C, lw=1.4, ls=(0, (4, 2)))
    ax.set_title("(a) Bolo de 5 U: cada etapa llega más tarde (normalizado al máximo)", loc="left")
    ax.set_xlabel("minutos desde la inyección")
    ax.set_ylabel("fracción de su máximo")
    ax.legend(fontsize=7, loc="upper right")
    ax.set_xlim(0, n)
    # absorción de la comida
    ax = axes[1]
    tau = 45.0
    s = t.astype(float)
    ra = s / tau ** 2 * np.exp(-s / tau)
    ax.plot(t, ra / ra.max(), color=MEAL_C, label="glucosa de la comida que entra a la sangre ($Ra$)")
    xa = (st[:, S["X"]] - st[0, S["X"]])
    ax.plot(t, xa / xa.max(), color=INK, label="acción de la insulina ($X$), bolo al comer")
    ax.axvline(0, color=MEAL_C, lw=1.4)
    ax.annotate("", xy=(int(np.argmax(xa)), 1.03), xytext=(int(np.argmax(ra)), 1.03),
                arrowprops=dict(arrowstyle="<->", color=REF_DARK, lw=0.8))
    ax.text((np.argmax(xa) + np.argmax(ra)) / 2, 1.06, f"desfase ≈ {(np.argmax(xa) - np.argmax(ra)) / 60:.1f} h",
            ha="center", fontsize=7.5, color=INK2)
    ax.set_ylim(0, 1.15)
    ax.set_title("(b) La comida llega antes que la insulina: de ahí el pico", loc="left")
    ax.set_xlabel("minutos desde la comida")
    ax.legend(fontsize=7, loc="center right")
    ax.set_xlim(0, n)
    fig.tight_layout()
    save(fig, "cinetica_insulina.png")
    print("    picos [min]:", [int(np.nanargmax(y)) for _, y, _ in series], "Ra:", int(np.argmax(ra)), "k's:",
          p["k1"], p["k2"], p["p2"])


def fig_ejercicio():
    """Los cuatro efectos del ejercicio en el tiempo (sesión de 1 h al 60 % y de 3 h al 60 %)."""
    tod0, n = 16 * 60, 14 * 60
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.3))
    for ax, dur, title in [(axes[0], 60, "(a) 1 h al 60 % VO₂máx"), (axes[1], 180, "(b) 3 h al 60 % VO₂máx")]:
        _, st = run([], n, tod0, exercise=(60, 60 + dur, 4317.0), record=True)
        t = np.arange(n + 1)
        ax.axvspan(60, 60 + dur, color=SHADE, zorder=0, lw=0)
        ax.plot(t, st[:, S["rGU"]], color=BLUE, label="$r_{GU}$: músculo consume glucosa")
        ax.plot(t, st[:, S["rGP"]], color=ORANGE, label="$r_{GP}$: hígado produce más glucosa")
        ax.plot(t, st[:, S["rdepl"]], color=REF_DARK, label="$r_{depl}$: glucógeno agotado")
        ax2_scale = st[:, S["rGU"]].max() / max(st[:, S["Z"]].max(), 1e-12)
        ax.plot(t, st[:, S["Z"]] * ax2_scale, color=AQUA, ls=(0, (5, 2)),
                label="$Z$: + sensibilidad a la insulina (escalada)")
        ax.set_title(title, loc="left")
        clock(ax, tod0, n, step_h=2)
        ax.set_ylabel("tasa [1/min]")
    axes[0].legend(fontsize=6.8, loc="upper right")
    fig.tight_layout()
    save(fig, "efectos_ejercicio.png")


def fig_hill():
    x = np.linspace(0, 3, 400)
    fig, ax = plt.subplots(figsize=(5, 2.6))
    for n_, c in zip([2, 6, 20], RAMP3):
        ax.plot(x, x ** n_ / (1 + x ** n_), color=c, label=f"n = {n_}")
    ax.axvline(1, color=REF_DARK, lw=0.7, ls=(0, (3, 2)))
    ax.text(1.03, 0.08, "x = p (umbral)", fontsize=7, color=INK2)
    ax.set_xlabel("x / p")
    ax.set_ylabel("f(x; p, n)")
    ax.set_title("Interruptor suave (función de Hill)", loc="left")
    ax.legend(fontsize=7, loc="lower right")
    save(fig, "hill.png")


# ---------------------------------------------------------------- diagramas
def box(ax, x, y, w, h, text, fc="#ffffff", ec=GRID, fs=7.5, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.2, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK, zorder=3,
            fontweight="bold" if bold else "normal")


def arrow(ax, a, b, text=None, color=REF_DARK, rad=0.0, fs=6.8, off=(0, 0), style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=10, color=color, lw=1.2,
                                 connectionstyle=f"arc3,rad={rad}", zorder=1, linestyle=ls))
    if text:
        ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, fontsize=fs, color=INK2,
                ha="center", va="center", zorder=3,
                bbox=dict(fc=_style.SURFACE, ec="none", pad=0.6))


def fig_esquema_modelo():
    """El modelo de Deichmann como diagrama de flujos (cinco bloques)."""
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    LB, LO, LG, LE = "#e6effb", "#fdebe2", "#e5f5ee", "#efeeea"
    # bloque insulina
    box(ax, 1.0, 4.6, 1.5, 0.7, "Lápiz de insulina\n(bolo $u$ y basal $u_b$)", LB)
    box(ax, 2.9, 4.6, 1.3, 0.7, "$x_1$\ndepósito bajo piel", LB)
    box(ax, 4.6, 4.6, 1.3, 0.7, "$x_2$\nsegundo depósito", LB)
    box(ax, 6.3, 4.6, 1.3, 0.7, "$I$\ninsulina en sangre", LB)
    box(ax, 8.2, 4.6, 1.6, 0.7, "$X$\nacción remota de la\ninsulina (en tejidos)", LB)
    arrow(ax, (1.75, 4.6), (2.25, 4.6))
    arrow(ax, (3.55, 4.6), (3.95, 4.6), "$k_1$", off=(0, 0.2))
    arrow(ax, (5.25, 4.6), (5.65, 4.6), "$k_2$", off=(0, 0.2))
    arrow(ax, (6.95, 4.6), (7.4, 4.6), "$p_3$", off=(0, 0.2))
    arrow(ax, (6.3, 4.25), (6.3, 3.85), style="-|>")
    ax.text(6.42, 3.95, "$k_4$: se elimina", fontsize=6.8, color=INK2)
    # bloque glucosa
    box(ax, 1.0, 2.6, 1.5, 0.8, "Comida\n(gramos, $f$, $\\tau_m$)", LO)
    box(ax, 4.1, 2.6, 2.0, 1.0, "$Q_1$  glucosa en la SANGRE\n$G = Q_1/V_g$\n(lo que importa)", LO, bold=False)
    box(ax, 4.1, 0.9, 2.0, 0.7, "$Q_2$  glucosa en tejidos\nlentos (compartimento remoto)", LO)
    box(ax, 1.0, 1.0, 1.5, 0.8, "Hígado\nproduce glucosa\n(basal)", LO)
    box(ax, 7.4, 2.6, 1.8, 0.8, "Músculo y grasa\nconsumen glucosa", LO)
    box(ax, 7.4, 1.0, 1.8, 0.7, "Sensor CGM\n(intersticial, ~10 min tarde)", "#ffffff")
    arrow(ax, (1.75, 2.6), (3.1, 2.6), "$Ra$: absorción\nintestinal", off=(0, 0.3))
    arrow(ax, (1.75, 1.1), (3.15, 2.25), "$(p_1+X_b)Q_b$", off=(-0.15, 0.1))
    arrow(ax, (3.8, 2.1), (3.8, 1.25), "$p_4$", off=(-0.2, 0))
    arrow(ax, (4.4, 1.25), (4.4, 2.1), "$p_5$", off=(0.2, 0))
    arrow(ax, (5.1, 2.6), (6.5, 2.6), "$p_1$ (efecto propio)\n$+(1+Z)X$", off=(0, 0.33))
    arrow(ax, (8.2, 4.25), (7.6, 3.0), "", rad=0.0)
    arrow(ax, (5.1, 2.3), (6.5, 1.1), "", ls=(0, (3, 2)))
    # ejercicio
    box(ax, 10.0, 4.6, 1.6, 0.7, "Ejercicio\nFC → AC (acelerómetro)", LE)
    box(ax, 10.0, 3.3, 1.6, 0.9, "$Y$ intensidad suavizada\n$t_{PA}$, $PA_{int}$, $t_h$\n(memoria de la sesión)", LE)
    box(ax, 10.0, 1.7, 1.6, 1.3, "Efectos:\n$r_{GU}$ ↑ consumo\n$r_{GP}$ ↑ producción\n$r_{depl}$ glucógeno\n$Z$ ↑ sensibilidad (horas)", LE)
    arrow(ax, (10.0, 4.25), (10.0, 3.75))
    arrow(ax, (10.0, 2.85), (10.0, 2.35))
    arrow(ax, (9.2, 1.9), (8.3, 2.45), "", rad=0.0)
    ax.text(0.15, 5.35, "Bloques 2 y 3: insulina", fontsize=8, color=INK2, fontweight="bold")
    ax.text(0.15, 3.25, "Bloque 1: glucosa", fontsize=8, color=INK2, fontweight="bold")
    ax.text(9.25, 5.35, "Bloques 4 y 5: ejercicio", fontsize=8, color=INK2, fontweight="bold")
    save(fig, "esquema_modelo.png")


def fig_esquema_mpc():
    """El ciclo de una decisión del MPC."""
    fig, ax = plt.subplots(figsize=(11, 3.3))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 3.3)
    ax.axis("off")
    steps = [("1. Evento", "comida, revisión\n(cada 30 min),\nejercicio, alarma,\nhora de dormir"),
             ("2. Estimar estado", "simular lo registrado\n+ filtro de Kalman\n(UKF) con el CGM"),
             ("3. Escudo", "descartar acciones\npeligrosas (reglas\nfijas, sin modelo)"),
             ("4. Simular", "≤198 acciones ×\n20 escenarios\n(+ política base\ndespués)"),
             ("5. Elegir", "menos tiempo >180\ns.a. hipoglicemia\nacotada (cota 95 %,\n200 escenarios)"),
             ("6. Recomendar", "«inyecta 4 U ahora»\n+ trayectoria\nprevista y riesgo")]
    xs = np.linspace(0.95, 10.05, len(steps))
    for x, (t1, t2) in zip(xs, steps):
        box(ax, x, 2.05, 1.6, 1.55, "", "#ffffff")
        ax.text(x, 2.62, t1, ha="center", fontsize=8, fontweight="bold", color=INK)
        ax.text(x, 1.95, t2, ha="center", va="center", fontsize=6.9, color=INK2)
    for a, b in zip(xs[:-1], xs[1:]):
        arrow(ax, (a + 0.8, 2.05), (b - 0.8, 2.05))
    arrow(ax, (xs[-1], 1.25), (xs[0], 1.25), rad=-0.12, color=BLUE)
    ax.text(5.5, 0.35, "el paciente decide si la aplica · llegan lecturas nuevas del CGM · se repite en el siguiente "
            "evento (horizonte móvil)", ha="center", fontsize=7.5, color=INK2)
    save(fig, "esquema_mpc.png")


# ---------------------------------------------------------------- resultados (números de los documentos)
def fig_versiones():
    """Historia del MPC: cada versión contra la calculadora en los mismos días (pareado).

    Fuentes: mpc_explicado.md secc. 9 (filas 1-4) e informe_experimentos_mpc.md secc. 5 (filas 5-7).
    """
    rows = [  # etiqueta, TIR calc, TIR MPC, TBR calc, TBR MPC
        ("1 · ε = 5 % (Propuesta)", 72.5, 55.2, 4.4, 0.2),
        ("2 · ε = 40 %", 72.5, 69.4, 4.4, 0.6),
        ("3 · restricción en TBR ≤ 4 %", 72.5, 71.2, 4.4, 0.7),
        ("4 · TBR ≤ 4 % + prebolo 20 min", 76.1, 74.2, 3.9, 0.7),
        ("5 · referencia + stock (60 días nuevos)", 71.6, 71.9, 4.6, 0.6),
        ("6 · R1: presupuestos TBR + rescates ≤ 3", 71.8, 75.0, 4.6, 2.3),
        ("7 · R1, prueba larga (300 días)", 71.2, 73.7, 4.6, 2.7),
    ]
    labels = [r[0] for r in rows][::-1]
    y = np.arange(len(rows))
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6), sharey=True, gridspec_kw=dict(width_ratios=[1.4, 1]))
    for ax, (ic, im), title, unit in [(axes[0], (1, 2), "Tiempo en rango 70–180 [%] (más es mejor)", ""),
                                       (axes[1], (3, 4), "Tiempo bajo 70 [%] (menos es mejor; meta ≤ 4)", "")]:
        c = np.array([r[ic] for r in rows][::-1])
        m = np.array([r[im] for r in rows][::-1])
        for yi, a, b in zip(y, c, m):
            ax.plot([a, b], [yi, yi], color=GRID, lw=3, zorder=1, solid_capstyle="round")
        ax.scatter(c, y, s=46, color=ORANGE, marker="s", zorder=3, label="calculadora (mismos días)",
                   edgecolor=_style.SURFACE, linewidth=1.5)
        ax.scatter(m, y, s=52, color=BLUE, zorder=3, label="MPC", edgecolor=_style.SURFACE, linewidth=1.5)
        ax.set_title(title, loc="left")
        ax.grid(axis="y", visible=False)
    axes[1].axvspan(4, 5, color="#f5e3da", zorder=0, lw=0)
    axes[1].set_xlim(0, 5)
    axes[0].set_xlim(50, 80)
    for yi, r in zip(y, rows[::-1]):
        d = r[2] - r[1]
        axes[0].text(80, yi, f" {d:+.1f}", va="center", fontsize=7.5, color=INK2)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(labels)
    axes[0].legend(loc="lower left", fontsize=7)
    axes[0].text(80, len(rows) - 0.35, " ΔTIR", fontsize=7, color=INK2, fontweight="bold")
    fig.tight_layout()
    save(fig, "historia_mpc.png")


def fig_ablacion():
    """Variantes de a una: lo que ganan en TIR contra lo que cuestan en rescates.

    Fuente: informe_experimentos_mpc.md secc. 5, «De a una» (30 días de ajuste).
    """
    pts = [("referencia + stock", -1.1, 3.1), ("presupuesto diario TBR", 5.6, 6.5), ("umbral 65", 4.6, 5.6),
           ("TBR ≤ 12 %", 4.4, 6.5), ("TBR ≤ 8 %", 2.9, 4.9), ("horizonte 1 h", 4.1, 9.2),
           ("gemelo con glucagón", 0.3, 3.3), ("precio sombra", -1.3, 3.0), ("ajustes finos (5)", -1.5, 3.0),
           ("cola proyectada", -11.5, 1.7)]
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.axhline(0, color=REF_DARK, lw=0.8)
    ax.axvline(4.9, color=ORANGE, lw=1.0, ls=(0, (4, 2)))
    ax.text(4.95, -10.8, "rescates/día de la calculadora\n(4,9 en la confirmación)", fontsize=7, color=INK2)
    pos = {"umbral 65": (-0.15, 0.7, "right"), "TBR ≤ 12 %": (0.15, -0.6, "left"),
           "precio sombra": (0.15, -0.9, "left"), "ajustes finos (5)": None,
           "referencia + stock": (0.15, 0.35, "left")}
    for lab, d, r in pts:
        ax.scatter(r, d, s=44, color=BLUE, edgecolor=_style.SURFACE, linewidth=1.5, zorder=3)
        dx, dy, ha = pos.get(lab, (0.15, 0, "left")) or (0, 0, None)
        if ha is None:
            continue
        text = "precio sombra y\najustes finos" if lab == "precio sombra" else lab
        ax.text(r + dx, d + dy, text, fontsize=7, color=INK2, va="center", ha=ha)
    ax.set_xlabel("rescates por día (ingestas de 15 g por glucosa baja)")
    ax.set_ylabel("ΔTIR contra la calculadora [puntos]")
    ax.set_title("Variantes del MPC de a una (30 días de ajuste): el TIR extra se paga con rescates", loc="left")
    ax.set_xlim(1, 10)
    save(fig, "ablacion_rescates.png")


def fig_oraculo():
    """Gemelo oráculo. Fuente: informe_experimentos_mpc.md secc. 3."""
    rows = [("calculadora\n(en el gemelo)", 72.8, 4.1, ORANGE), ("calculadora\n(paciente real)", 73.3, 3.7, ORANGE),
            ("MPC actual\n(O0)", 72.1, 0.7, BLUE), ("O1: gemelo =\npaciente real", 71.9, 0.4, BLUE),
            ("O2: + comidas y\nejercicio reales", 73.5, 0.8, BLUE), ("O3: + sin\nincertidumbre", 73.7, 0.5, BLUE)]
    fig, ax = plt.subplots(figsize=(8, 2.9))
    x = np.arange(len(rows))
    ax.bar(x, [r[1] - 60 for r in rows], bottom=60, color=[r[3] for r in rows], width=0.6, edgecolor=_style.SURFACE,
           linewidth=2)
    for xi, r in zip(x, rows):
        ax.text(xi, r[1] + 0.3, f"{r[1]:.1f} %\n(bajo 70: {r[2]:.1f} %)", ha="center", fontsize=7, color=INK2)
    ax.set_xticks(x)
    ax.set_xticklabels([r[0] for r in rows], fontsize=7)
    ax.set_ylim(60, 78)
    ax.set_ylabel("TIR [%]")
    ax.set_title("Gemelo oráculo: darle al MPC el modelo perfecto casi no sube su TIR", loc="left")
    ax.grid(axis="x", visible=False)
    save(fig, "oraculo.png")


def main():
    setup()
    OUT.mkdir(parents=True, exist_ok=True)
    fig_esquema_modelo()
    fig_esquema_mpc()
    fig_hill()
    fig_eventos()
    fig_cinetica()
    fig_ejercicio()
    fig_dia()
    fig_versiones()
    fig_ablacion()
    fig_oraculo()


if __name__ == "__main__":
    main()
