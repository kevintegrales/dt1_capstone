"""Figuras del documento explicativo archivo/documentos_previos/explicacion/explicacion_gemelo_mpc.tex.

1. ``ident_valle.png``: por qué p3 y la absorción de las comidas se compensan (valle del error).
2. ``ruido_sensor.png``: qué es el ruido v_k del CGM y por qué no es blanco.
3. ``kalman_seguimiento.png``: el filtro de Kalman sigue al paciente y descubre una colación no registrada (d).
4. ``fc_intervalos.png``: de la frecuencia cardíaca a la intensidad del modelo, minuto a minuto.
5. ``escenarios.png``: qué se sortea en cada escenario y cómo se ven las trayectorias.
6. ``persistencia.png``: la persistencia y la predicción del MPC sobre un día real de HUPA-0027 (datos públicos).

Uso:  python archivo/scripts/explicacion_figuras.py [--sin-hupa]
Las figuras 5 y 6 usan HUPA-0027 desde la caché local de la plataforma (datos_locales/, fuera de git).
"""

import argparse
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import matplotlib  # noqa: E402
import matplotlib.ticker  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from mpc.config import EstimatorSettings, ScenarioSettings  # noqa: E402
from mpc.estimation import StateEstimator  # noqa: E402
from t1dsim import default_params, simulate, update  # noqa: E402
from t1dsim.exercise_hr import HRProfile, hr_reserve_fraction, hr_to_ac, hr_to_vo2pct  # noqa: E402
from t1dsim.fit import DayProblem, FitSettings, _to_theta  # noqa: E402
from t1dsim.layout import U  # noqa: E402
from t1dsim.sensor import SensorModel  # noqa: E402
from t1dsim.steady_state import initial_states  # noqa: E402
from t1dsim.synthetic import synthetic_day  # noqa: E402

OUT = ROOT / "archivo" / "documentos_previos" / "explicacion" / "figuras"
BLUE, ORANGE, PURPLE, GREEN, RED = "#2a78d6", "#eb6834", "#7a4fb5", "#3a8f5c", "#c0504d"
INK, INK2, GRID, RANGE = "#1d1d1d", "#55534f", "#e4e3df", "#eef4ea"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.titlesize": 9.5, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "legend.frameon": False, "legend.fontsize": 8})

MEALS = [(60, 45.0, 0.9, 45.0), (360, 70.0, 0.9, 45.0), (720, 60.0, 0.9, 45.0)]   # 7:00, 12:00, 18:00
BOLUSES = [(55, 4.5), (355, 7.0), (715, 6.0)]


def style(ax, glucose=False):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    if glucose:
        ax.axhspan(70, 180, color=RANGE, lw=0, zorder=0)


def hours(t, tod0=360.0):
    return (tod0 + np.asarray(t, float)) / 60.0


def hour_ticks(ax, lo, hi, step=2):
    ticks = np.arange(np.ceil(lo), np.floor(hi) + 1, step)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{int(h) % 24:02d}:00" for h in ticks])


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"→ {(OUT / name).relative_to(ROOT)}")


# ---------------------------------------------------------------------------- 1. identificabilidad
def fig_identifiability():
    true = update(default_params(), p1=0.008, p3=2.2e-5, Gb=115.0)
    day, truth = synthetic_day(true, meals=MEALS, boluses=BOLUSES, seed=3, n_minutes=1080)
    settings = FitSettings(fit_p1=False, fit_Gb=False)
    prob = DayProblem(day, update(default_params(), p1=0.008, Gb=115.0), settings)
    p3s = np.exp(np.linspace(np.log(1.0e-5), np.log(4.5e-5), 41))
    fs = np.linspace(0.4, 1.8, 41)
    thetas = []
    for p3 in p3s:
        for f in fs:
            th = []
            for nm in prob.names:
                if nm == "p3":
                    th.append(_to_theta("p3", p3))
                elif nm.startswith("f_"):
                    th.append(_to_theta(nm, f))
                else:
                    th.append(_to_theta(nm, 45.0))
            thetas.append(th)
    thetas = np.array(thetas)
    res = np.concatenate([prob.residuals_batch(thetas[i:i + 400]) for i in range(0, len(thetas), 400)])
    rms = np.sqrt(np.mean(res ** 2, axis=1)).reshape(len(p3s), len(fs))

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.7), gridspec_kw={"width_ratios": [1, 1.35]})
    cs = a1.contourf(fs, p3s * 1e5, rms, levels=[8, 10, 12, 15, 20, 30, 45, 70, 120], cmap="Purples_r")
    fig.colorbar(cs, ax=a1, label="error típico del ajuste [mg/dL]")
    best_f = fs[np.argmin(rms, axis=1)]
    a1.plot(best_f, p3s * 1e5, color=ORANGE, lw=1.6, label="mejor $f$ para cada $p_3$")
    a1.plot(0.9, 2.2, "o", color="white", mec=INK, ms=7, label="valor verdadero")
    a1.set_xlabel("absorción de las comidas $f$ (todas iguales)")
    a1.set_ylabel("sensibilidad $p_3$ [$10^{-5}$]")
    a1.set_yscale("log")
    a1.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    a1.set_yticks([1, 1.5, 2.2, 3, 4.5])
    a1.set_yticklabels(["1", "1,5", "2,2", "3", "4,5"])
    a1.legend(loc="upper left", fontsize=7.5, frameon=True)
    a1.set_title("A. El error forma un valle diagonal")

    style(a2, glucose=True)
    t_cgm = np.asarray(day.cgm_t)
    a2.scatter(hours(t_cgm), day.cgm, s=6, color=INK, zorder=4, label="CGM (con ruido)")
    for k, (p3, color, lab) in enumerate([(1.5e-5, BLUE, "poca sensibilidad, poca absorción"),
                                          (3.0e-5, ORANGE, "mucha sensibilidad, mucha absorción")]):
        i = int(np.argmin(np.abs(p3s - p3)))
        f = best_f[i]
        th = thetas[i * len(fs) + int(np.argmin(np.abs(fs - f)))]
        sim = prob.simulate_batch(th[None])
        a2.plot(hours(np.arange(sim.Gcgm.shape[1])), sim.Gcgm[0], color=color, lw=1.8,
                label=f"{lab}: $p_3$={p3 * 1e5:.1f}·$10^{{-5}}$, $f$={f:.2f} (error {rms[i].min():.0f})".replace(".", ","))
    a2.set_ylabel("glucosa [mg/dL]")
    hour_ticks(a2, 6, 24, 3)
    a2.set_xlim(6, 24)
    a2.legend(loc="upper left", bbox_to_anchor=(0, -0.13), ncol=1)
    a2.set_title("B. Dos combinaciones muy distintas explican el mismo día")
    fig.tight_layout()
    save(fig, "ident_valle.png")


# ---------------------------------------------------------------------------- 2. ruido del sensor
def fig_sensor_noise():
    params = update(default_params(), p1=0.008, p3=2.2e-5, Gb=115.0)
    day, truth = synthetic_day(params, meals=MEALS, boluses=BOLUSES, seed=11, n_minutes=1080)
    t = np.asarray(day.cgm_t, int)
    v = np.asarray(day.cgm) - truth["Gcgm"][t]
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(11, 3.2), gridspec_kw={"width_ratios": [1.6, 1, 1]})
    style(a1, glucose=True)
    a1.plot(hours(np.arange(truth["G"].size)), truth["G"], color=INK2, lw=1, ls="--", label="glucosa en sangre $G$")
    a1.plot(hours(np.arange(truth["Gcgm"].size)), truth["Gcgm"], color=BLUE, lw=1.8,
            label="intersticial $G_{cgm}$ (lo que mide el sensor)")
    a1.scatter(hours(t), day.cgm, s=6, color=INK, zorder=4, label="lecturas $y_k=G_{cgm}(t_k)+v_k$")
    a1.set_xlim(14, 20)
    hour_ticks(a1, 14, 20, 1)
    a1.set_ylabel("glucosa [mg/dL]")
    a1.legend(loc="upper right", fontsize=7)
    a1.set_title("A. Lo que mide el sensor (zoom 14–20 h)")
    style(a2)
    a2.plot(hours(t), v, color=PURPLE, lw=1)
    a2.axhline(0, color=INK2, lw=0.8)
    a2.set_xlim(6, 24)
    hour_ticks(a2, 6, 24, 6)
    a2.set_ylabel("$v_k$ [mg/dL]")
    a2.set_title("B. El error $v_k$ en el día")
    style(a3)
    a3.scatter(v[:-1], v[1:], s=5, color=PURPLE, alpha=0.6)
    rho = np.corrcoef(v[:-1], v[1:])[0, 1]
    a3.set_xlabel("$v_k$")
    a3.set_ylabel("$v_{k+1}$")
    a3.set_title("C. Tiene memoria: correlación " + f"{rho:.2f}".replace(".", ","))
    lim = np.abs(v).max() * 1.1
    a3.set_xlim(-lim, lim)
    a3.set_ylim(-lim, lim)
    fig.tight_layout()
    save(fig, "ruido_sensor.png")
    return float(np.std(v)), float(rho)


# ---------------------------------------------------------------------------- 3. filtro de Kalman
def fig_kalman():
    params = update(default_params(), p1=0.008, p3=2.2e-5, Gb=115.0)
    snack = (540, 35.0, 0.9, 30.0)     # 15:00, colación NO registrada
    day, truth = synthetic_day(params, meals=MEALS + [snack], boluses=BOLUSES, seed=5, n_minutes=1080)
    ub = float(day.ub_series[0])
    out = {}
    for mode in ("ukf", "open_loop"):
        est = StateEstimator(update(params, Ib=day.Ib), ub, replace(EstimatorSettings(), mode=mode), tod0=360.0,
                             horizon=1200)
        for tb, u in BOLUSES:
            est.add_bolus(tb, u)
        for tm, g, f, tau in MEALS:
            est.add_meal(tm, g, tau=tau, f=f)
        ts, gs, sd, ds = [], [], [], []
        for tk, yk in zip(day.cgm_t, day.cgm):
            est.update(int(tk), float(yk))
            ts.append(int(tk))
            gs.append(float(est.z()[3]))
            sd.append(float(np.sqrt(max(est.P[3, 3], 0.0))))
            ds.append(est.d)
        out[mode] = (np.array(ts), np.array(gs), np.array(sd), np.array(ds))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.2), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    style(a1, glucose=True)
    tt = np.arange(truth["Gcgm"].size)
    a1.plot(hours(tt), truth["Gcgm"], color=INK2, lw=1, ls="--", label="glucosa real (intersticial)")
    a1.scatter(hours(day.cgm_t), day.cgm, s=6, color=INK, zorder=4, label="lecturas del CGM")
    ts, gs, sd, ds = out["open_loop"]
    a1.plot(hours(ts), gs, color=ORANGE, lw=1.6, label="gemelo solo con lo registrado (sin filtro)")
    ts, gs, sd, ds = out["ukf"]
    a1.fill_between(hours(ts), gs - 2 * sd, gs + 2 * sd, color=BLUE, alpha=0.18, lw=0)
    a1.plot(hours(ts), gs, color=BLUE, lw=1.8, label="gemelo + filtro de Kalman (±2σ)")
    for tm, g, *_ in MEALS:
        a1.axvline(hours(tm), color=GREEN, lw=0.8, ls=":")
    a1.axvline(hours(snack[0]), color=RED, lw=1.2, ls="--")
    a1.text(hours(snack[0]) + 0.1, 290, "colación de 35 g\nno registrada", color=RED, fontsize=7.5, va="top")
    a1.set_ylim(40, 300)
    a1.set_ylabel("glucosa [mg/dL]")
    a1.legend(loc="upper left", ncol=2, fontsize=7.5)
    a1.set_title("A. Seguimiento: el filtro corrige el gemelo con cada lectura")
    style(a2)
    a2.plot(hours(ts), ds, color=PURPLE, lw=1.6)
    a2.axhline(0, color=INK2, lw=0.8)
    a2.axvline(hours(snack[0]), color=RED, lw=1.2, ls="--")
    a2.set_ylabel("$d$ [mg/kg/min]")
    a2.set_title("B. La perturbación estimada $d$ «descubre» la colación")
    hour_ticks(a2, 6, 24, 2)
    a2.set_xlim(6, 24)
    fig.tight_layout()
    save(fig, "kalman_seguimiento.png")


# ---------------------------------------------------------------------------- 4. frecuencia cardíaca
def fig_heart_rate():
    prof = HRProfile(hr_rest=62.0, hr_max=190.0, vo2max=45.0)
    minutes = np.arange(0, 50)
    hr = np.full(minutes.size, 105.0)
    hr[:8] = np.linspace(85, 125, 8)                      # calentamiento
    for k in range(6):                                    # 6 × (3 min fuerte + 2 min suave)
        a = 8 + 5 * k
        hr[a:a + 3] = 172.0
        hr[a + 3:a + 5] = 132.0
    hr[38:] = np.linspace(140, 95, 12)                    # vuelta a la calma
    rng = np.random.default_rng(1)
    hr = hr + rng.normal(0, 2.5, hr.size)
    hrr, vo2, ac = hr_reserve_fraction(hr, prof), hr_to_vo2pct(hr, prof), hr_to_ac(hr, prof)

    params = update(default_params(), p1=0.008, p3=2.2e-5, Gb=115.0)
    t0 = 600                                              # 16:00
    day, _ = synthetic_day(params, meals=MEALS, boluses=BOLUSES, seed=0, n_minutes=1080)
    base = day.inputs(0.9, 45.0)
    x0 = initial_states(update(params, Ib=day.Ib), n=1, ub=float(day.ub_series[0]))
    variants = {"FC medida minuto a minuto": ac,
                "intensidad promedio constante": np.full(ac.size, ac.mean()),
                "misma intensidad, 25 % más larga": None}
    traces = {}
    for name, prof_ac in variants.items():
        inp = base.copy()
        if prof_ac is None:
            long = np.interp(np.linspace(0, ac.size - 1, int(ac.size * 1.25)), np.arange(ac.size), ac)
            inp[t0:t0 + long.size, U["AC"]] = long
        else:
            inp[t0:t0 + ac.size, U["AC"]] = prof_ac
        traces[name] = simulate(x0, update(params, Ib=day.Ib), inp).Gcgm[0]
    inp = base.copy()
    traces["sin ejercicio"] = simulate(x0, update(params, Ib=day.Ib), inp).Gcgm[0]

    fig, axes = plt.subplots(1, 4, figsize=(12.5, 3.0), gridspec_kw={"width_ratios": [1, 1, 1, 1.6]})
    for ax, y, lab, title, color in [(axes[0], hr, "FC [lpm]", "1. FC del reloj", INK),
                                     (axes[1], 100 * hrr, "FC de reserva [%]", "2. FC de reserva", BLUE),
                                     (axes[2], ac, "intensidad del modelo [counts/min]", "3. Lo que recibe Deichmann",
                                      PURPLE)]:
        style(ax)
        ax.plot(minutes, y, color=color, lw=1.5)
        ax.set_xlabel("minuto de la sesión")
        ax.set_ylabel(lab)
        ax.set_title(title)
    axes[0].axhline(prof.hr_rest, color=INK2, lw=0.8, ls=":")
    axes[0].axhline(prof.hr_max, color=INK2, lw=0.8, ls=":")
    axes[0].text(1, prof.hr_max - 3, "FC máx", fontsize=7, color=INK2, va="top")
    axes[0].text(1, prof.hr_rest + 3, "FC reposo", fontsize=7, color=INK2)
    ax = axes[3]
    style(ax, glucose=True)
    colors = {"FC medida minuto a minuto": PURPLE, "intensidad promedio constante": ORANGE,
              "misma intensidad, 25 % más larga": BLUE, "sin ejercicio": INK2}
    tt = np.arange(traces["sin ejercicio"].size)
    for name, g in traces.items():
        ax.plot(hours(tt), g, color=colors[name], lw=1.6 if name != "sin ejercicio" else 1.0,
                ls="--" if name == "sin ejercicio" else "-", label=name)
    ax.axvspan(hours(t0), hours(t0 + ac.size), color=GREEN, alpha=0.12, lw=0)
    ax.set_xlim(15, 24)
    hour_ticks(ax, 15, 24, 2)
    ax.set_ylabel("glucosa [mg/dL]")
    ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=7)
    ax.set_title("4. Efecto en la glucosa (sesión a las 16:00)")
    fig.tight_layout()
    save(fig, "fc_intervalos.png")


# ---------------------------------------------------------------------------- 5 y 6. HUPA-0027
def hupa_example(seed=0):
    import p3_prediccion_seguimiento as p3

    days = p3.load_days("HUPA-0027", str(ROOT / "datos_locales"))
    k = p3.pick_day(days, "2021-05-30", 300)
    day = days[k]
    meals = p3.candidate_meals(day, 300)
    t_meal, grams = min(meals, key=lambda m: abs((day.tod0 + m[0]) % 1440 - (16 * 60 + 53)))
    bolus = sum(u for t, u in day.boluses if p3.DECLARED_WINDOW[0] <= t - t_meal <= p3.DECLARED_WINDOW[1])
    fit, f, tau, x0 = p3.fit_twin(days, k, 3)
    track_t, track_g, nominal, band, _ = p3.run(day, fit, f, tau, x0, t_meal, 300, 200, seed)
    return day, t_meal, grams, bolus, track_t, track_g, nominal, band


def fig_scenarios(ex):
    day, t_meal, grams, bolus, track_t, track_g, nominal, band = ex
    s = ScenarioSettings()
    rng = np.random.default_rng(0)
    draws = {"gramos reales / declarados": np.exp(rng.normal(0, s.carb_log_sd, 4000)),
             "absorción $f$ / referencia": np.exp(rng.normal(0, s.meal_f_log_sd, 4000)),
             "tiempo de absorción $\\tau_m$ / ref.": np.exp(rng.normal(0, s.meal_tau_log_sd, 4000)),
             "intensidad y duración del ejercicio": np.exp(rng.normal(0, s.exercise_intensity_log_sd, 4000))}
    fig = plt.figure(figsize=(11, 3.6))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.9, 1, 1])
    ax = fig.add_subplot(gs[:, 0])
    style(ax, glucose=True)
    tt = hours(t_meal + np.arange(band.shape[1]), day.tod0)
    for i in range(1, 41):
        ax.plot(tt, band[i], color=PURPLE, lw=0.6, alpha=0.35)
    lo, hi = np.percentile(band, [5, 95], axis=0)
    ax.plot(tt, lo, color=PURPLE, lw=1, ls="--")
    ax.plot(tt, hi, color=PURPLE, lw=1, ls="--", label="percentiles 5 y 95 (200 escenarios)")
    ax.plot(tt, band[0], color=INK, lw=2, label="escenario 0 (nominal)")
    ax.plot([], [], color=PURPLE, lw=0.6, label="40 de los 200 escenarios")
    ax.set_ylabel("glucosa [mg/dL]")
    ax.set_xlabel("hora")
    hour_ticks(ax, tt[0], tt[-1], 1)
    ax.legend(loc="upper right", fontsize=7)
    ax.set_title(f"A. Una decisión en la comida ({grams:.0f} g): 200 futuros posibles")
    for k, (name, x) in enumerate(draws.items()):
        a = fig.add_subplot(gs[k // 2, 1 + k % 2])
        style(a)
        a.hist(x, bins=40, color=BLUE, alpha=0.8)
        a.axvline(1, color=INK, lw=1)
        a.set_yticks([])
        a.set_title(name, fontsize=8, fontweight="normal")
        a.set_xlim(0.3, 2.3)
    fig.text(0.62, -0.02, "B. Factores multiplicativos log-normales que se sortean por escenario "
             "(además: $p_1$, $p_3$, $G_b$ del ajuste y el estado actual del filtro)", fontsize=8, color=INK2)
    fig.tight_layout()
    save(fig, "escenarios.png")


def fig_persistence(ex):
    from t1dsim.metrics import rmsd

    day, t_meal, grams, bolus, track_t, track_g, nominal, band = ex
    cgm_t, cgm = np.asarray(day.cgm_t, float), np.asarray(day.cgm, float)
    H = band.shape[1] - 1
    t_lo, t_hi = t_meal - 240, t_meal + H + 30
    sel = (cgm_t >= t_lo) & (cgm_t <= t_hi)
    last = cgm[cgm_t <= t_meal][-1]
    tt = t_meal + np.arange(H + 1)
    lo, hi = np.percentile(band, [5, 95], axis=0)
    win = (cgm_t > t_meal) & (cgm_t <= t_meal + H)
    idx = (cgm_t[win] - t_meal).astype(int)
    e_p, e_m = rmsd(np.full(win.sum(), last), cgm[win]), rmsd(nominal[idx], cgm[win])
    h = lambda t: hours(t, day.tod0)  # noqa: E731

    fig, axes = plt.subplots(1, 2, figsize=(11, 3.7), sharey=True)
    for k, ax in enumerate(axes):
        style(ax, glucose=True)
        past = cgm_t <= t_meal
        ax.scatter(h(cgm_t[sel & past]), cgm[sel & past], s=9, color=INK, zorder=5, label="CGM hasta ahora")
        ax.scatter(h(cgm_t[sel & ~past]), cgm[sel & ~past], s=9, facecolor="white", edgecolor=INK, zorder=5,
                   label="CGM futuro (aún no visto)")
        ax.axvline(h(t_meal), color=RED, lw=1.1, ls="--")
        ax.plot(h(tt), np.full(tt.size, last), color=ORANGE, lw=2, label=f"persistencia (error {e_p:.0f} mg/dL)")
        if k == 1:
            ax.fill_between(h(tt), lo, hi, color=PURPLE, alpha=0.18, lw=0, label="escenarios del MPC (5–95 %)")
            ax.plot(h(tt), nominal, color=PURPLE, lw=2, label=f"predicción del MPC (error {e_m:.0f} mg/dL)")
        ax.text(h(t_meal) + 0.05, 335, f"ahora: comida de {grams:.0f} g\ny bolo de {bolus:.1f} U".replace(".", ","), color=RED,
                fontsize=7.5, va="top")
        ax.set_ylim(40, 340)
        ax.set_xlim(h(t_lo), h(t_hi))
        hour_ticks(ax, h(t_lo), h(t_hi), 2)
        ax.legend(loc="upper left", bbox_to_anchor=(0, -0.12), ncol=2, fontsize=7.5)
    axes[0].set_ylabel("glucosa [mg/dL]")
    axes[0].set_title("A. Persistencia: «en 5 h estaré igual que ahora»")
    axes[1].set_title("B. Lo mismo, más la predicción del MPC")
    fig.tight_layout()
    save(fig, "persistencia.png")
    return e_p, e_m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-hupa", action="store_true", help="no generar las figuras con HUPA-0027")
    args = ap.parse_args()
    fig_identifiability()
    sd, rho = fig_sensor_noise()
    print(f"ruido del sensor: desviación {sd:.1f} mg/dL, correlación {rho:.2f}")
    fig_kalman()
    fig_heart_rate()
    if not args.sin_hupa:
        ex = hupa_example()
        fig_scenarios(ex)
        e_p, e_m = fig_persistence(ex)
        print(f"HUPA-0027: persistencia {e_p:.1f} mg/dL, MPC {e_m:.1f} mg/dL")


if __name__ == "__main__":
    main()
