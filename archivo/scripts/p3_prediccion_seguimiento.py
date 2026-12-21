"""Figura de la P3: seguimiento del paciente con el filtro de Kalman y predicción del MPC en una comida.

Antes de la comida, el gemelo (ajuste D11 con los 14 días previos) sigue al paciente: en cada
lectura del CGM, el filtro de Kalman del MPC corrige su estado usando solo lecturas pasadas
(estimación en línea, no un ajuste a posteriori). En la comida se corta la información: el gemelo
simula hacia adelante el horizonte del MPC en comidas (5 h, ``MPCConfig.horizon_meal``) solo con lo
que la persona declaró (gramos y bolo), como hace el MPC al decidir. La banda son los escenarios
del MPC (error en los gramos, absorción, parámetros y estado según la covarianza del filtro).

Uso (requiere las credenciales de la plataforma, ver t1dsim/data/mcp_client.py):

    python archivo/scripts/p3_prediccion_seguimiento.py --codigo HUPA-0027 [--dia 2024-05-10] [--comida 0]

Sin ``--dia``, elige el día válido más reciente con una comida de día que tenga al menos 3 h de
seguimiento antes y 5 h de lecturas después. Los datos quedan en ``datos_locales/`` (fuera de git).
"""

import argparse
import textwrap
import sys
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from mpc.config import PLATFORM_15MIN, PLATFORM_15MIN_TAU_D, MPCConfig, ScenarioSettings  # noqa: E402
from mpc.estimation import StateEstimator  # noqa: E402
from mpc.scenarios import PlanningProblem, sample_scenarios  # noqa: E402
from t1dsim.fit import PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS, fit_days  # noqa: E402
from t1dsim.integrate import simulate  # noqa: E402
from t1dsim.layout import U  # noqa: E402
from t1dsim.metrics import rmsd  # noqa: E402
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, load_original, update  # noqa: E402
from t1dsim.steady_state import Ib_from_ub  # noqa: E402

OUT = ROOT / "docs" / "presentaciones" / "presentacion_3" / "figuras"

# Colores de las diapositivas de la P3 (archivo/scripts/p3_diapos_figuras.py)
PURPLE = "#87349c"     # MPC
BLUE = "#3a72a9"       # gemelo
INK = "#222222"
INK2 = "#555555"
GRID = "#e6e6e6"
MEAL = "#c0504d"
RANGE = "#e9f0e6"

MIN_TRACK = 180        # min de seguimiento antes de la comida
MIN_GRAMS = 15.0       # comida, no rescate
DECLARED_WINDOW = (-30, 20)   # bolo declarado con la comida: de 30 min antes (prebolo) a 20 min después


# ------------------------------------------------------------------ datos
def load_days(codigo, cache):
    from t1dsim.data.mcp_client import MCPClient
    from t1dsim.data.platform import PlatformSource, build_days

    client = MCPClient()
    client.initialize()
    source = PlatformSource(client, cache_dir=cache)
    patient = source.patient(codigo)
    first, last = date.fromisoformat(patient["primer_dia"]), date.fromisoformat(patient["ultimo_dia"])
    return build_days(source, codigo, first, last)


def candidate_meals(day, horizon):
    """Comidas de día (6:00–22:00) con seguimiento previo y lecturas suficientes después."""
    out = []
    cgm_t = np.asarray(day.cgm_t)
    for t, g in day.meals:
        tod = (day.tod0 + t) % 1440
        after = cgm_t[(cgm_t > t) & (cgm_t <= t + horizon)]
        if g >= MIN_GRAMS and 360 <= tod <= 1320 and t >= MIN_TRACK and t + horizon <= day.n_minutes \
                and after.size >= 0.7 * horizon / 15:
            out.append((int(t), float(g)))
    return out


def pick_day(days, dia, horizon):
    idx = [k for k, d in enumerate(days) if d.valid and k >= 1
           and sum(x.valid for x in days[max(0, k - PREDICTION_WINDOW_DAYS):k]) >= PREDICTION_WINDOW_DAYS // 2]
    if dia is not None:
        idx = [k for k in idx if days[k].info.get("dia") == dia]
        if not idx:
            raise SystemExit(f"{dia}: no es un día válido con suficientes días previos para el ajuste")
    for k in reversed(idx):
        if candidate_meals(days[k], horizon):
            return k
    raise SystemExit("no hay un día con una comida adecuada")


# ------------------------------------------------------------------ gemelo
def fit_twin(days, k, n_starts):
    """Ajuste D11 con los 14 días previos (comidas y Gb comunes), como en la validación de la plataforma."""
    window = [d for d in days[max(0, k - PREDICTION_WINDOW_DAYS):k] if d.valid]
    settings = replace(PREDICTION_SETTINGS, n_starts=n_starts)
    multi = fit_days(window, load_original("T1D-V1"), settings, share_meals=True, share_Gb=True)
    fit = multi.days[-1]
    f = multi.shared("f", DEFAULT_MEAL_F)
    tau = multi.shared("tau", DEFAULT_MEAL_TAU)
    x0 = fit.x_end if days[k - 1].valid else None
    return fit, f, tau, x0


def declared_only(day, t_meal):
    """El día tal como lo conoce el gemelo en la comida: lo pasado y lo declarado con ella, nada después."""
    hi = t_meal + DECLARED_WINDOW[1]
    return replace(day, meals=[m for m in day.meals if m[0] <= hi], boluses=[b for b in day.boluses if b[0] <= hi])


def run(day, fit, f, tau, x0, t_meal, horizon, n_scen, seed):
    params = update(fit.params, BW=day.weight)
    Ib = day.Ib if day.Ib is not None else Ib_from_ub(float(np.mean(day.ub_series)), params)
    params = update(params, Ib=Ib)
    n = day.n_minutes
    est = StateEstimator(params, float(day.ub_series[0]), PLATFORM_15MIN, tod0=day.tod0, G0=day.G0,
                         meal_f=f, meal_tau=tau, horizon=n + horizon + 1)
    known = declared_only(day, t_meal)
    inputs = known.inputs(f, tau)
    est.sim.timeline[0, :n] = inputs
    est.sim.timeline[0, n:] = inputs[-1]
    est.sim.timeline[0, n:, U["u"]] = 0.0
    if x0 is not None:
        est.sim.x[0] = x0

    # 1. Seguimiento: el filtro asimila cada lectura anterior a la comida
    track_t, track_g = [], []
    for t, y in zip(day.cgm_t, day.cgm):
        if t > t_meal:
            break
        est.update(int(t), float(y))
        track_t.append(int(t))
        track_g.append(float(est.z()[3]))
    est.update(t_meal, np.nan)  # avanza hasta la comida sin lectura nueva

    # 2. Predicción: solo lo declarado; d se apaga como en el MPC con datos de la plataforma
    seg = est.sim.timeline[:, t_meal:t_meal + horizon].copy()
    decay = np.exp(-np.arange(horizon) / PLATFORM_15MIN_TAU_D)
    seg[0, :, U["d"]] = est.d * decay
    nominal = simulate(est.sim.x, est.sim.P, seg, est.config).Gcgm[0]

    # 3. Escenarios del MPC alrededor del nominal
    memory = ScenarioSettings().meal_memory
    meals = [(t, g, f, tau) for t, g in known.meals if t >= t_meal - memory]
    problem = PlanningProblem(t0=t_meal, horizon=horizon, x0=est.x.copy(), cov=est.covariance(), d0=est.d,
                              params=est.params, base_inputs=est.sim.timeline[0, t_meal:t_meal + horizon].copy(),
                              s0=est.s, meals=meals, fit=fit, tau_d=PLATFORM_15MIN_TAU_D)
    sc = sample_scenarios(problem, n_scen, np.random.default_rng(seed), ScenarioSettings())
    band = simulate(sc.x0, sc.params, sc.inputs, est.config).Gcgm
    return np.array(track_t), np.array(track_g), nominal, band, est.resets


# ------------------------------------------------------------------ figura
def hhmm(day, t):
    m = int(round(day.tod0 + t)) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def make_figure(day, codigo, t_meal, grams, bolus, track_t, track_g, nominal, band, horizon, out):
    cgm_t, cgm = np.asarray(day.cgm_t, float), np.asarray(day.cgm, float)
    t_lo = max(0, t_meal - 6 * 60)
    t_hi = min(day.n_minutes, t_meal + horizon + 60)
    tt = t_meal + np.arange(horizon + 1)
    lo, hi = np.percentile(band, [5, 95], axis=0)

    win = (cgm_t > t_meal) & (cgm_t <= t_meal + horizon)
    idx = (cgm_t[win] - t_meal).astype(int)
    err = rmsd(nominal[idx], cgm[win])
    last = cgm[cgm_t <= t_meal][-1]
    err_persist = rmsd(np.full(win.sum(), last), cgm[win])
    inside = float(np.mean((cgm[win] >= lo[idx]) & (cgm[win] <= hi[idx]))) * 100
    pre = (cgm_t >= t_lo) & (cgm_t <= t_meal)
    track_err = rmsd(np.interp(cgm_t[pre], track_t, track_g), cgm[pre])

    hours = lambda t: (day.tod0 + np.asarray(t, float)) / 60  # noqa: E731
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.axhspan(70, 180, color=RANGE, lw=0, zorder=0)

    ax.fill_between(hours(tt), lo, hi, color=PURPLE, alpha=0.18, lw=0, zorder=2,
                    label="escenarios del MPC (5–95 %)")
    keep = track_t >= t_lo
    ax.plot(hours(track_t[keep]), track_g[keep], color=BLUE, lw=2.2, zorder=3,
            label="gemelo + filtro de Kalman (solo lecturas pasadas)")
    ax.plot(hours(tt), nominal, color=PURPLE, lw=2.2, zorder=4,
            label="predicción del MPC con lo declarado (5 h)")
    sel = (cgm_t >= t_lo) & (cgm_t <= t_hi)
    ax.scatter(hours(cgm_t[sel]), cgm[sel], s=10, color=INK, zorder=5, label="CGM medido")
    ax.axvline(hours(t_meal), color=MEAL, lw=1.2, ls="--", zorder=1)

    ymax = max(250, float(np.nanmax(cgm[sel])) + 30, float(hi.max()) + 20)
    ax.set_ylim(40, ymax)
    ax.set_xlim(hours(t_lo), hours(t_hi))
    ax.text(hours(t_meal), ymax - 8, f"  comida: {grams:.0f} g · bolo {bolus:.1f} U", color=INK, fontsize=8.5,
            va="top")
    ax.text(hours(t_meal) - 0.1, ymax - 8, "seguimiento  ", color=INK2, fontsize=8.5, va="top", ha="right")
    ax.text(hours(t_meal + horizon) - 0.1, ymax - 8, "predicción  ", color=INK2, fontsize=8.5, va="top", ha="right")
    ticks = np.arange(np.ceil(hours(t_lo)), np.floor(hours(t_hi)) + 1, 2)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{int(h) % 24:02d}:00" for h in ticks])
    ax.set_ylabel("glucosa [mg/dL]", color=INK2)
    ax.set_xlabel(f"hora local ({day.info.get('dia', day.name)})", color=INK2)
    ax.tick_params(colors=INK2)
    ax.set_title(f"{codigo}: el gemelo sigue al paciente y, en la comida, predice 5 h como el MPC",
                 color=INK, fontsize=10.5, fontweight="bold", loc="left")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.16), ncol=2, frameon=False, fontsize=8.5)
    note = textwrap.fill(
             f"Seguimiento: RMSD {track_err:.0f} mg/dL. Predicción a 5 h: RMSD {err:.0f} mg/dL "
             f"(«la glucosa seguirá igual»: {err_persist:.0f}); {inside:.0f} % de las lecturas dentro de la banda. "
             "Gemelo ajustado con los 14 días previos (D11); la predicción no usa ninguna lectura posterior a la comida.", 150)
    ax.text(0, -0.36, note, transform=ax.transAxes, color=INK2, fontsize=7.5, va="top")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"{out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}: seguimiento {track_err:.1f}, "
          f"predicción {err:.1f} (persistencia {err_persist:.1f}), dentro de la banda {inside:.0f} %")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigo", default="HUPA-0027")
    ap.add_argument("--dia", default=None, help="YYYY-MM-DD; por defecto, el más reciente con una comida adecuada")
    ap.add_argument("--comida", type=int, default=0, help="cuál de las comidas candidatas del día (0 = la primera)")
    ap.add_argument("--hora", default=None, help="HH:MM: la comida candidata más cercana a esa hora (en vez de --comida)")
    ap.add_argument("--horizonte", type=int, default=MPCConfig().horizon_meal)
    ap.add_argument("--escenarios", type=int, default=MPCConfig().n_certify)
    ap.add_argument("--n-starts", type=int, default=3)
    ap.add_argument("--semilla", type=int, default=0)
    ap.add_argument("--cache", default=str(ROOT / "datos_locales"))
    ap.add_argument("--salida", default=None)
    args = ap.parse_args()

    days = load_days(args.codigo, args.cache)
    k = pick_day(days, args.dia, args.horizonte)
    day = days[k]
    meals = candidate_meals(day, args.horizonte)
    if args.hora:
        hh, mm = map(int, args.hora.split(":"))
        t_meal, grams = min(meals, key=lambda m: abs((day.tod0 + m[0]) % 1440 - (60 * hh + mm)))
    else:
        t_meal, grams = meals[min(args.comida, len(meals) - 1)]
    bolus = sum(u for t, u in day.boluses if DECLARED_WINDOW[0] <= t - t_meal <= DECLARED_WINDOW[1])
    print(f"{args.codigo} {day.info.get('dia', day.name)}: comida de {grams:.0f} g a las {hhmm(day, t_meal)}, "
          f"bolo {bolus:.1f} U; ajustando el gemelo con los días previos…")
    fit, f, tau, x0 = fit_twin(days, k, args.n_starts)
    track_t, track_g, nominal, band, resets = run(day, fit, f, tau, x0, t_meal, args.horizonte, args.escenarios,
                                                  args.semilla)
    if resets:
        print(f"  aviso: el filtro se reinició en los minutos {resets}")
    out = Path(args.salida) if args.salida else OUT / f"prediccion_seguimiento_{args.codigo}.png"
    make_figure(day, args.codigo, t_meal, grams, bolus, track_t, track_g, nominal, band, args.horizonte, out)


if __name__ == "__main__":
    main()
