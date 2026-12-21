"""¿Sirve imputar las comidas que no se anotaron? (plan para la presentación final, secc. 10.3)

Con los datos de la plataforma (HUPA-0027 y P001) compara el gemelo de pronóstico (D11: 14 días, absorción común)
ajustado con el historial tal cual y con las comidas obvias imputadas (``t1dsim/imputation.py``):

* **sin imputar**: como hasta ahora;
* **imputadas**: las comidas imputadas entran al ajuste como una comida más;
* **imputadas, absorción fija**: entran con f y tau_m de referencia y no se usan para aprender la absorción;
* **imputadas también en el día pronosticado** (no realizable en tiempo real: para saber que faltó una comida hacen
  falta las lecturas de las 2 h siguientes). Es una cota de cuánto se podría ganar.

En las tres primeras el día pronosticado se usa **como está registrado**: así solo cambia el historial del ajuste.
Se mide el error del día siguiente a ciegas y el del pronóstico desde la lectura actual con el filtro de Kalman
del MPC. La regla se fijó antes de mirar estos resultados; la ventana 1 decide y la ventana 2 comprueba.

Uso:  DM1LAB_MCP_CONFIG=secrets/archivo.txt python scripts/gemelo/imputacion_comidas.py [--codigos HUPA-0027,P001]
Al repositorio llegan solo resultados agregados: resultados/gemelo_datos_reales/resultados_imputacion.md.
"""

import argparse
import json
import multiprocessing
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT))

from mpc.config import PLATFORM_15MIN, PLATFORM_15MIN_TAU_D  # noqa: E402
from mpc.forecast import ukf_forecast  # noqa: E402
from platform_validation import best_windows  # noqa: E402
from t1dsim.baselines import persistence  # noqa: E402
from t1dsim.fit import PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS, FitSettings, fit_days  # noqa: E402
from t1dsim.imputation import ImputationRules, impute_days, learn_profile  # noqa: E402
from t1dsim.metrics import rmsd  # noqa: E402
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, load_original  # noqa: E402
from t1dsim.validation import predict_day  # noqa: E402

HORIZONS = (30, 60, 120, 240)
DOC = ROOT / "resultados" / "gemelo_datos_reales" / "resultados_imputacion.md"
OUT = ROOT / "resultados" / "gemelo_datos_reales" / "imputacion"
VARIANTS = (("sin", "Sin imputar"), ("imp", "Imputadas"), ("fija", "Imputadas, absorción fija"),
            ("todo", "Imputadas también en el día pronosticado (cota)"))


def load_days(code, cache):
    from t1dsim.data.mcp_client import MCPClient
    from t1dsim.data.platform import PlatformSource, build_days
    client = MCPClient()
    client.initialize()
    source = PlatformSource(client, cache_dir=cache)
    p = source.patient(code)
    return build_days(source, code, date.fromisoformat(p["primer_dia"]), date.fromisoformat(p["ultimo_dia"]))


def _job(job):
    """Ajusta la ventana que termina en el día d (con ``fit_days_``) y pronostica d+1 (``target``)."""
    fit_days_, target, base, settings, d = job
    window = [day for day in fit_days_[max(0, d - PREDICTION_WINDOW_DAYS + 1):d + 1] if day.valid]
    multi = fit_days(window, base, settings, share_meals=True, share_Gb=True)
    fit = multi.days[-1]
    f, tau = multi.shared("f", DEFAULT_MEAL_F), multi.shared("tau", DEFAULT_MEAL_TAU)
    pred = predict_day(target, fit.params, f, tau, x0=fit.x_end)
    fc = ukf_forecast(target, fit.params, f, tau, settings=PLATFORM_15MIN, horizons=HORIZONS, x0=fit.x_end,
                      tau_d=PLATFORM_15MIN_TAU_D)
    pers = persistence(target, HORIZONS)
    return {"d": d, "rmsd": pred.rmsd, "p3": float(fit.params["p3"]), "p1": float(fit.params["p1"]),
            "Gb": float(fit.params["Gb"]), "f": float(f), "tau": float(tau),
            "pairs": {h: (list(map(float, fc.pairs[h][0])), list(map(float, fc.pairs[h][1]))) for h in HORIZONS},
            "pers": {h: (list(map(float, pers[h][0])), list(map(float, pers[h][1]))) for h in HORIZONS},
            "imputadas_ventana": sum(len(day.info.get("comidas_imputadas", ())) for day in window),
            "imputadas_dia": len(target.info.get("comidas_imputadas", ()))}


def pooled(results, key):
    out = {}
    for h in HORIZONS:
        pred = [x for r in results for x in r[key][h][0]]
        obs = [x for r in results for x in r[key][h][1]]
        out[h] = rmsd(pred, obs) if obs else float("nan")
    return out


def run_window(pool, days, imputed, n_starts):
    base = load_original("T1D-V1")
    free = FitSettings(**{**PREDICTION_SETTINGS.__dict__, "n_starts": n_starts})
    fixed = FitSettings(**{**free.__dict__, "fit_imputed_meals": False})
    idx = [d for d in range(len(days) - 1) if days[d].valid and days[d + 1].valid]
    plans = {"sin": (days, days, free), "imp": (imputed, days, free), "fija": (imputed, days, fixed),
             "todo": (imputed, imputed, free)}
    out = {}
    for key, (fit_src, target_src, settings) in plans.items():
        jobs = [(fit_src, target_src[d + 1], base, settings, d) for d in idx]
        out[key] = list(pool.map(_job, jobs))
    return out


def summarize(results):
    s = {}
    for key, rs in results.items():
        s[key] = {"n": len(rs), "rmsd_dia": float(np.median([r["rmsd"] for r in rs])),
                  "p3": float(np.median([r["p3"] for r in rs])), "f": float(np.median([r["f"] for r in rs])),
                  "tau": float(np.median([r["tau"] for r in rs])), "Gb": float(np.median([r["Gb"] for r in rs])),
                  "h": pooled(rs, "pairs"), "pers": pooled(rs, "pers"),
                  "dias_afectados": sum(1 for r in rs if r["imputadas_ventana"] > 0)}
        # solo los días cuyo ajuste cambió (hay alguna comida imputada en su ventana de 14 días)
        sub = [r for r in results[key] if r["imputadas_ventana"] > 0]
        s[key]["h_afectados"] = pooled(sub, "pairs") if sub else None
        s[key]["rmsd_dia_afectados"] = float(np.median([r["rmsd"] for r in sub])) if sub else None
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigos", default="HUPA-0027,P001")
    ap.add_argument("--dias", type=int, default=90)
    ap.add_argument("--ventanas", default="1,2")
    ap.add_argument("--cache", default=str(ROOT / "datos_locales"))
    ap.add_argument("--n-starts", type=int, default=3)
    ap.add_argument("--procesos", type=int, default=os.cpu_count() or 1)
    args = ap.parse_args()
    rules = ImputationRules()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn")) as pool:
        for code in args.codigos.split(","):
            all_days = load_days(code, args.cache)
            profile = learn_profile(all_days, rules)
            imputed_all, found, counts = impute_days(all_days, profile, rules)
            res = {"codigo": code, "perfil": profile.__dict__, "conteo": counts, "dias": len(all_days),
                   "gramos_mediana": float(np.median([m["gramos"] for m in found])) if found else None,
                   "glucosa_candidatos": None, "ventanas": {}}
            for k in map(int, args.ventanas.split(",")):
                a, b = best_windows(all_days, args.dias, k)
                days, imputed = all_days[a:b], imputed_all[a:b]
                n_imp = sum(len(d.info.get("comidas_imputadas", ())) for d in imputed)
                print(f"[{(time.time() - t0) / 60:5.1f} min] {code} ventana {k}: {days[0].info['dia']} a "
                      f"{days[-1].info['dia']}, {sum(d.valid for d in days)} válidos, {n_imp} comidas imputadas", flush=True)
                s = summarize(run_window(pool, days, imputed, args.n_starts))
                res["ventanas"][str(k)] = {"desde": days[0].info["dia"], "hasta": days[-1].info["dia"],
                                           "validos": sum(d.valid for d in days), "imputadas": n_imp,
                                           "comidas": sum(len(d.meals) for d in days), "resumen": s}
                (OUT / f"{code}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"listo en {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
