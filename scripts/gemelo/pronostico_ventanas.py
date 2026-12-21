"""¿Hasta qué ventana de futuro sirve el pronóstico del gemelo, y cuánto depende de saber las comidas que vienen?

Con los datos de la plataforma, para cada día de prueba se ajusta el gemelo de pronóstico (D11: 14 días previos,
absorción común) y se pronostica desde cada origen (cada 30 min) a 30 min … 6 h, con tres supuestos sobre el futuro:

* **oraculo**: conoce las comidas y los bolos que se registraron después del origen (no realizable; es lo que
  miden las tablas de pronóstico anteriores);
* **sin_futuro**: solo lo registrado hasta el origen; después no hay comidas ni bolos (lo que ve el MPC hoy);
* **habitual**: como ``sin_futuro``, más las comidas habituales de la persona (``mpc/meal_pattern.py``, aprendidas
  de los mismos 14 días) que aún no ocurren, con su bolo según los gramos por unidad de la persona.

Cada par origen–horizonte se clasifica según si entre medio hubo una comida registrada (≥ 10 g) o no.

Uso:  DM1LAB_MCP_CONFIG=secrets/archivo.txt python scripts/gemelo/pronostico_ventanas.py [--codigos HUPA-0027,P001]
Al repositorio llegan solo agregados: resultados/gemelo_datos_reales/pronostico_ventanas/ y resultados/gemelo_datos_reales/resultados_ventanas.md.
"""

import argparse
import json
import multiprocessing
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT))

from imputacion_comidas import load_days  # noqa: E402
from mpc.config import PLATFORM_15MIN, PLATFORM_15MIN_TAU_D  # noqa: E402
from mpc.forecast import ukf_forecast_modes  # noqa: E402
from mpc.meal_pattern import learn_meal_pattern  # noqa: E402
from platform_validation import best_windows  # noqa: E402
from t1dsim.fit import PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS, FitSettings, fit_days  # noqa: E402
from t1dsim.imputation import learn_profile  # noqa: E402
from t1dsim.inputs import MICRO, meal_ra  # noqa: E402
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, load_original  # noqa: E402

HORIZONS = (30, 60, 90, 120, 180, 240, 360)
MODES = ("oraculo", "sin_futuro", "habitual")
MIN_GRAMS = 10.0
OUT = ROOT / "resultados" / "gemelo_datos_reales" / "pronostico_ventanas"
DOC = ROOT / "resultados" / "gemelo_datos_reales" / "resultados_ventanas.md"


def tod_meals(day):
    return [((day.tod0 + t) % 1440, g) for t, g in day.meals]


def make_futures(day, f, tau, slots, grams_per_unit, h_max):
    """Las funciones ``t -> (ra, u)`` de ``sin_futuro`` y ``habitual`` para un día."""
    n = day.n_minutes + h_max
    meal_curves = [(t, g, meal_ra(n, [t], [g * 1e3], f, tau)) for t, g in day.meals]

    def known(t):
        ra, u = np.zeros(h_max), np.zeros(h_max)
        for tm, _, curve in meal_curves:
            if tm <= t:
                ra += curve[t:t + h_max]
        for tb, units in day.boluses:                # un bolo en el mismo minuto del origen ya se conoce
            if int(tb) == t:
                u[0] += units * MICRO
        return ra, u

    def usual(t):
        ra, u = known(t)
        now = (day.tod0 + t) % 1440
        for s in slots:
            if any(tm <= t and t - tm <= 360 and g >= MIN_GRAMS and s.contains((day.tod0 + tm) % 1440)
                   for tm, g, _ in meal_curves):
                continue                              # la comida de esta ventana ya se registró
            delta = (s.tod_median - now) % 1440
            if delta > 720 and s.contains(now):
                delta = 15.0                          # dentro de la ventana, pasada la hora típica: se espera pronto
            if delta >= h_max:
                continue
            k, grams = int(delta), s.grams * s.prob   # gramos esperados
            ra[k:] += meal_ra(h_max - k, [0], [grams * 1e3], f, tau)
            if grams_per_unit and np.isfinite(grams_per_unit):
                u[k] += grams / grams_per_unit * MICRO
        return ra, u

    return {"oraculo": None, "sin_futuro": known, "habitual": usual}


def _job(job):
    days, base, settings, d = job
    window = [day for day in days[max(0, d - PREDICTION_WINDOW_DAYS + 1):d + 1] if day.valid]
    target = days[d + 1]
    multi = fit_days(window, base, settings, share_meals=True, share_Gb=True)
    fit = multi.days[-1]
    f, tau = multi.shared("f", DEFAULT_MEAL_F), multi.shared("tau", DEFAULT_MEAL_TAU)
    slots = learn_meal_pattern([tod_meals(day) for day in window], min_grams=MIN_GRAMS)
    gpu = learn_profile(window).grams_per_unit
    rows = ukf_forecast_modes(target, fit.params, f, tau, make_futures(target, f, tau, slots, gpu, max(HORIZONS)),
                              settings=PLATFORM_15MIN, horizons=HORIZONS, x0=fit.x_end, tau_d=PLATFORM_15MIN_TAU_D)
    out = []
    for h, rs in rows.items():
        for r in rs:
            between = any(r["t"] < tm <= r["t"] + h and g >= MIN_GRAMS for tm, g in target.meals)
            out.append((h, int(between), r["obs"], r["pers"], *(r[m] for m in MODES)))
    return {"d": d, "rows": out, "slots": len(slots)}


def summarize(results):
    rows = np.array([r for res in results for r in res["rows"]], dtype=float)
    out = {}
    for h in HORIZONS:
        out[str(h)] = {}
        for key, mask in (("todos", rows[:, 0] == h), ("con_comida", (rows[:, 0] == h) & (rows[:, 1] == 1)),
                          ("sin_comida", (rows[:, 0] == h) & (rows[:, 1] == 0))):
            sub = rows[mask]
            entry = {"n": int(len(sub))}
            for j, name in enumerate(("pers",) + MODES):
                entry[name] = float(np.sqrt(np.mean((sub[:, 3 + j] - sub[:, 2]) ** 2))) if len(sub) else None
            out[str(h)][key] = entry
    return out


def fmt(x):
    return "—" if x is None else f"{x:.1f}".replace(".", ",")


def report():
    lines = ["# Ventanas de futuro del pronóstico", "",
             "Generado por `scripts/gemelo/pronostico_ventanas.py`. RMSD en mg/dL; orígenes cada 30 min; gemelo D11 (14 días).",
             "", "- **Oráculo**: conoce las comidas y bolos registrados después del origen (no realizable).",
             "- **Sin futuro**: después del origen no hay comidas ni bolos (lo que supone el MPC hoy).",
             "- **Habitual**: sin futuro + comidas habituales de la persona aún no registradas, con su bolo.",
             "- «Con comida» = hubo una comida registrada (≥ 10 g) entre el origen y el horizonte.", ""]
    for path in sorted(OUT.glob("*.json")):
        res = json.loads(path.read_text(encoding="utf-8"))
        for k, w in res["ventanas"].items():
            lines += [f"## {res['codigo']} · ventana {k} ({w['desde']} a {w['hasta']}, {w['dias_prueba']} días de prueba)", ""]
            for key, title in (("todos", "Todos los pares"), ("sin_comida", "Sin comida intermedia"),
                               ("con_comida", "Con comida intermedia")):
                lines += [f"**{title}**", "", "| Horizonte | Pares | Persistencia | Oráculo | Sin futuro | Habitual |",
                          "|---|---:|---:|---:|---:|---:|"]
                for h in HORIZONS:
                    e = w["resumen"][str(h)][key]
                    label = f"{h} min" if h < 120 else f"{h // 60} h" if h % 60 == 0 else f"{h / 60:.1f} h"
                    lines.append(f"| {label} | {e['n']} | {fmt(e['pers'])} | {fmt(e['oraculo'])} | "
                                 f"{fmt(e['sin_futuro'])} | {fmt(e['habitual'])} |")
                lines.append("")
    DOC.write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigos", default="HUPA-0027,P001")
    ap.add_argument("--dias", type=int, default=90)
    ap.add_argument("--ventanas", default="1")
    ap.add_argument("--max-prueba", type=int, default=0, help="tope de días de prueba por ventana (0 = todos)")
    ap.add_argument("--cache", default=str(ROOT / "datos_locales"))
    ap.add_argument("--n-starts", type=int, default=3)
    ap.add_argument("--procesos", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--solo-reporte", action="store_true")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    if not args.solo_reporte:
        t0 = time.time()
        base = load_original("T1D-V1")
        settings = FitSettings(**{**PREDICTION_SETTINGS.__dict__, "n_starts": args.n_starts})
        with ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn")) as pool:
            for code in args.codigos.split(","):
                all_days = load_days(code, args.cache)
                path = OUT / f"{code}.json"
                res = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"codigo": code, "ventanas": {}}
                for k in args.ventanas.split(","):
                    if k in res["ventanas"]:
                        continue
                    a, b = best_windows(all_days, args.dias, int(k))
                    days = all_days[a:b]
                    idx = [d for d in range(len(days) - 1) if days[d].valid and days[d + 1].valid]
                    if args.max_prueba:
                        idx = idx[-args.max_prueba:]
                    results = list(pool.map(_job, [(days, base, settings, d) for d in idx]))
                    res["ventanas"][k] = {"desde": days[0].info["dia"], "hasta": days[-1].info["dia"],
                                          "dias_prueba": len(results),
                                          "con_patron": sum(r["slots"] > 0 for r in results),
                                          "resumen": summarize(results)}
                    path.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
                    print(f"[{(time.time() - t0) / 60:5.1f} min] {code} ventana {k}: {len(results)} días", flush=True)
    report()
    print(f"reporte: {DOC.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
