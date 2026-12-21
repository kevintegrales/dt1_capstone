"""Figuras para las diapositivas de la P3 (archivo/presentaciones/presentacion_3/figuras/), con los colores de la P2.

Uso:  python archivo/scripts/p3_diapos_figuras.py

Colores: MPC = morado, gemelo/modelo = azul, referencias (calculadora, persistencia) = gris.
Números: resultados_plataforma_ventana2.md (secc. 4), mpc_explicado.md (secc. 9) e
informe_experimentos_mpc.md (secc. 3 y 5). Siguiendo las críticas del profesor, cada figura dice
cuántos pacientes y días, si son días nunca usados para decidir, y muestra IC 95 % cuando existe.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from t1dsim import default_params  # noqa: E402
from t1dsim.simulator import Simulator  # noqa: E402

OUT = ROOT / "docs" / "presentaciones" / "presentacion_3" / "figuras"

PURPLE = "#87349c"     # MPC (como en la P2)
PURPLE_D = "#763481"
BLUE = "#3a72a9"       # gemelo / modelo (como en la P2)
GRAY = "#9b9b9b"       # referencias: calculadora, persistencia
GRAY_D = "#6b6b6b"
INK = "#222222"
INK2 = "#555555"
GRID = "#e6e6e6"
MEAL = "#c0504d"       # comida (marcador de evento)
RANGE = "#e9f0e6"
HYPO = "#f6e3e3"


def setup():
    plt.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "font.family": "Inter", "font.size": 14, "axes.titlesize": 15, "axes.titleweight": "bold",
        "axes.titlecolor": INK, "axes.labelcolor": INK2, "axes.labelsize": 14, "xtick.color": INK2,
        "ytick.color": INK2, "xtick.labelsize": 13, "ytick.labelsize": 13, "axes.edgecolor": GRID,
        "axes.grid": True, "grid.color": GRID, "axes.spines.top": False, "axes.spines.right": False,
        "legend.frameon": False, "legend.fontsize": 13, "lines.linewidth": 3.2, "lines.solid_capstyle": "round",
        "savefig.dpi": 170, "savefig.bbox": "tight", "text.color": INK,
    })


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name)
    plt.close(fig)
    print("  ", name)


def note(fig, text):
    fig.text(0.01, -0.06, text, fontsize=11.5, color=INK2, ha="left", va="top")


def fig_comida_insulina():
    n, tod0, t0 = 420, 12 * 60, 30
    out = {}
    for key, ev in {"sin": [("m", t0, 60)], "con": [("m", t0, 60), ("b", t0, 4)],
                    "pre": [("m", t0, 60), ("b", t0 - 20, 4)]}.items():
        sim = Simulator(default_params(), horizon=n, tod0=tod0)
        for k, t, q in ev:
            (sim.add_meal if k == "m" else sim.add_bolus)(t, q)
        sim.advance(n)
        out[key] = sim.G_hist[0]
    t = np.arange(n + 1)
    fig, ax = plt.subplots(figsize=(8.4, 4.3))
    ax.axhspan(70, 180, color=RANGE, lw=0, zorder=0)
    ax.text(n - 6, 74, "rango 70–180 mg/dL", ha="right", color=INK2, fontsize=12)
    ax.plot(t, out["sin"], color=GRAY, label="60 g sin insulina")
    ax.plot(t, out["con"], color=BLUE, label="60 g + 4 U al comer")
    ax.plot(t, out["pre"], color=BLUE, ls=(0, (2, 1.5)), lw=2.6, label="60 g + 4 U, 20 min antes")
    ax.axvline(t0, color=MEAL, lw=2.4)
    ax.axvline(t0 - 20, color=BLUE, lw=1.8, ls=(0, (3, 2)))
    ax.text(t0 + 5, 274, "comida", fontsize=12.5, color=INK2, va="top")
    ax.text(t0 - 24, 274, "prebolo", fontsize=12.5, color=INK2, va="top", ha="right")
    ax.set_ylim(40, 280)
    ticks = np.arange(0, n + 1, 120)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{(tod0 + x) // 60}:00" for x in ticks])
    ax.set_xlim(-25, n)
    ax.set_ylabel("glucosa [mg/dL]")
    ax.legend(loc="upper right")
    note(fig, "Simulación con el modelo de Deichmann (paciente estándar). Líneas verticales: comida (roja) e inyección (azul).")
    save(fig, "comida_insulina.png")


def fig_pronostico():
    """Ventana 2 de HUPA-0027: 90 días nunca usados para decidir nada."""
    h = ["30 min", "1 h", "2 h", "4 h"]
    pers = [19.3, 31.2, 44.8, 57.4]
    gem = [16.7, 28.5, 39.5, 45.5]
    x = np.arange(4)
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.bar(x - 0.2, pers, 0.38, color=GRAY, label="persistencia («seguirá igual»)", edgecolor="white", lw=2)
    ax.bar(x + 0.2, gem, 0.38, color=BLUE, label="gemelo + filtro de Kalman", edgecolor="white", lw=2)
    for xi, a, b in zip(x, pers, gem):
        ax.text(xi - 0.2, a + 1, f"{a:.0f}", ha="center", fontsize=13, color=INK2)
        ax.text(xi + 0.2, b + 1, f"{b:.0f}", ha="center", fontsize=13, color=INK, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(h)
    ax.set_xlabel("horizonte del pronóstico")
    ax.set_ylabel("error típico, RMSD [mg/dL]")
    ax.set_ylim(0, 66)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left")
    note(fig, "Datos reales HUPA-0027 (CC BY 4.0): 90 días nunca usados para elegir el modelo ni el filtro. Menos es mejor.")
    save(fig, "pronostico.png")


def fig_historia():
    """Cada versión del MPC contra la calculadora en los mismos días."""
    rows = [  # etiqueta, TIR calc, TIR MPC, TBR calc, TBR MPC, IC del ΔTIR (o None)
        ("1. ε = 5 % (Propuesta)", 72.5, 55.2, 4.4, 0.2, None),
        ("2. Restricción en TBR ≤ 4 %", 72.5, 71.2, 4.4, 0.7, None),
        ("3. + stock (60 días nuevos)", 71.6, 71.9, 4.6, 0.6, (-2.2, 2.7)),
        ("4. R1: presupuestos (300 días)", 71.2, 73.7, 4.6, 2.7, (0.5, 4.7)),
        ("5. Versión realista (300 días)", 69.5, 72.7, 3.5, 0.7, (1.4, 5.0)),
    ][::-1]
    y = np.arange(len(rows))
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.0), sharey=True, gridspec_kw=dict(width_ratios=[1.55, 1]))
    for ax, (ic, im), title in [(axes[0], (1, 2), "Tiempo en rango 70–180 [%]  (más es mejor)"),
                                (axes[1], (3, 4), "Tiempo bajo 70 [%]  (meta ≤ 4)")]:
        for yi, r in zip(y, rows):
            ax.plot([r[ic], r[im]], [yi, yi], color=GRID, lw=6, zorder=1)
        ax.scatter([r[ic] for r in rows], y, s=150, marker="s", color=GRAY, zorder=3, edgecolor="white", lw=2,
                   label="calculadora (mismos días)")
        ax.scatter([r[im] for r in rows], y, s=170, color=PURPLE, zorder=3, edgecolor="white", lw=2, label="MPC")
        ax.set_title(title, loc="left")
        ax.grid(axis="y", visible=False)
    axes[0].set_xlim(52, 80.5)
    for yi, r in zip(y, rows):
        d = r[2] - r[1]
        txt = f"Δ {d:+.1f}".replace(".", ",")
        if r[5]:
            txt += f"\n[{r[5][0]:+.1f}; {r[5][1]:+.1f}]".replace(".", ",")
        axes[0].text(76.3, yi, txt, va="center", fontsize=12, color=INK, fontweight="bold" if r[5] else "normal")
    axes[1].set_xlim(0, 5.3)
    axes[1].axvspan(4, 5.3, color=HYPO, lw=0, zorder=0)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([r[0] for r in rows])
    fig.tight_layout()
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.99), ncol=2)
    note(fig, "En simulación: 6 pacientes virtuales (5 niños + HUPA-0027) en el mundo de prueba. Δ = diferencia pareada de TIR; "
              "entre corchetes, IC 95 % (bootstrap por paciente).\nFila 5: topes de la literatura y rescate confirmado con 3 lecturas, en el MPC y en la calculadora (M32).")
    save(fig, "historia.png")


def fig_oraculo():
    lab = ["MPC\nactual", "+ modelo\nexacto", "+ comidas y\nejercicio exactos", "+ sin\nincertidumbre"]
    v = [72.1, 71.9, 73.5, 73.7]
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    ax.bar(range(4), [x - 60 for x in v], bottom=60, color=PURPLE, width=0.6, edgecolor="white", lw=2)
    ax.axhline(72.8, color=GRAY_D, lw=2.4, ls=(0, (5, 3)))
    ax.text(-0.35, 73.15, "calculadora: 72,8 %", ha="left", va="bottom", fontsize=12.5, color=INK2)
    for i, x in enumerate(v):
        ax.text(i, x - 3, f"{x:.1f}".replace(".", ","), ha="center", fontsize=14, color="white", fontweight="bold")
    ax.set_xticks(range(4))
    ax.set_xticklabels(lab, fontsize=12)
    ax.set_ylim(60, 77)
    ax.set_ylabel("TIR del MPC [%]")
    ax.grid(axis="x", visible=False)
    note(fig, "Gemelo oráculo: 30 días, 6 pacientes virtuales, en simulación.")
    save(fig, "oraculo.png")


def fig_r1_pacientes():
    """No se tiene el detalle por paciente en los documentos: se muestra solo lo agregado (ver informe)."""


def fig_dia_ejercicio():
    """Por qué importa el ejercicio: sin comidas ni bolos (solo la basal), con y sin un trote de 1 h a las 17:00."""
    tod0, n = 12 * 60, 20 * 60          # de 12:00 a 8:00 del día siguiente
    t_ex = 5 * 60                       # 17:00
    out = {}
    for key, ex in {"sin": None, "con": (t_ex, t_ex + 60, 4317.0)}.items():
        sim = Simulator(default_params(), horizon=n, tod0=tod0)
        if ex:
            sim.add_exercise(*ex)
        sim.advance(n)
        out[key] = sim.G_hist[0]
    t = np.arange(n + 1)
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.axhspan(70, 180, color=RANGE, lw=0, zorder=0)
    ax.axhspan(40, 70, color=HYPO, lw=0, zorder=0)
    ax.axvspan(t_ex, t_ex + 60, color="#e6e6e6", lw=0, zorder=0)
    ax.text(t_ex + 30, 158, "trote 1 h\n(60 % VO₂máx)", ha="center", va="top", fontsize=12.5, color=INK2)
    ax.plot(t, out["sin"], color=GRAY, label="sin ejercicio")
    ax.plot(t, out["con"], color=BLUE, label="con trote a las 17:00")
    i = int(np.argmin(out["con"]))
    ax.annotate(f"baja durante el trote\n(mínimo {out['con'][i]:.0f} mg/dL)", xy=(i, out["con"][i]), xytext=(i + 70, 62),
                fontsize=12.5, color=INK, va="center", arrowprops=dict(arrowstyle="-", color=GRAY_D, lw=1))
    j = 15 * 60                         # 3:00
    d = out["sin"][j] - out["con"][j]
    ax.annotate("", xy=(j, out["con"][j]), xytext=(j, out["sin"][j]),
                arrowprops=dict(arrowstyle="<->", color=GRAY_D, lw=1.2))
    ax.text(j + 10, 141, f"a las 3:00 sigue {d:.0f} mg/dL más baja\n(más sensibilidad a la insulina, Z)",
            fontsize=12.5, color=INK, va="center", ha="right")
    ax.plot([j, j], [123, 133], color=GRAY_D, lw=1)
    ticks = np.arange(0, n + 1, 120)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{((tod0 + x) // 60) % 24}:00" for x in ticks])
    ax.set_xlim(0, n)
    ax.set_ylim(50, 160)
    ax.set_ylabel("glucosa [mg/dL]")
    ax.legend(loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.13))
    note(fig, "Simulación con el modelo de Deichmann (paciente estándar), sin comidas ni bolos: solo la insulina basal. "
              "Franja rosada: bajo 70 mg/dL.")
    save(fig, "dia_ejercicio.png")


def fig_dos_mundos():
    """Tiempo en rango contra tiempo bajo 70 en los dos mundos de prueba.

    Mundo Deichmann (6 pacientes, 300 días): informe_experimentos_mpc.md (rama claude/mpc-stock-oraculo).
    Mundo UVA/Padova (15 personas, 150 días): informe_uva_gemelo.md, secc. 4 (M31).
    «MPC conservador» = TBR ≤ 4 % por decisión + stock + rescates ≤ 3; en el mundo de Deichmann se muestra R0, la
    versión parecida evaluada allí.
    """
    worlds = [
        ("Mundo de Deichmann · 6 pacientes, 300 días", [
            ("reglas 500/1800", 3.05, 66.4, "calc"), ("calc. inteligente", 3.48, 69.5, "calc"),
            ("R1 realista", 2.53, 68.7, "r1"), ("R1 realista, alarma normal", 0.73, 72.7, "r1n"),
            ("conservadora realista", 1.21, 66.3, "cons")]),
        ("Mundo UVA/Padova · 15 personas, 150 días", [
            ("reglas 500/1800", 1.5, 79.6, "calc"), ("titulada", 1.9, 80.8, "calc"),
            ("calc. inteligente", 1.39, 75.9, "calc"), ("R1 realista", 3.65, 81.0, "r1"),
            ("conservadora realista", 2.37, 84.1, "cons")]),
    ]
    style = {"calc": dict(marker="s", color=GRAY, s=150), "r1": dict(marker="o", color=PURPLE, s=190),
             "r1n": dict(marker="*", color=PURPLE, s=420),
             "cons": dict(marker="o", color="white", edgecolor=PURPLE, linewidth=3, s=190)}
    offs = {0: {"reglas 500/1800": (0.12, 0.6), "calc. inteligente": (0.12, 0.6), "R1 realista": (-0.12, 0.7),
                "R1 realista, alarma normal": (0.2, 0.25), "conservadora realista": (0.15, -0.9)},
            1: {"reglas 500/1800": (-0.1, -0.7), "titulada": (0.12, 0.5), "calc. inteligente": (0.12, -0.6),
                "R1 realista": (0.15, 0.4), "conservadora realista": (0.15, 0.5)}}
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    for w, (ax, (title, pts)) in enumerate(zip(axes, worlds)):
        ax.axvspan(4, 5.5, color=HYPO, lw=0, zorder=0)
        for lab, x, y, k in pts:
            kw = dict(style[k])
            if k != "cons":
                kw.update(edgecolor="white", linewidth=2)
            ax.scatter(x, y, zorder=3, **kw)
            off = offs[w][lab]
            ha = "right" if off[0] < 0 else "left"
            ax.text(x + off[0], y + off[1], lab, fontsize=13, color=INK, ha=ha, va="center",
                    fontweight="bold" if k != "calc" else "normal")
        ax.set_title(title, loc="left")
        ax.set_xlim(0, 5.5)
        ax.set_xlabel("tiempo bajo 70 mg/dL [%]  (franja: sobre la meta de 4 %)")
    axes[0].set_ylim(64, 75)
    axes[1].set_ylim(74, 87)
    axes[0].set_ylabel("tiempo en rango 70–180 [%]")
    fig.tight_layout()
    note(fig, "Arriba a la izquierda es mejor. En simulación. Versión realista: topes de la literatura y rescate confirmado con "
              "3 lecturas.\nR1 realista usa además la alarma de 3 lecturas; la estrella (alarma normal) solo se probó en el mundo de Deichmann.")
    save(fig, "dos_mundos.png")


def fig_realista_pacientes():
    """MPC realista (R1, alarma normal, 3 lecturas) contra las calculadoras, por paciente (300 días, mismos días).

    Fuente: resultados/diseno_mpc/runs.csv de la rama claude/mpc-stock-oraculo (etapas realista_conf y
    rescates_conf, mismas semillas de evaluación).
    """
    pats = ["niño 1", "niño 2", "niño 3", "niño 4", "niño 5", "HUPA-0027"]
    data = {  # (TIR, bajo 70) por paciente
        "reglas 500/1800": [(52.0, 2.1), (80.3, 7.4), (72.6, 3.6), (66.0, 1.1), (68.9, 4.1), (58.5, 0.0)],
        "calculadora inteligente (3 lecturas)": [(56.8, 4.2), (76.7, 5.3), (69.2, 3.0), (65.2, 1.8), (67.9, 3.9),
                                                 (81.3, 2.8)],
        "MPC realista (R1, 3 lecturas)": [(60.2, 0.7), (78.9, 1.5), (75.5, 0.7), (71.0, 0.7), (68.7, 0.5), (81.9, 0.3)],
    }
    sty = {"reglas 500/1800": dict(marker="D", color="#c4c4c4", s=110),
           "calculadora inteligente (3 lecturas)": dict(marker="s", color=GRAY_D, s=120),
           "MPC realista (R1, 3 lecturas)": dict(marker="o", color=PURPLE, s=170)}
    y = np.arange(len(pats))[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), sharey=True, gridspec_kw=dict(width_ratios=[1.4, 1]))
    for k, (ax, title) in enumerate([(axes[0], "Tiempo en rango 70–180 [%]  (más es mejor)"),
                                     (axes[1], "Tiempo bajo 70 [%]  (meta ≤ 4)")]):
        for i, yi in enumerate(y):
            vals = [data[n][i][k] for n in data]
            ax.plot([min(vals), max(vals)], [yi, yi], color=GRID, lw=5, zorder=1)
        for n, vals in data.items():
            ax.scatter([v[k] for v in vals], y, zorder=3, edgecolor="white", linewidth=1.5, label=n, **sty[n])
        ax.set_title(title, loc="left")
        ax.grid(axis="y", visible=False)
    axes[1].axvspan(4, 8, color=HYPO, lw=0, zorder=0)
    axes[1].set_xlim(-0.2, 8)
    axes[0].set_xlim(48, 86)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(pats)
    fig.tight_layout()
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.99), ncol=3)
    note(fig, "En simulación (mundo de Deichmann): 300 días, 50 por paciente, los mismos para las tres estrategias.")
    save(fig, "realista_pacientes.png")


def main():
    setup()
    fig_comida_insulina()
    fig_pronostico()
    fig_historia()
    fig_oraculo()
    fig_dia_ejercicio()
    fig_dos_mundos()
    fig_realista_pacientes()


if __name__ == "__main__":
    main()
