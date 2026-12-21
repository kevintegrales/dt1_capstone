"""Replays y pronósticos del gemelo de Deichmann sobre pacientes sorteados en tres perfiles de ejercicio.

Dos mundos «reales»:

* **mgipsim**: personas de la cohorte sorteada del Hovorka extendido de py-mgipsim (``mpc/practice.py``,
  ``mgipsim_person(k)`` con k ≥ 20): otro modelo que el gemelo.
* **deichmann**: personas de la cohorte sorteada del modelo de Deichmann con los efectos ocultos del mundo de prueba
  (``sampled_patient`` + ``real_patient``, como ``CohortWorld``): el mismo modelo que el gemelo (control).

Cada persona tiene un perfil de ejercicio (``mpc.bench.PROFILES``: sedentario, moderado, activo) que decide el tipo
de cada uno de sus días. Con la terapia habitual titulada se simulan ``--dias`` días de historial (lo registrado:
CGM, comidas anotadas, bolos, reloj). Luego, para cada día de prueba d+1 se ajusta el gemelo con los 14 días previos
(D11: comidas y Gb comunes, como ``scripts/gemelo/pronostico_ventanas.py``) y se mide:

* **replay**: el gemelo simulado en lazo abierto todo el día d+1 con lo registrado (parte del equilibrio con la
  primera lectura);
* **pronóstico**: desde cada lectura cada 30 min, el filtro de Kalman del MPC (UKF con la perturbación d) parte de
  lo observado y pronostica a 30, 60, 120 y 240 min, conociendo las comidas y bolos futuros («oráculo») o no
  («sin futuro», lo que ve el MPC). Se compara con la **persistencia** (la glucosa sigue igual).

Uso:  python archivo/scripts/replay_perfiles.py [--por-perfil 2] [--dias 28] [--procesos 4]
Salida: archivo/experimentos_intermedios/replay_perfiles/, archivo/experimentos_intermedios/figuras/replay_perfiles_*.png y archivo/experimentos_intermedios/resultados_replay_perfiles.md.

Prueba reducida con ajuste informado por la literatura (docs/rangos_parametros.md):
      python archivo/scripts/replay_perfiles.py --solo-mgipsim --por-perfil 1 --dias-prueba 4 --variante p3
  ``--variante``: "base" (como siempre), "p3" (resorte log-normal sobre p3, ``FitSettings.p3_prior_sd``) o
  "lit" (p3 y además resorte de comidas f ≈ 1 ± 0,15). Con cualquiera de estas opciones solo se escribe
  archivo/experimentos_intermedios/rangos_parametros/<variante>.json (no se tocan las figuras ni el informe).
"""

import os

for _var in ("NUMBA_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import argparse  # noqa: E402
import json  # noqa: E402
import multiprocessing  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc.bench import PROFILES  # noqa: E402
from mpc.forecast import ukf_forecast_modes  # noqa: E402
from mpc.practice import (Person, PracticeSettings, history, mgipsim_person, titrate)  # noqa: E402
from mpc.virtual_patients import cohort, real_patient, sampled_patient  # noqa: E402
from t1dsim.fit import PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS, FitSettings, fit_days  # noqa: E402
from t1dsim.inputs import MICRO, meal_ra  # noqa: E402
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, load_original  # noqa: E402
from t1dsim.validation import predict_day  # noqa: E402

HORIZONS = (30, 60, 120, 240)
MODES = ("oraculo", "sin_futuro")
PROFILE_NAMES = tuple(PROFILES)
SESSION_SEED = 950_000
OUT = ROOT / "archivo" / "experimentos_intermedios" / "replay_perfiles"
FIG = ROOT / "archivo" / "experimentos_intermedios" / "figuras"
DOC = ROOT / "archivo" / "experimentos_intermedios" / "resultados_replay_perfiles.md"
CACHE = ROOT / "datos_locales" / "replay_perfiles"


# ---------------------------------------------------------------------------- personas
def profile_sessions(index, profile, n_days):
    """Tipos de día de la persona según su perfil (sorteo fijo por persona)."""
    w = PROFILES[profile]
    rng = np.random.default_rng([SESSION_SEED, index])
    return tuple(str(s) for s in rng.choice(list(w), size=n_days, p=list(w.values())))


def make_subjects(per_profile, n_days, only_mgipsim=False):
    """[(mundo, perfil, Person)]: ``per_profile`` personas por perfil en cada mundo."""
    out = []
    n = per_profile * len(PROFILE_NAMES)
    for i in range(n):
        profile = PROFILE_NAMES[i % len(PROFILE_NAMES)]
        p = mgipsim_person(20 + i)                                   # cohorte sorteada (bases Patient_1, 2, …)
        out.append(("mgipsim", profile, replace(p, sessions=profile_sessions(p.index, profile, n_days))))
    if only_mgipsim:
        return out
    bases = cohort()
    for i in range(n):
        profile = PROFILE_NAMES[i % len(PROFILE_NAMES)]
        vp = sampled_patient(bases[i % len(bases)], i)
        index = 900 + i
        params = real_patient(vp, np.random.default_rng([SESSION_SEED, index, 1]))
        person = Person(name=f"deichmann {vp.name} (de {vp.info['base']})", base=vp, params=params, index=index)
        out.append(("deichmann", profile, replace(person, sessions=profile_sessions(index, profile, n_days))))
    return out


def _history_job(job):
    world, profile, person, n_days = job
    settings = replace(PracticeSettings(), history_days=n_days)
    calc, visits = titrate(person, settings)
    hist = history(person, calc, settings)
    drop = person_drop_4h(person) if world == "mgipsim" else float("nan")
    return {"world": world, "profile": profile, "name": person.name, "index": person.index,
            "basal": person.base.basal_u_per_day, "days": hist.days, "tdd": hist.tdd,
            "metrics": hist.metrics, "visits": len(visits), "icr": float(calc.icr), "cf": float(calc.cf),
            "caida_1U_4h": drop}


def person_drop_4h(person, t0=30):
    """Cambio de glucosa a las 4 h tras 1 U en ayunas en la persona de mGIPsim (como mgipsim_compatibilidad.py)."""
    from mpc.mgipsim import MGIPsimPatient
    pt = MGIPsimPatient(person.ext["params"], person.ext["basal_u_per_h"])
    g0 = pt.blood_glucose
    for k in range(t0 + 240):
        pt.step(0.0, 0.0, None, 1.0 if k == t0 else 0.0)
    return float(pt.blood_glucose - g0)


def twin_drop_4h(params, ub, t0=30):
    """Lo mismo en el gemelo ajustado."""
    from t1dsim.simulator import Simulator
    sim = Simulator(params, horizon=t0 + 241, tod0=480.0)
    sim.reset(ub=ub)
    sim.add_bolus(t0, 1.0)
    sim.advance_to(t0 + 240)
    G = sim.G_hist[0]
    return float(G[t0 + 240] - G[0])


# ---------------------------------------------------------------------------- ajuste, replay y pronóstico
def known_future(day, f, tau, h_max):
    """Lo registrado hasta el origen; después no hay comidas ni bolos («sin futuro»)."""
    n = day.n_minutes + h_max
    curves = [(t, meal_ra(n, [t], [g * 1e3], f, tau)) for t, g in day.meals]

    def known(t):
        ra, u = np.zeros(h_max), np.zeros(h_max)
        for tm, curve in curves:
            if tm <= t:
                ra += curve[t:t + h_max]
        for tb, units in day.boluses:
            if int(tb) == t:
                u[0] += units * MICRO
        return ra, u
    return known


VARIANTS = {"base": {},
            "p3": {"p3_prior_sd": 0.5},
            "lit": {"p3_prior_sd": 0.5, "meal_prior_sd": (0.15, 0.4)}}


def fit_settings(variant="base"):
    return FitSettings(**{**PREDICTION_SETTINGS.__dict__, "n_starts": 3, **VARIANTS[variant]})


def _test_job(job):
    key, days, d = job[:3]
    variant = job[3] if len(job) > 3 else "base"
    base = load_original("T1D-V1")
    window = days[max(0, d - PREDICTION_WINDOW_DAYS + 1):d + 1]
    target = days[d + 1]
    multi = fit_days(window, base, fit_settings(variant), share_meals=True, share_Gb=True)
    params = multi.days[-1].params
    f, tau = multi.shared("f", DEFAULT_MEAL_F), multi.shared("tau", DEFAULT_MEAL_TAU)
    rep = predict_day(target, params, f, tau)
    rows = ukf_forecast_modes(target, params, f, tau,
                              {"oraculo": None, "sin_futuro": known_future(target, f, tau, max(HORIZONS))},
                              horizons=HORIZONS)
    out = [(h, r["t"], r["obs"], r["pers"], r["oraculo"], r["sin_futuro"]) for h, rs in rows.items() for r in rs]
    return {"key": key, "d": d + 1, "session": target.info.get("tipo_de_sesion"), "fit_rmsd": float(multi.rmsd),
            "replay_rmsd": float(rep.rmsd), "p1": float(params["p1"]), "p3": float(params["p3"]),
            "Gb": float(params["Gb"]), "f": float(f), "tau": float(tau), "rows": out,
            "caida_1U_4h": twin_drop_4h(params, float(target.ub_series[0])),
            "trace": {"cgm_t": target.cgm_t.tolist(), "cgm": target.cgm.tolist(),
                      "replay": rep.Gcgm[:target.n_minutes + 1].tolist(), "meals": target.meals,
                      "boluses": target.boluses, "sessions": target.sessions, "tod0": target.tod0},
            "fit_trace": {"cgm_t": window[-1].cgm_t.tolist(), "cgm": window[-1].cgm.tolist(),
                          "fit": multi.days[-1].Gcgm[:window[-1].n_minutes + 1].tolist(),
                          "rmsd": float(multi.days[-1].rmsd), "session": window[-1].info.get("tipo_de_sesion"),
                          "tod0": window[-1].tod0}}


# ---------------------------------------------------------------------------- resumen
def rmse(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.sqrt(np.mean((a - b) ** 2))) if len(a) else float("nan")


def summarize(results, subjects):
    """RMSD por horizonte (persistencia, oráculo, sin futuro) por mundo, por perfil y por persona."""
    by_key = {}
    for r in results:
        by_key.setdefault(r["key"], []).append(r)
    info = {s["key"]: s for s in subjects}

    def table(keys):
        rows = np.array([row for k in keys for r in by_key[k] for row in r["rows"]], float)
        out = {}
        for h in HORIZONS:
            sub = rows[rows[:, 0] == h]
            out[str(h)] = {"n": int(len(sub)), "pers": rmse(sub[:, 3], sub[:, 2]), "oraculo": rmse(sub[:, 4], sub[:, 2]),
                           "sin_futuro": rmse(sub[:, 5], sub[:, 2])}
        reps = [r["replay_rmsd"] for k in keys for r in by_key[k]]
        out["replay_rmsd_mediana"] = float(np.median(reps))
        out["ajuste_rmsd_mediana"] = float(np.median([r["fit_rmsd"] for k in keys for r in by_key[k]]))
        return out

    summary = {"mundos": {}, "perfiles": {}, "personas": {}}
    for world in ("mgipsim", "deichmann"):
        keys = [k for k in by_key if info[k]["world"] == world]
        if not keys:
            continue
        summary["mundos"][world] = table(keys)
        for prof in PROFILE_NAMES:
            ks = [k for k in keys if info[k]["profile"] == prof]
            if ks:
                summary["perfiles"][f"{world}|{prof}"] = table(ks)
        for k in keys:
            summary["personas"][k] = {**{x: info[k][x] for x in ("world", "profile", "name", "basal", "tdd")},
                                      "tir": info[k]["metrics"].get("tir_pct"),
                                      "dias": len(by_key[k]), **table([k]),
                                      "p3_mediana": float(np.median([r["p3"] for r in by_key[k]])),
                                      "Gb_mediana": float(np.median([r["Gb"] for r in by_key[k]]))}
    return summary


# ---------------------------------------------------------------------------- figuras
def _hours(t, tod0):
    return (np.asarray(t, float) + tod0) / 60.0


def figures(results, subjects, summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIG.mkdir(parents=True, exist_ok=True)
    order = sorted(subjects, key=lambda s: (s["world"] != "mgipsim", PROFILE_NAMES.index(s["profile"]), s["index"]))
    by_key = {}
    for r in results:
        by_key.setdefault(r["key"], []).append(r)
    for rs in by_key.values():
        rs.sort(key=lambda r: r["d"])
    C = {"cgm": "#222222", "fit": "#1f77b4", "replay": "#d62728", "fc": "#2ca02c", "pers": "#9467bd"}
    ncol = len(PROFILE_NAMES) * 2 // 2
    nrow = int(np.ceil(len(order) / ncol))

    # 1) ajuste dentro de la ventana: el último día de la primera ventana de cada persona
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.6 * ncol, 2.7 * nrow), sharey=True, squeeze=False)
    for ax, s in zip(axes.flat, order):
        ft = by_key[s["key"]][0]["fit_trace"]
        ax.plot(_hours(ft["cgm_t"], ft["tod0"]), ft["cgm"], ".", ms=2.5, color=C["cgm"], label="CGM")
        ax.plot(_hours(np.arange(len(ft["fit"])), ft["tod0"]), ft["fit"], color=C["fit"], lw=1.4, label="gemelo ajustado")
        ax.axhspan(70, 180, color="#2ca02c", alpha=0.06)
        ax.set_title(f"{s['world']} · {s['profile']} · {ft['session']}\nRMSD ajuste {ft['rmsd']:.0f} mg/dL", fontsize=8.5)
        ax.tick_params(labelsize=7)
    for ax in axes.flat[len(order):]:
        ax.axis("off")
    axes.flat[0].legend(fontsize=7, loc="upper left")
    fig.supxlabel("hora del día", fontsize=9)
    fig.supylabel("glucosa [mg/dL]", fontsize=9)
    fig.suptitle("Ajuste del gemelo (14 días, comidas y Gb comunes): último día de la ventana", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "replay_perfiles_ajuste.png", dpi=130)
    plt.close(fig)

    # 2) fuera de la ventana: replay en lazo abierto y pronóstico a 60 min en un día de prueba (el de RMSD mediano)
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.6 * ncol, 2.7 * nrow), sharey=True, squeeze=False)
    for ax, s in zip(axes.flat, order):
        rs = by_key[s["key"]]
        r = sorted(rs, key=lambda x: x["replay_rmsd"])[len(rs) // 2]
        tr = r["trace"]
        ax.plot(_hours(tr["cgm_t"], tr["tod0"]), tr["cgm"], ".", ms=2.5, color=C["cgm"], label="CGM")
        ax.plot(_hours(np.arange(len(tr["replay"])), tr["tod0"]), tr["replay"], color=C["replay"], lw=1.2,
                label="replay (lazo abierto)")
        rows = np.array([row for row in r["rows"] if row[0] == 60], float)
        if len(rows):
            ax.plot(_hours(rows[:, 1] + 60, tr["tod0"]), rows[:, 4], "o", ms=3, color=C["fc"], label="pronóstico 60 min")
            ax.plot(_hours(rows[:, 1] + 60, tr["tod0"]), rows[:, 3], "x", ms=3, color=C["pers"], label="persistencia 60 min")
            e_fc, e_p = rmse(rows[:, 4], rows[:, 2]), rmse(rows[:, 3], rows[:, 2])
        else:
            e_fc = e_p = float("nan")
        for t, g in tr["meals"]:
            ax.axvline(_hours(t, tr["tod0"]), color="#ff7f0e", lw=0.6, alpha=0.6)
        for t0, t1, _ in tr["sessions"]:
            ax.axvspan(_hours(t0, tr["tod0"]), _hours(t1, tr["tod0"]), color="#8c564b", alpha=0.15)
        ax.axhspan(70, 180, color="#2ca02c", alpha=0.06)
        ax.set_title(f"{s['world']} · {s['profile']} · {r['session']} (día {r['d'] + 1})\n"
                     f"replay {r['replay_rmsd']:.0f} · 60 min: gemelo {e_fc:.0f} / persist. {e_p:.0f}", fontsize=8.5)
        ax.tick_params(labelsize=7)
    for ax in axes.flat[len(order):]:
        ax.axis("off")
    axes.flat[0].legend(fontsize=6.5, loc="upper left")
    fig.supxlabel("hora del día (naranja: comidas; café: ejercicio)", fontsize=9)
    fig.supylabel("glucosa [mg/dL]", fontsize=9)
    fig.suptitle("Día de prueba fuera de la ventana: replay y pronóstico a 60 min frente a la persistencia", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "replay_perfiles_prueba.png", dpi=130)
    plt.close(fig)

    # 3) RMSD por horizonte: gemelo (oráculo y sin futuro) frente a la persistencia, por mundo y perfil
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    styles = {"sedentario": "-", "moderado": "--", "activo": ":"}
    for ax, world in zip(axes, ("mgipsim", "deichmann")):
        for prof in PROFILE_NAMES:
            t = summary["perfiles"].get(f"{world}|{prof}")
            if not t:
                continue
            for name, color in (("pers", C["pers"]), ("oraculo", C["fc"]), ("sin_futuro", C["replay"])):
                ax.plot(HORIZONS, [t[str(h)][name] for h in HORIZONS], styles[prof], color=color, marker="o", ms=3)
        ax.set_title({"mgipsim": "Personas de mGIPsim (otro modelo)",
                      "deichmann": "Personas de Deichmann (mismo modelo, control)"}[world], fontsize=10)
        ax.set_xticks(HORIZONS)
        ax.set_xlabel("horizonte [min]")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("RMSD [mg/dL]")
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=C["pers"], label="persistencia"), Line2D([], [], color=C["fc"], label="gemelo, oráculo"),
               Line2D([], [], color=C["replay"], label="gemelo, sin futuro")]
    handles += [Line2D([], [], color="gray", ls=styles[p], label=p) for p in PROFILE_NAMES]
    axes[1].legend(handles=handles, fontsize=7.5)
    fig.suptitle("Error del pronóstico según el horizonte", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "replay_perfiles_horizontes.png", dpi=130)
    plt.close(fig)

    # 4) por persona: cociente RMSD gemelo (sin futuro) / persistencia a 60 y 120 min
    fig, ax = plt.subplots(figsize=(10, 3.6))
    keys = [s["key"] for s in order]
    x = np.arange(len(keys))
    for j, (h, color) in enumerate(((60, "#1f77b4"), (120, "#ff7f0e"))):
        ratio = [summary["personas"][k][str(h)]["sin_futuro"] / summary["personas"][k][str(h)]["pers"] for k in keys]
        ax.bar(x + (j - 0.5) * 0.38, ratio, 0.38, color=color, label=f"{h} min")
    ax.axhline(1.0, color="k", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{s['world'][:4]}\n{s['profile'][:4]}\n{s['index']}" for s in order], fontsize=7)
    ax.set_ylabel("RMSD gemelo / persistencia")
    ax.set_title("Bajo 1: el gemelo (sin conocer el futuro) le gana a la persistencia", fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "replay_perfiles_personas.png", dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------------- informe
def fmt(x):
    return "—" if x is None or not np.isfinite(x) else f"{x:.1f}".replace(".", ",")


def report(summary, meta):
    L = ["# Replays y pronóstico del gemelo de Deichmann en pacientes sorteados por perfil de ejercicio", "",
         f"Generado por `archivo/scripts/replay_perfiles.py` ({meta['minutos']:.1f} min de cómputo). "
         f"{meta['personas']} personas, {meta['dias']} días de historial cada una; días de prueba: del "
         f"{PREDICTION_WINDOW_DAYS + 1} al {meta['dias']} (gemelo ajustado con los 14 días previos). RMSD en mg/dL.", "",
         "- **Persistencia**: la glucosa a t + h es la lectura de t.",
         "- **Oráculo**: el gemelo conoce las comidas y bolos registrados después del origen (no realizable).",
         "- **Sin futuro**: después del origen no hay comidas ni bolos (lo que ve el MPC).",
         "- **Replay**: el gemelo en lazo abierto todo el día de prueba, con lo registrado.", ""]
    for scope, title in (("mundos", "Por mundo"), ("perfiles", "Por mundo y perfil")):
        L += [f"## {title}", "", "| Grupo | Ajuste (mediana) | Replay (mediana) | h | Persistencia | Oráculo | Sin futuro |",
              "|---|---:|---:|---:|---:|---:|---:|"]
        for name, t in summary[scope].items():
            for j, h in enumerate(HORIZONS):
                e = t[str(h)]
                head = (f"| {name.replace('|', ' · ')} | {fmt(t['ajuste_rmsd_mediana'])} | {fmt(t['replay_rmsd_mediana'])} "
                        if j == 0 else "| | | ")
                L.append(f"{head}| {h} | {fmt(e['pers'])} | {fmt(e['oraculo'])} | {fmt(e['sin_futuro'])} |")
        L.append("")
    L += ["## Por persona (60 y 120 min)", "",
          "| Persona | Mundo | Perfil | Basal [U/d] | TIR historial | Replay | 60: pers. / sin fut. | 120: pers. / sin fut. |",
          "|---|---|---|---:|---:|---:|---:|---:|"]
    for k, p in summary["personas"].items():
        L.append(f"| {p['name']} | {p['world']} | {p['profile']} | {fmt(p['basal'])} | {fmt(p['tir'])} % | "
                 f"{fmt(p['replay_rmsd_mediana'])} | {fmt(p['60']['pers'])} / {fmt(p['60']['sin_futuro'])} | "
                 f"{fmt(p['120']['pers'])} / {fmt(p['120']['sin_futuro'])} |")
    L += ["", "![Ajuste](figuras/replay_perfiles_ajuste.png)", "", "![Prueba](figuras/replay_perfiles_prueba.png)", "",
          "![Horizontes](figuras/replay_perfiles_horizontes.png)", "", "![Personas](figuras/replay_perfiles_personas.png)", ""]
    DOC.write_text("\n".join(L), encoding="utf-8")


# ---------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--por-perfil", type=int, default=2, help="personas por perfil en cada mundo")
    ap.add_argument("--dias", type=int, default=28, help="días de historial por persona")
    ap.add_argument("--procesos", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--solo-reporte", action="store_true")
    ap.add_argument("--solo-mgipsim", action="store_true", help="sin el mundo de control de Deichmann")
    ap.add_argument("--dias-prueba", type=int, default=None, help="solo los últimos N días de prueba por persona")
    ap.add_argument("--variante", choices=tuple(VARIANTS), default=None, help="ajuste informado por la literatura")
    args = ap.parse_args()
    quick = args.solo_mgipsim or args.dias_prueba is not None or args.variante is not None
    variant = args.variante or "base"
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    raw = CACHE / f"resultados_{args.por_perfil}_{args.dias}.pkl"
    if quick:
        raw = CACHE / f"rapida_{variant}_{args.por_perfil}_{args.dias}_{args.dias_prueba}_{int(args.solo_mgipsim)}.pkl"
    t0 = time.time()
    if args.solo_reporte:
        subjects, results, minutes = pickle.loads(raw.read_bytes())
    else:
        ctx = multiprocessing.get_context("spawn")
        with ProcessPoolExecutor(max_workers=args.procesos, mp_context=ctx) as pool:
            jobs = [(w, prof, p, args.dias) for w, prof, p in make_subjects(args.por_perfil, args.dias, args.solo_mgipsim)]
            hists = list(pool.map(_history_job, jobs))
            print(f"[{(time.time() - t0) / 60:4.1f} min] historiales listos", flush=True)
            subjects = []
            for h in hists:
                h["key"] = f"{h['world']}#{h['index']}"
                subjects.append({k: v for k, v in h.items() if k != "days"})
            first = PREDICTION_WINDOW_DAYS - 1
            if args.dias_prueba is not None:
                first = max(first, args.dias - 1 - args.dias_prueba)
            tests = [(h["key"], h["days"], d, variant) for h in hists for d in range(first, args.dias - 1)]
            results = []
            for i, r in enumerate(pool.map(_test_job, tests, chunksize=1)):
                results.append(r)
                if (i + 1) % 20 == 0:
                    print(f"[{(time.time() - t0) / 60:4.1f} min] {i + 1}/{len(tests)} días de prueba", flush=True)
        minutes = (time.time() - t0) / 60
        raw.write_bytes(pickle.dumps((subjects, results, minutes)))
    summary = summarize(results, subjects)
    if quick:
        quick_out = ROOT / "archivo" / "experimentos_intermedios" / "rangos_parametros"
        quick_out.mkdir(parents=True, exist_ok=True)
        for k, p in summary["personas"].items():
            s = next(x for x in subjects if x["key"] == k)
            rs = [r for r in results if r["key"] == k]
            p.update(icr_titulado=s.get("icr"), cf_titulado=s.get("cf"), caida_1U_persona=s.get("caida_1U_4h"),
                     caida_1U_gemelo=float(np.median([r["caida_1U_4h"] for r in rs])),
                     f_mediana=float(np.median([r["f"] for r in rs])))
        summary["meta"] = {"variante": variant, "ajuste": VARIANTS[variant], "minutos": minutes,
                           "por_perfil": args.por_perfil, "dias": args.dias, "dias_prueba": args.dias_prueba}
        (quick_out / f"{variant}.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"[{(time.time() - t0) / 60:4.1f} min] listo: archivo/experimentos_intermedios/rangos_parametros/{variant}.json")
        return
    (OUT / "resumen.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    figures(results, subjects, summary)
    report(summary, {"minutos": minutes, "personas": len(subjects), "dias": args.dias})
    print(f"[{(time.time() - t0) / 60:4.1f} min] listo: {DOC.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
