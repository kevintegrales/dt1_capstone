"""Genera las figuras del documento explicativo (docs/figuras/).

Uso:  python scripts/gemelo/make_figures.py
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))

import matplotlib.pyplot as plt  # noqa: E402
from _style import (AQUA, BLUE, GRID, INK2, ORANGE, RAMP3, REF, REF_DARK, SEQ, hline, hours_axis, save,  # noqa: E402
                    setup, shade)
from helpers import run_fig4  # noqa: E402

from t1dsim import ModelConfig, datasets as ds, default_params, simulate, update  # noqa: E402
from t1dsim.anaerobic import fit_session, residual_shape  # noqa: E402
from t1dsim.exercise_hr import HRProfile, hr_to_ac  # noqa: E402
from t1dsim.fit import FitSettings, fit_day, fit_days, meal_prior  # noqa: E402
from t1dsim.params import load_original  # noqa: E402
from t1dsim.simulator import Simulator  # noqa: E402
from t1dsim.synthetic import synthetic_day  # noqa: E402
from t1dsim.validation import fit_and_predict, horizon_forecast  # noqa: E402

RABASA_TITLES = ["25 % VO₂máx · bolo 100 %", "25 % VO₂máx · bolo 50 %", "50 % VO₂máx · bolo 50 %",
                 "50 % VO₂máx · bolo 25 %", "50 % VO₂máx · bolo 100 %", "50 % VO₂máx · bolo 50 %",
                 "75 % VO₂máx · bolo 100 %", "75 % VO₂máx · bolo 25 %"]


def fig_validation():
    fig, axes = plt.subplots(2, 4, figsize=(11, 4.6), sharey=True)
    for i, ax in enumerate(axes.flat):
        study = f"RabasaLhoret_{i + 1}"
        case = ds.validation_case(study)
        ref = ds.load_reference_output("validation", study)
        Gb = case.params["Gb"]
        t = np.arange(case.inputs.shape[0] + 1)
        preds = ds.validation_pred_cases(study)
        band = simulate(np.vstack([c.x0 for c in preds]), [c.params for c in preds],
                        np.stack([c.inputs for c in preds])).G - Gb
        ours = simulate(case.x0, case.params, case.inputs).G[0] - Gb
        shade(ax, case.info["PA_start"], case.info["PA_end"])
        ax.fill_between(t, np.percentile(band, 2.5, axis=0), np.percentile(band, 97.5, axis=0), color=BLUE,
                        alpha=0.12, lw=0, label="intervalo de predicción 95 % (nuestro)")
        ax.plot(t, ref["G"] - Gb, color=REF, lw=4.5, label="código original")
        ax.plot(t, ours, color=BLUE, lw=1.6, label="nuestra implementación")
        d = case.data
        ax.errorbar(d["time"], d["dG"], yerr=d["dG_sd"], fmt="o", ms=3.5, color=ORANGE, ecolor=ORANGE, elinewidth=0.8,
                    label="datos (media ± EE)", zorder=5)
        ax.set_title(RABASA_TITLES[i])
        if i % 4 == 0:
            ax.set_ylabel("ΔG = G − Gb [mg/dL]")
        if i >= 4:
            ax.set_xlabel("minutos desde la comida")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.04))
    fig.suptitle("Validación (estudio de Rabasa-Lhoret): nuestra reimplementación sobre el código original",
                 color="#0b0b0b", fontsize=10, y=1.0)
    fig.tight_layout(rect=(0, 0.05, 1, 0.98))
    save(fig, "validacion_rabasa.png")


def fig_full_day():
    fig, axes = plt.subplots(2, 3, figsize=(11, 5.2), sharey=True, sharex=True)
    scen = {s[0]: s for s in ds.fig4_scenarios()}
    rest = run_fig4(*scen["rest"][:4])[0].G_hist[0]
    for r, start in enumerate((240, 600)):
        for c, dur in enumerate((30, 60, 180)):
            ax = axes[r, c]
            shade(ax, start, start + dur)
            ax.plot(rest, color=REF, lw=1.8, label="sin ejercicio")
            for k, pct in enumerate((30, 60, 90)):
                name = f"pa{start:04d}_dur{dur:03d}_vo2{pct:02d}"
                if name in scen:
                    ax.plot(run_fig4(*scen[name][:4])[0].G_hist[0], color=RAMP3[k], lw=1.8, label=f"{pct} % VO₂máx")
            hline(ax, 70)
            ax.set_title(f"{'mañana (10:00)' if start == 240 else 'tarde (16:00)'} · {dur} min")
            hours_axis(ax)
            if c == 0:
                ax.set_ylabel("glucosa [mg/dL]")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.03))
    fig.suptitle("Fig. 4 reproducida: día completo con comidas a las 7, 13 y 19 h (bolos con la calculadora)",
                 fontsize=10, y=1.0)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "fig4_dia_completo.png")


def _inputs_axis(ax, label, top, show):
    """Eje derecho para las entradas (carbohidratos, insulina administrada), sin grilla propia."""
    tw = ax.twinx()
    tw.grid(False)
    tw.set_ylim(0, top)
    if show:
        tw.spines["right"].set_visible(True)
        tw.spines["right"].set_color(GRID)
        tw.set_ylabel(label, color=INK2)
    else:
        tw.tick_params(right=False, labelright=False)
    return tw


def fig_children():
    """Fig. 5: por día, glucosa y carbohidratos, insulina y sus entradas, acelerómetro e intensidad Y."""
    cols = [(p, d) for p in (3, 5) for d in (1, 2)]
    raws = {pd_: ds.patient_day_raw(*pd_)[1] for pd_ in cols}
    cho_top = 1.15 * max(r["meal"].max() for r in raws.values()) / 1e3
    bolus_top = 1.15 * max(r["u"].max() for r in raws.values()) / 1e6
    fig, axes = plt.subplots(3, 4, figsize=(12, 7.2), sharex=True, sharey="row",
                             gridspec_kw={"height_ratios": [1.5, 1, 1]})
    twins = [[None] * 4, [None] * 4]  # ejes derechos (entradas) de las dos primeras filas
    for c, (patient, day) in enumerate(cols):
        case = ds.patient_day_case(patient, day)
        dd = ds.patient_day_data(patient, day)
        inp = raws[(patient, day)]
        ref = ds.load_reference_output("patients", case.name)
        res = simulate(case.x0, case.params, case.inputs)
        t = np.arange(res.G.shape[1])
        ax_g, ax_i, ax_y = axes[:, c]
        for ax in axes[:, c]:
            for a, b, _ in dd.sessions:
                shade(ax, a, b)

        # Glucosa: CGM, código original, nuestra implementación; carbohidratos a la derecha
        ax_g.plot(ref["G"], color=REF, lw=4.5, label="código original")
        ax_g.plot(t, res.G[0], color=BLUE, lw=1.6, label="nuestra implementación")
        ax_g.plot(case.data["time"], case.data["Glc"], "o", ms=2.2, color=ORANGE, label="CGM", zorder=5)
        hline(ax_g, 70)
        ax_g.set_title(f"niño #{patient} · día {day}")
        tw = twins[0][c] = _inputs_axis(ax_g, "CHO [g]", cho_top, c == 3)
        k = np.nonzero(inp["meal"].to_numpy())[0]
        tw.vlines(k, 0, inp["meal"].to_numpy()[k] / 1e3, color=AQUA, lw=2.2, label="carbohidratos")

        # Insulina plasmática modelada; bolos y basal a la derecha
        ax_i.plot(ref["I"], color=REF, lw=4.5)
        ax_i.plot(t, res.state("I")[0], color=BLUE, lw=1.6, label="insulina plasmática I")
        tw = twins[1][c] = _inputs_axis(ax_i, "bolo [U] · basal [U/h]", bolus_top, c == 3)
        u = inp["u"].to_numpy()
        k = np.nonzero(u)[0]
        tw.vlines(k, 0, u[k] / 1e6, color=AQUA, lw=2.2, label="bolos")
        tw.plot(inp["time"], inp["ub"] * 60 / 1e6, color=AQUA, lw=1.4, ls="--", label="basal")

        # Acelerómetro (por minuto) e intensidad filtrada Y que usa el modelo
        ax_y.plot(ref["Y"], color=REF, lw=4.5)
        ax_y.plot(t, res.state("Y")[0], color=BLUE, lw=1.6, label="intensidad modelada Y")
        ax_y.plot(inp["time"], inp["AC"], color=INK2, lw=0.8, ls=":", label="acelerómetro AC", zorder=4)
        hours_axis(ax_y, start_hour=0)

    axes[0, 0].set_ylabel("glucosa [mg/dL]")
    axes[1, 0].set_ylabel("insulina [μU/mL]")
    axes[2, 0].set_ylabel("AC, Y [counts/min]")
    for row in range(3):
        handles, labels = axes[row, 0].get_legend_handles_labels()
        h2, l2 = twins[row][0].get_legend_handles_labels() if row < 2 else ([], [])
        axes[row, 0].legend(handles + h2, labels + l2, loc="upper left", fontsize=7)
    fig.suptitle("Fig. 5 reproducida: replay de 24 h con los parámetros personalizados del artículo "
                 "(gris claro = actividad física; gris grueso = código original)", fontsize=10, y=1.0)
    fig.tight_layout()
    save(fig, "ninos_replay.png")


def fig_sensor():
    params = default_params()
    day, truth = synthetic_day(params, sessions=[(600, 660, 4317.0, "aerobic")], seed=4)
    fig, ax = plt.subplots(figsize=(9, 3.2))
    shade(ax, 600, 660)
    ax.plot(truth["G"], color=BLUE, lw=1.8, label="glucosa en sangre (modelo)")
    ax.plot(truth["Gcgm"], color=AQUA, lw=1.8, label="glucosa intersticial (retardo 10 min)")
    ax.plot(day.cgm_t, day.cgm, "o", ms=2.5, color=ORANGE, label="lecturas del CGM (ruido y cada 5 min)", zorder=5)
    hours_axis(ax, start_hour=6)
    ax.set_ylabel("glucosa [mg/dL]")
    ax.set_xlim(0, 1440)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    ax.set_title("Fase 4 · lo que ve el sensor: retardo + ruido de Breton y Kovatchev + muestreo")
    save(fig, "sensor.png")
    zoom, axz = plt.subplots(figsize=(5, 3))
    sel = slice(330, 480)
    axz.plot(np.arange(1441)[sel], truth["G"][sel], color=BLUE, lw=1.8, label="sangre")
    axz.plot(np.arange(1441)[sel], truth["Gcgm"][sel], color=AQUA, lw=1.8, label="intersticial")
    axz.set_xlabel("minutos")
    axz.set_ylabel("glucosa [mg/dL]")
    axz.legend()
    axz.set_title("Zoom: el sensor va ~10 min atrasado")
    save(zoom, "sensor_zoom.png")


def fig_hr():
    hr = np.linspace(50, 195, 300)
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    for prof, color, label in ((HRProfile(50, 190, 60), BLUE, "FC máx = 190"), (HRProfile(50, 185, 60), ORANGE, "FC máx = 185")):
        ax.plot(hr, hr_to_ac(hr, prof), color=color, lw=2, label=label)
    hline(ax, 1500, "umbral de ejercicio (aY)", x=150)
    hline(ax, 5600, "umbral de alta intensidad (ah)", x=52)
    ax.axvline(155, color=REF_DARK, lw=0.8)
    ax.text(156, 300, "FC = 155", color=INK2, fontsize=7)
    ax.set_xlabel("frecuencia cardíaca [lpm]  (FC de reposo = 50, VO₂máx = 60)")
    ax.set_ylabel("AC [counts/min]")
    ax.legend(loc="upper left")
    ax.set_title("Fase 5 · de la FC a la «moneda» del modelo: 5 latidos de FC máx cambian el régimen")
    save(fig, "fc_a_ac.png")


def fig_personalization():
    base = load_original("T1D-V1")
    fig, axes = plt.subplots(2, 2, figsize=(11, 5.2), sharey=True)
    for r, patient in enumerate((3, 5)):
        d1, d2 = ds.patient_day_data(patient, 1), ds.patient_day_data(patient, 2)
        paper = fit_and_predict(d1, d2, base, FitSettings(n_starts=3), mode="paper")
        pred = fit_and_predict(d1, d2, base, FitSettings(n_starts=3), mode="prediction")
        ax = axes[r, 0]
        ax.plot(d1.cgm_t, d1.cgm, "o", ms=2.2, color=ORANGE, label="CGM", zorder=5)
        ax.plot(paper.fit.Gcgm, color=BLUE, lw=1.6, label=f"ajuste (RMSD {paper.fit.rmsd:.0f} mg/dL)")
        ax.set_title(f"niño #{patient} · día 1: ajuste de p1, p3, Gb y comidas")
        ax = axes[r, 1]
        ax.plot(d2.cgm_t, d2.cgm, "o", ms=2.2, color=ORANGE, label="CGM", zorder=5)
        ax.plot(paper.prediction.Gcgm, color=BLUE, lw=1.6, label=f"modo artículo (RMSD {paper.prediction.rmsd:.0f})")
        ax.plot(pred.prediction.Gcgm, color=AQUA, lw=1.6, label=f"modo predicción (RMSD {pred.prediction.rmsd:.0f})")
        ax.set_title(f"niño #{patient} · día 2: predicción")
        for ax in axes[r]:
            hours_axis(ax, start_hour=0)
            ax.legend(loc="upper left", fontsize=7)
        axes[r, 0].set_ylabel("glucosa [mg/dL]")
    fig.suptitle("Fase 6 · personalizar con el día 1 y predecir el día 2", fontsize=10, y=1.0)
    fig.tight_layout()
    save(fig, "personalizacion.png")


def _random_day(seed, true):
    r = np.random.default_rng(seed)
    meals = [(60 + int(r.integers(-20, 20)), float(r.uniform(30, 60)), float(r.uniform(0.7, 1.1)), float(r.uniform(35, 70))),
             (360 + int(r.integers(-30, 30)), float(r.uniform(50, 90)), float(r.uniform(0.7, 1.1)), float(r.uniform(35, 70))),
             (720 + int(r.integers(-30, 30)), float(r.uniform(40, 80)), float(r.uniform(0.7, 1.1)), float(r.uniform(35, 70)))]
    boluses = [(m[0] - 5, round(m[1] / 15 * 2) / 2) for m in meals]
    return synthetic_day(true, meals=meals, boluses=boluses, sessions=[(600, 660, 4317.0, "aerobic")], seed=seed)[0]


def identifiability_data(reps=8):
    true = update(default_params(), p1=0.008, p3=2.2e-5, Gb=115.0)
    configs = [("1 día, comidas libres", 1, None), ("1 día, con resorte", 1, (0.3, 0.4)),
               ("3 días, con resorte", 3, (0.3, 0.4))]
    out = {}
    for label, n_days, prior in configs:
        errs = []
        for rep in range(reps):
            days = [_random_day(100 * rep + k, true) for k in range(n_days)]
            multi = fit_days(days, default_params(), FitSettings(n_starts=2, seed=rep, meal_prior_sd=prior))
            errs.append(100 * abs(dict(zip(multi.shared_names, multi.shared_values))["p3"] / 2.2e-5 - 1))
        out[label] = np.array(errs)
    return out


def fig_identifiability(data):
    fig, ax = plt.subplots(figsize=(6.5, 3.2))
    rng = np.random.default_rng(0)
    for i, (label, errs) in enumerate(data.items()):
        ax.plot(i + rng.uniform(-0.12, 0.12, errs.size), errs, "o", ms=5, color=BLUE, alpha=0.75)
        med = np.median(errs)
        ax.plot([i - 0.25, i + 0.25], [med, med], color="#0b0b0b", lw=1.4)
        ax.text(i + 0.28, med, f"mediana {med:.0f} %", va="center", fontsize=7, color=INK2)
    ax.set_xticks(range(len(data)))
    ax.set_xticklabels(list(data))
    ax.set_xlim(-0.5, len(data) + 0.15)
    hline(ax, 20, "meta del plan: 20 %", x=len(data) - 0.65)
    ax.set_ylabel("error de p3 [%]")
    ax.set_title("Fase 6 · ¿se recupera la sensibilidad p3? (días sintéticos con ruido de sensor)")
    save(fig, "identificabilidad.png")


def horizon_data():
    base = load_original("T1D-V1")
    model, persist = {h: [] for h in (30, 60, 120, 240)}, {h: [] for h in (30, 60, 120, 240)}
    for patient in (1, 2, 3, 4, 5):
        d1, d2 = ds.patient_day_data(patient, 1), ds.patient_day_data(patient, 2)
        fit = fit_day(d1, base, FitSettings(n_starts=3))
        f, tau = meal_prior([fit])
        fc = horizon_forecast(d2, fit.params, f, tau)
        at = dict(zip(d2.cgm_t, d2.cgm))
        for h in fc.horizons:
            model[h].append(fc.rmsd[h])
            m, o = [], []
            for t0 in fc.origins:
                if t0 + h in at:
                    m.append(at[t0])
                    o.append(at[t0 + h])
            persist[h].append(float(np.sqrt(np.mean((np.array(m) - np.array(o)) ** 2))))
    return model, persist


def fig_horizon(model, persist):
    hs = sorted(model)
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ym = [np.mean(model[h]) for h in hs]
    yp = [np.mean(persist[h]) for h in hs]
    ax.plot(hs, yp, "-o", color=REF, lw=2, ms=6, label="persistencia (la glucosa se queda igual)")
    ax.plot(hs, ym, "-o", color=BLUE, lw=2, ms=6, label="gemelo personalizado")
    hline(ax, 25, "meta RMSD 25 mg/dL", x=hs[0])
    ax.set_xticks(hs)
    ax.set_xlabel("horizonte de predicción [min]")
    ax.set_ylabel("RMSD [mg/dL] (media de 5 niños)")
    ax.legend(loc="upper left")
    ax.set_title("Fase 6 · predecir desde la lectura actual (día 2 de los niños)")
    save(fig, "horizonte.png")


def fig_mpc_demo():
    sim = Simulator(default_params(), horizon=1440, tod0=360)
    sim.add_meal(60, 45)
    sim.add_bolus(60, 3.0)
    sim.advance(420)  # 13:00, llega el almuerzo
    sim.add_meal(420, 70)
    many = sim.replicate(11)
    many.add_bolus(420, np.arange(11.0))
    many.advance(360)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    t = np.arange(420, 781)
    colors = np.array(SEQ)[np.linspace(2, len(SEQ) - 1, 11).astype(int)]
    for dose in range(11):
        ax.plot(t, many.G_hist[dose, 420:781], color=colors[dose], lw=1.6)
    ax.text(781, many.G_hist[0, 780], " 0 U", va="center", fontsize=7, color=INK2)
    ax.text(781, many.G_hist[10, 780], " 10 U", va="center", fontsize=7, color=INK2)
    ax.axhspan(70, 180, color="#f0efec", zorder=0, lw=0)
    ax.text(425, 72, "rango 70–180 mg/dL", fontsize=7, color=INK2, va="bottom")
    hours_axis(ax, start_hour=6, n_minutes=1440, step_h=1)
    ax.set_xlim(420, 800)
    ax.set_ylabel("glucosa [mg/dL]")
    ax.set_title("Fase 8 · lo que hará el MPC: copiar el estado y probar cada dosis (0 a 10 U, de claro a oscuro)")
    save(fig, "mpc_demo.png")


def fig_test_world():
    from t1dsim.test_world import sample_module_params

    params = default_params()
    world = sample_module_params(params, np.random.default_rng(3))
    world = dict(world, glu_k=0.04, circ_A=0.25)
    results = {}
    for label, p, cfg in (("modelo con que se decide", params, ModelConfig()),
                          ("mundo de prueba", world, ModelConfig.test_world())):
        sim = Simulator(p, config=cfg, horizon=2880, tod0=360)
        for t, g, u in ((60, 45, 3.0), (420, 70, 4.5), (780, 55, 3.5), (1500, 45, 3.0), (1860, 70, 4.5)):
            sim.add_meal(t, g)
            sim.add_bolus(t, u)
        sim.add_exercise(600, 690, 4317.0)
        sim.add_bolus(720, 2.0)  # corrección excesiva a propósito
        sim.advance(2880)
        results[label] = sim.G_hist[0]
    fig, ax = plt.subplots(figsize=(9, 3.2))
    shade(ax, 600, 690)
    for (label, G), color in zip(results.items(), (BLUE, ORANGE)):
        ax.plot(G, color=color, lw=1.7, label=label)
    hline(ax, 70)
    hours_axis(ax, start_hour=6, n_minutes=2880)
    ax.set_ylabel("glucosa [mg/dL]")
    ax.legend(loc="upper right")
    ax.set_title("Fase 9 · mismo día en el modelo de decisión y en el mundo de prueba (glucagón, p3(t), absorción)")
    save(fig, "mundo_prueba.png")


def fig_anaerobic():
    rng = np.random.default_rng(0)
    t = np.arange(0, 600, 5.0)
    resid = residual_shape(t, 200, 245, 35.0, 60.0) + rng.normal(0, 4.0, t.size)
    fit = fit_session(t, resid, 200, 245)
    fig, ax = plt.subplots(figsize=(6.5, 3))
    shade(ax, 200, 245)
    ax.plot(t, resid, "o", ms=3, color=ORANGE, label="residuo CGM − modelo (sintético)")
    ax.plot(t, residual_shape(t, 200, 245, fit.A, fit.T), color=BLUE, lw=2,
            label=f"forma ajustada: A = {fit.A:.0f} mg/dL, T = {fit.T:.0f} min")
    ax.set_xlabel("minutos")
    ax.set_ylabel("mg/dL")
    ax.legend(loc="upper right")
    ax.set_title("Fase 7 · residuo anaeróbico: escalón durante la sesión y caída exponencial")
    save(fig, "anaerobico.png")


def main():
    setup()
    print("Generando figuras:")
    fig_validation()
    fig_full_day()
    fig_children()
    fig_sensor()
    fig_hr()
    fig_personalization()
    fig_identifiability(identifiability_data())
    fig_horizon(*horizon_data())
    fig_mpc_demo()
    fig_test_world()
    fig_anaerobic()


if __name__ == "__main__":
    main()
