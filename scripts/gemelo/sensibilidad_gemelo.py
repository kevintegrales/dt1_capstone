"""Análisis de sensibilidad de los hiperparámetros de la personalización del gemelo (grupo A).

Pregunta: ¿qué hiperparámetros del ajuste (``t1dsim.fit.FitSettings`` y la ventana de días) importan, y cuánto
mejora o empeora el gemelo si se mueven respecto de la configuración actual?

Protocolo (todo **simulado**; sin datos de participantes):

1. **Personas con verdad conocida.** 12 personas del modelo de Deichmann (2 por cada paciente base de
   ``mpc.virtual_patients.cohort``) con los efectos ocultos del mundo de prueba, sensibilidad que cambia de un día
   a otro y colaciones sin anunciar (``mpc.practice``). Se sortean con semillas propias (``SA_INDEX``), distintas
   de las de la validación práctica y de las de evaluación.
2. **Historial.** Terapia habitual titulada y 28 días registrados (``mpc.practice.titrate`` e ``history``).
3. **Gemelo.** Como ``mpc.practice.fit_twin``: ventanas sin solapar de ``window`` días sobre los días 1–21, con
   p1 y p3 comunes en cada ventana; se usa la mediana de las ventanas. El ajuste parte de la población.
4. **Métricas.**
   * ``e_p3`` = |ln(p3 ajustado / p3 verdadero)| (error relativo de la sensibilidad);
   * ``e_cf`` = |ln(caída por 1 U en el gemelo / caída verdadera)|: la caída máxima de glucosa en 6 h tras 1 U
     desde el equilibrio, el «factor de corrección» del modelo; es lo que usa la dosificación;
   * ``rmse_h`` = error del pronóstico a h = 30, 60, 120 y 240 min en los días 22–28, como lo usaría el MPC
     (``t1dsim.validation.horizon_forecast``: corrige el nivel con el CGM y predice);
   * ``rmsd_fit`` = error del ajuste dentro de la muestra (mediana de las ventanas).
5. **Diseños.** (a) Un factor a la vez alrededor de la configuración actual (``RECOMMENDED_SETTINGS``, ventana de
   3 días, 3 arranques). (b) Cribado de Morris (r trayectorias, 4 niveles por factor).

Uso:
    python scripts/gemelo/sensibilidad_gemelo.py [--procesos 4] [--trayectorias 10] [--solo oat|morris] [--reporte]

Se puede cortar y retomar: cada (configuración, persona) queda en resultados/sensibilidad_gemelo/runs.csv.
"""
import argparse
import csv
import hashlib
import json
import os
import pickle
import sys
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "resultados" / "sensibilidad_gemelo"
RUNS = OUT / "runs.csv"
PERSONS_CACHE = ROOT / "datos_locales" / "sensibilidad_gemelo_personas.pkl"   # caché local (git la ignora)
DOC = ROOT / "resultados" / "sensibilidad_gemelo" / "resultados_sensibilidad_gemelo.md"

SA_INDEX = 5000          # índice base de las personas: semillas distintas de las de M27 (índices < 100)
PERSONS_PER_BASE = 2
HISTORY_DAYS = 28
TRAIN_DAYS = 21
HORIZONS = (30, 60, 120, 240)
METRICS = ("e_p3", "e_cf", "rmse_30", "rmse_60", "rmse_120", "rmse_240", "rmsd_fit", "bias_p3")

# Configuración actual (mpc.practice.fit_twin): RECOMMENDED_SETTINGS + ventana de 3 días + 3 arranques
BASELINE = {"window": 3, "sd_f": 0.3, "sd_tau": 0.4, "f_ref": 1.0, "tau_ref": 45.0, "p3_sd": None,
            "fit_p1": True, "sensor_delay": True, "n_starts": 3, "train_days": TRAIN_DAYS}

FACTOR_LABELS = {
    "window": "días por ventana",
    "sd_f": "resorte de comidas: σ_f",
    "sd_tau": "resorte de comidas: σ_ln τ",
    "f_ref": "f de referencia",
    "tau_ref": "τ_m de referencia [min]",
    "p3_sd": "resorte sobre p3: σ (ln)",
    "fit_p1": "ajustar p1",
    "sensor_delay": "retardo del sensor en el ajuste",
    "n_starts": "arranques del optimizador",
    "train_days": "días de historial (dato, no hiperparámetro)",
}

# (a) Un factor a la vez: niveles de cada factor (el resto en BASELINE)
OAT_LEVELS = {
    "window": [1, 2, 3, 5, 7],
    "sd_f": [0.1, 0.2, 0.3, 0.5, 1.0, "off"],          # "off": sin resorte sobre las comidas (σ_f y σ_τ)
    "sd_tau": [0.1, 0.2, 0.4, 0.7, 1.0],
    "f_ref": [0.7, 0.85, 1.0, 1.15, 1.3],
    "tau_ref": [25.0, 35.0, 45.0, 60.0, 75.0],
    "p3_sd": [None, 0.25, 0.5, 1.0, 2.0],
    "fit_p1": [True, False],
    "sensor_delay": [True, False],
    "n_starts": [1, 3, 5],
    "train_days": [6, 12, 21],
}

# (b) Morris: 4 niveles por factor (grilla u ∈ {0, 1/3, 2/3, 1}), salto Δ = 2/3
MORRIS_LEVELS = {
    "window": [1, 3, 5, 7],
    "sd_f": [0.1, 0.215, 0.464, 1.0],
    "sd_tau": [0.1, 0.215, 0.464, 1.0],
    "f_ref": [0.7, 0.9, 1.1, 1.3],
    "tau_ref": [25.0, 41.7, 58.3, 75.0],
    "p3_sd": [0.25, 0.63, 1.59, 4.0],
    "fit_p1": [False, False, True, True],
    "sensor_delay": [False, False, True, True],
    "n_starts": [1, 2, 3, 5],
}
MORRIS_SEED = 810_000


# ------------------------------------------------------------------ configuraciones
def config_key(cfg):
    return hashlib.sha1(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:12]


def fit_settings(cfg, seed):
    from t1dsim.fit import RECOMMENDED_SETTINGS
    meal_sd = None if cfg["sd_f"] == "off" else (float(cfg["sd_f"]), float(cfg["sd_tau"]))
    return replace(RECOMMENDED_SETTINGS, meal_prior_sd=meal_sd, meal_f_ref=float(cfg["f_ref"]),
                   meal_tau_ref=float(cfg["tau_ref"]), p3_prior_sd=cfg["p3_sd"], fit_p1=bool(cfg["fit_p1"]),
                   use_sensor_delay=bool(cfg["sensor_delay"]), n_starts=int(cfg["n_starts"]), seed=seed)


def oat_configs():
    out = [("base", "—", "actual", dict(BASELINE))]
    for factor, levels in OAT_LEVELS.items():
        for level in levels:
            cfg = dict(BASELINE, **{factor: level})
            if cfg != BASELINE:
                out.append(("oat", factor, level, cfg))
    return out


def morris_trajectories(r, seed=MORRIS_SEED):
    """r trayectorias de Morris: cada una cambia un factor a la vez, en orden aleatorio, en ±Δ."""
    import numpy as np
    rng = np.random.default_rng(seed)
    factors = list(MORRIS_LEVELS)
    trajectories = []
    for t in range(r):
        idx = rng.integers(0, 2, size=len(factors))          # posición inicial: nivel 0 o 1 (Δ = 2 niveles)
        steps = [("inicio", None, dict(idx=idx.copy()))]
        for j in rng.permutation(len(factors)):
            idx = idx.copy()
            idx[j] = idx[j] + 2 if idx[j] < 2 else idx[j] - 2
            steps.append(("paso", factors[j], dict(idx=idx.copy())))
        configs = []
        for kind, factor, s in steps:
            cfg = dict(BASELINE)
            for f, i in zip(factors, s["idx"]):
                cfg[f] = MORRIS_LEVELS[f][int(i)]
            configs.append((factor, [int(i) for i in s["idx"]], cfg))
        trajectories.append(configs)
    return trajectories


# ------------------------------------------------------------------ personas e historial
def _person_history(kj):
    import numpy as np
    from mpc.practice import PERSON_SEED, PracticeSettings, Person, history, titrate
    from mpc.virtual_patients import cohort, real_patient
    k, j = kj
    base = cohort()[k]
    settings = PracticeSettings(history_days=HISTORY_DAYS)
    rng = np.random.default_rng([PERSON_SEED, SA_INDEX, k, j])
    p = Person(name=f"{base.name} · {'ABCDEFGH'[j]}", base=base, params=real_patient(base, rng),
               index=SA_INDEX + 10 * k + j)
    calc, visits = titrate(p, settings)
    hist = history(p, calc, settings)
    return {"person": p, "days": hist.days, "calc": calc, "visits": len(visits), "metrics": hist.metrics}


def make_persons(processes):
    """Personas, terapia titulada e historial (en caché local: datos_locales/, que git ignora)."""
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    from mpc.virtual_patients import cohort
    if PERSONS_CACHE.exists():
        return pickle.loads(PERSONS_CACHE.read_bytes())
    t = time.time()
    jobs = [(k, j) for k in range(len(cohort())) for j in range(PERSONS_PER_BASE)]
    with ProcessPoolExecutor(max_workers=processes, mp_context=multiprocessing.get_context("spawn")) as pool:
        out = list(pool.map(_person_history, jobs))
    print(f"{len(out)} personas: titulación e historial listos ({time.time() - t:.0f} s)", flush=True)
    PERSONS_CACHE.parent.mkdir(exist_ok=True)
    PERSONS_CACHE.write_bytes(pickle.dumps(out))
    return out


# ------------------------------------------------------------------ evaluación de un gemelo
def insulin_drop(params, basal, weight):
    """Caída máxima de glucosa en 6 h tras 1 U desde el equilibrio (modelo sin módulos ocultos) [mg/dL]."""
    import numpy as np
    from t1dsim.inputs import Bolus, build_inputs, ub_from_daily_basal
    from t1dsim.integrate import simulate
    from t1dsim.params import update
    from t1dsim.steady_state import Ib_from_ub, initial_states
    ub = float(ub_from_daily_basal(basal))
    p = update(params, BW=weight)
    p = update(p, Ib=Ib_from_ub(ub, p))
    x0 = initial_states(p, n=1, ub=ub)
    res = simulate(np.atleast_2d(x0), p, build_inputs(360, boluses=[Bolus(0, 1.0)], ub=ub))
    return float(res.G[0, 0] - res.G[0].min())


def evaluate(job):
    import numpy as np
    from mpc.practice import FIT_START
    from t1dsim.fit import fit_days
    from t1dsim.params import update
    from t1dsim.validation import horizon_forecast

    cfg, rec = job
    person, days = rec["person"], rec["days"]
    base = update(person.base.params, **FIT_START)
    if not cfg["fit_p1"]:
        base = update(base, p1=FIT_START["p1"])
    fs = fit_settings(cfg, seed=person.index)
    train = days[TRAIN_DAYS - int(cfg["train_days"]):TRAIN_DAYS]
    w = int(cfg["window"])
    t0 = time.time()
    fits = [fit_days(train[i:i + w], base, fs) for i in range(0, len(train) - w + 1, w)]
    p1 = float(np.median([f.shared("p1", base["p1"]) for f in fits]))
    p3 = float(np.median([f.shared("p3") for f in fits]))
    Gb = float(np.median([r.params["Gb"] for f in fits for r in f.days]))
    mf = [v for f in fits for r in f.days for j, v in enumerate(r.meal_f) if j not in r.suspicious_meals]
    mt = [v for f in fits for r in f.days for j, v in enumerate(r.meal_tau) if j not in r.suspicious_meals]
    meal_f = float(np.median(mf)) if mf else 1.0
    meal_tau = float(np.median(mt)) if mt else 40.0
    twin = update(base, p1=p1, p3=p3, Gb=Gb)

    truth = person.truth
    basal, weight = person.base.basal_u_per_day, person.base.weight
    drop_twin = insulin_drop(twin, basal, weight)
    drop_true = insulin_drop(update(person.base.params, **truth), basal, weight)

    errs = {h: [] for h in HORIZONS}
    for day in days[TRAIN_DAYS:]:
        fc = horizon_forecast(day, twin, meal_f, meal_tau, horizons=HORIZONS, every=30,
                              use_sensor_delay=bool(cfg["sensor_delay"]))
        for h in HORIZONS:
            model, obs = fc.pairs[h]
            errs[h] += list(np.asarray(model) - np.asarray(obs))
    row = {"config": config_key(cfg), "persona": person.name, "indice": person.index,
           "p1": p1, "p3": p3, "Gb": Gb, "meal_f": meal_f, "meal_tau": meal_tau,
           "p3_true": truth["p3"], "Gb_true": truth["Gb"],
           "bias_p3": float(np.log(p3 / truth["p3"])), "e_p3": abs(float(np.log(p3 / truth["p3"]))),
           "e_cf": abs(float(np.log(max(drop_twin, 1e-3) / drop_true))),
           "rmsd_fit": float(np.median([f.rmsd for f in fits])), "ventanas": len(fits),
           "segundos": round(time.time() - t0, 1)}
    for h in HORIZONS:
        e = np.asarray(errs[h])
        row[f"rmse_{h}"] = float(np.sqrt(np.mean(e ** 2))) if len(e) else float("nan")
    return row


# ------------------------------------------------------------------ ejecución
def load_rows():
    if not RUNS.exists():
        return []
    with RUNS.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def run(configs, records, processes):
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor, as_completed
    done = {(r["config"], r["persona"]) for r in load_rows()}
    unique = {config_key(c): c for c in configs}
    jobs = [(c, rec) for k, c in unique.items() for rec in records if (k, rec["person"].name) not in done]
    print(f"{len(unique)} configuraciones × {len(records)} personas; faltan {len(jobs)} ajustes", flush=True)
    if not jobs:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "configs.json"
    known = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    path.write_text(json.dumps({**known, **unique}, indent=1, ensure_ascii=False), encoding="utf-8")
    new = not RUNS.exists()
    t_start = time.time()
    with RUNS.open("a", newline="", encoding="utf-8") as fh, \
            ProcessPoolExecutor(max_workers=processes, mp_context=multiprocessing.get_context("spawn")) as pool:
        writer = None
        futures = [pool.submit(evaluate, j) for j in jobs]
        for i, fut in enumerate(as_completed(futures)):
            row = fut.result()
            if writer is None:
                writer = csv.DictWriter(fh, fieldnames=list(row))
                if new:
                    writer.writeheader()
            writer.writerow(row)
            fh.flush()
            if (i + 1) % 20 == 0 or i + 1 == len(jobs):
                el = time.time() - t_start
                print(f"  {i + 1}/{len(jobs)} ({el / 60:.0f} min; faltan ~{el / (i + 1) * (len(jobs) - i - 1) / 60:.0f})",
                      flush=True)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--trayectorias", type=int, default=10)
    ap.add_argument("--solo", choices=["oat", "morris"], default=None)
    ap.add_argument("--reporte", action="store_true", help="no ajustar: solo escribir el resumen")
    args = ap.parse_args()
    # Un hilo por proceso: el paralelismo va por procesos
    os.environ.setdefault("NUMBA_NUM_THREADS", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    if not args.reporte:
        records = make_persons(args.procesos)
        if args.solo != "morris":
            run([c for *_, c in oat_configs()], records, args.procesos)
        if args.solo != "oat":
            run([c for t in morris_trajectories(args.trayectorias) for *_, c in t], records, args.procesos)
    from sensibilidad_gemelo_reporte import report
    report(args.trayectorias)


if __name__ == "__main__":
    main()
