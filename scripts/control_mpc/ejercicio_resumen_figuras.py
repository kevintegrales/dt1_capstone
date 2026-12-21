"""Figuras del documento de resumen del ejercicio (resultados/ejercicio/ejercicio_resumen.md).

* ``ej_resumen_anuncio.png``: bajo 70 en la ventana del ejercicio según qué y cuándo se anuncia, por tipo de sesión.
* ``ej_resumen_franja.png``: MPC contra calculadora según la franja del día en que ocurre la sesión.

Lee los CSV de ``scripts/control_mpc/ejercicio_anuncio.py``; ``ejercicio_desvios.png`` la hace ``scripts/control_mpc/ejercicio_desvios.py``.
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
from mpc.closed_loop import SESSION_LABELS, make_day_plan  # noqa: E402

MPC, CALC = "MPC final", "Calculadora inteligente"
# (variante en ejercicio/anuncio, leyenda, color): de más a menos información útil
OPTIONS = (("al inicio del día", "todo, a las 6:00", st.SEQ[12]), ("hora y tipo", "hora y tipo, a las 6:00", st.SEQ[9]),
           ("hora y aeróbico/intervalos/fuerza", "hora y aeróbico/intervalos/fuerza", st.SEQ[6]),
           ("45 min antes", "todo, 45 min antes", st.SEQ[3]), ("sin anunciar", "sin anuncio", st.REF))
BANDS = ("mañana", "tarde", "noche")


def table():
    rows = bench.load_runs(E.EXPERIMENT)
    t, _ = bench.select(rows, "deichmann", bench.EVAL, names=[v.name for v in E.variants()])
    return t


def bands(t):
    """{(paciente, semilla): franja} según la comida después de la cual empieza la sesión."""
    w = bench.get_world("deichmann")
    idx = {w.patients[k].name: k for k in range(len(w.patients))}
    out = {}
    for (p, seed), r in next(iter(t.values())).items():
        plan = make_day_plan(np.random.default_rng([seed, 2]), w.patients[idx[p]], r["sesion"], seed=seed)
        start = plan.planned[0].t_start
        meal = max(i for i, m in enumerate(plan.meals) if m.t < start)
        out[(p, seed)] = BANDS[meal]
    return out


def _bars(ax, groups, series, value, labels, w=None):
    """Barras agrupadas: ``series`` = [(leyenda, color, rows)], ``value(rows, grupo)``."""
    n = len(series)
    w = w or 0.8 / n
    x = np.arange(len(groups))
    for i, (legend, color, rows) in enumerate(series):
        vals = [value(rows, g) for g in groups]
        pos = x + (i - (n - 1) / 2) * w
        ax.bar(pos, vals, w * 0.92, color=color, label=legend, zorder=2)
        for xi, v in zip(pos, vals):
            ax.text(xi, v + 0.3, f"{v:.0f}", ha="center", va="bottom", fontsize=5.8, color=st.INK2)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.grid(axis="x", visible=False)
    ax.margins(y=0.1)


def fig_anuncio(t):
    plt = st.plt
    keys = next(iter(t.values()))
    by_type = {s: [k for k, r in keys.items() if r["sesion"] == s] for s in E.SESSIONS}
    labels = [SESSION_LABELS[s].replace("aeróbico ", "aeróbico\n") for s in E.SESSIONS]
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.9), sharey=True)
    for ax, strategy in zip(axes, (MPC, CALC)):
        series = [(leg, c, t[E.name(strategy, opt)]) for opt, leg, c in OPTIONS]
        _bars(ax, E.SESSIONS, series, lambda rs, s: np.mean([rs[k]["tbr70_ej"] for k in by_type[s]]), labels)
        ax.set_title(strategy, loc="left")
    axes[0].set_ylabel("% del tiempo bajo 70 mg/dL\n(sesión + 4 h)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=5, fontsize=7, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    st.save(fig, "ej_resumen_anuncio.png")


def fig_franja(t, band):
    plt = st.plt
    groups = {b: [k for k, v in band.items() if v == b] for b in BANDS}
    series = [("MPC · todo", st.SEQ[12], t[E.name(MPC, "al inicio del día")]),
              ("MPC · hora y tipo", st.SEQ[9], t[E.name(MPC, "hora y tipo")]),
              ("MPC · sin anuncio", st.SEQ[4], t[E.name(MPC, "sin anunciar")]),
              ("Calculadora · todo", st.ORANGE, t[E.name(CALC, "al inicio del día")]),
              ("Calculadora · sin anuncio", "#f6b89c", t[E.name(CALC, "sin anunciar")])]
    hours = {"mañana": "8–10 h", "tarde": "14–16 h", "noche": "20:30–22 h"}
    labels = [f"{b}\n{hours[b]}" for b in BANDS]
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.9))
    _bars(axes[0], BANDS, series, lambda rs, b: np.mean([rs[k]["tbr70_ej"] for k in groups[b]]), labels)
    axes[0].set_title("Bajo 70 mg/dL en la ventana del ejercicio (%)", loc="left")
    _bars(axes[1], BANDS, series, lambda rs, b: np.mean([rs[k]["alarmas_noche"] for k in groups[b]]), labels)
    for txt in axes[1].texts:      # los despertares van con un decimal
        txt.set_text("")
    for i, (_, _, rs) in enumerate(series):
        for j, b in enumerate(BANDS):
            v = np.mean([rs[k]["alarmas_noche"] for k in groups[b]])
            axes[1].text(j + (i - 2) * 0.16, v + 0.02, f"{v:.1f}", ha="center", va="bottom", fontsize=5.8,
                         color=st.INK2)
    axes[1].set_title("Despertares por noche (alarmas tras las 22:30)", loc="left")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=5, fontsize=7, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    st.save(fig, "ej_resumen_franja.png")


def main():
    st.setup()
    t = table()
    fig_anuncio(t)
    fig_franja(t, bands(t))


if __name__ == "__main__":
    main()
