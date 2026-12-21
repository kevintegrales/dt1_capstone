"""Pronóstico del gemelo en varias personas reales del conjunto público HUPA-UCM (plan final, secc. 10.2).

Para cada persona con días suficientes repite el protocolo de pronóstico de HUPA-0027 (decisión D11):

1. para cada día de prueba, ajusta el gemelo con los días válidos de los 14 días anteriores (al menos
   ``--min-dias``), con una absorción común para todas las comidas y una sola glucosa de reposo;
2. pronostica ese día desde cada lectura, a 30 min, 1 h, 2 h y 4 h, con el filtro de Kalman del MPC
   (``PLATFORM_15MIN``, elegido con HUPA-0027: aquí no se reajusta);
3. compara con la persistencia («la glucosa seguirá igual») en los mismos puntos.

El día de prueba nunca entra en su propio ajuste. Como la mayoría de las personas tiene unas dos semanas de datos,
cada una aporta pocos días de prueba; a las que tienen más se les toman hasta ``--max-dias`` repartidos.

Uso (desde la carpeta del repositorio; lee ``datos_locales/``):

    python scripts/gemelo/hupa_pronostico.py --procesos 6

Es reanudable: cada persona terminada queda en ``resultados/gemelo_datos_reales/hupa_ucm/pronostico/<código>.json`` (solo
resultados agregados, sin datos por lectura) y no se repite. Al final escribe ``pronostico.md``.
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
sys.path.insert(0, str(ROOT))

from mpc.config import PLATFORM_15MIN, PLATFORM_15MIN_TAU_D  # noqa: E402
from mpc.forecast import ukf_forecast  # noqa: E402
from t1dsim.baselines import persistence  # noqa: E402
from t1dsim.data import hupa  # noqa: E402
from t1dsim.fit import PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS, FitSettings, fit_days  # noqa: E402
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, load_original  # noqa: E402

HORIZONS = (30, 60, 120, 240)
OUT = ROOT / "resultados" / "gemelo_datos_reales" / "hupa_ucm" / "pronostico"
DOC = ROOT / "resultados" / "gemelo_datos_reales" / "hupa_ucm" / "pronostico.md"


def test_days(days, min_days, max_days):
    """Índices de los días de prueba: válidos y con al menos ``min_days`` válidos en los 14 días previos."""
    idx = [d for d in range(1, len(days)) if days[d].valid
           and sum(x.valid for x in days[max(0, d - PREDICTION_WINDOW_DAYS):d]) >= min_days]
    if len(idx) > max_days:
        idx = [idx[int(round(i))] for i in np.linspace(0, len(idx) - 1, max_days)]
    return idx


def _job(job):
    days, d, n_starts = job
    window = [x for x in days[max(0, d - PREDICTION_WINDOW_DAYS):d] if x.valid]
    settings = FitSettings(**{**PREDICTION_SETTINGS.__dict__, "n_starts": n_starts})
    multi = fit_days(window, load_original("T1D-V1"), settings, share_meals=True, share_Gb=True)
    fit = multi.days[-1]
    f, tau = multi.shared("f", DEFAULT_MEAL_F), multi.shared("tau", DEFAULT_MEAL_TAU)
    target = days[d]
    x0 = fit.x_end if days[d - 1] is window[-1] else None       # solo si el día anterior es el último ajustado
    fc = ukf_forecast(target, fit.params, f, tau, settings=PLATFORM_15MIN, horizons=HORIZONS, x0=x0,
                      tau_d=PLATFORM_15MIN_TAU_D)
    pers = persistence(target, HORIZONS)

    def sq(pairs):
        return {h: [float(np.sum((np.array(pairs[h][0]) - np.array(pairs[h][1])) ** 2)), len(pairs[h][0])]
                for h in HORIZONS}

    return {"dias_ajuste": len(window), "rmsd_ajuste": float(multi.rmsd), "p1": float(fit.params["p1"]),
            "p3": float(fit.params["p3"]), "Gb": float(fit.params["Gb"]), "f": float(f), "tau": float(tau),
            "modelo": sq(fc.pairs), "persistencia": sq(pers)}


def pooled(results, key):
    out = {}
    for h in HORIZONS:
        se = sum(r[key][h][0] for r in results)
        n = sum(r[key][h][1] for r in results)
        out[str(h)] = [float(np.sqrt(se / n)) if n else None, n]
    return out


def run_person(pool, code, folder, args):
    days = hupa.build_days(code, folder)
    info = {"codigo": code, "dias": len(days), "validos": sum(d.valid for d in days),
            "bomba": bool(np.mean([d.info["bomba"] for d in days]) > 0.5),
            "unidad_carbohidratos": days[0].info["unidad_carbohidratos"],
            "basal_u_dia": float(np.median([d.info["basal_u_dia"] for d in days]))}
    idx = test_days(days, args.min_dias, args.max_dias)
    if len(idx) < args.min_prueba:
        return {**info, "omitida": f"{len(idx)} días de prueba (se piden {args.min_prueba})"}
    results = list(pool.map(_job, [(days, d, args.n_starts) for d in idx]))
    med = lambda k: float(np.median([r[k] for r in results]))   # noqa: E731
    return {**info, "dias_prueba": len(results), "dias_ajuste": med("dias_ajuste"), "rmsd_ajuste": med("rmsd_ajuste"),
            "p1": med("p1"), "p3": med("p3"), "Gb": med("Gb"), "f": med("f"), "tau": med("tau"),
            "modelo": pooled(results, "modelo"), "persistencia": pooled(results, "persistencia"),
            "atribucion": hupa.ATTRIBUTION}


def report():
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(OUT.glob("HUPA-*.json"))]
    done = [r for r in rows if "modelo" in r]
    lines = ["# Pronóstico del gemelo en varias personas de HUPA-UCM", "",
             "Generado por `scripts/gemelo/hupa_pronostico.py` con el conjunto público HUPA-UCM (Hidalgo et al., 2024; "
             "CC BY 4.0). Error típico (RMSD, mg/dL) del pronóstico desde la lectura actual: gemelo ajustado con hasta "
             "14 días previos + filtro de Kalman del MPC, contra la persistencia en los mismos puntos. El día de prueba "
             "no entra en su ajuste. El filtro se eligió con HUPA-0027 y no se reajustó.", "",
             "| Persona | Insulina | Días de prueba | " + " | ".join(f"{h} min: gemelo / persist." for h in HORIZONS)
             + " | Gana a 4 h | p3 (×10⁻⁶) | Gb | f |", "|---|---|---|" + "---|" * (len(HORIZONS) + 4)]
    wins = {h: 0 for h in HORIZONS}
    for r in done:
        cells = []
        for h in HORIZONS:
            m, p = r["modelo"][str(h)][0], r["persistencia"][str(h)][0]
            cells.append(f"{m:.1f} / {p:.1f}")
            wins[h] += m < p
        m4, p4 = r["modelo"]["240"][0], r["persistencia"]["240"][0]
        lines.append(f"| {r['codigo']} | {'bomba' if r['bomba'] else 'lápiz'} | {r['dias_prueba']} | "
                     + " | ".join(cells) + f" | {'sí' if m4 < p4 else 'no'} | {r['p3'] * 1e6:.2f} | {r['Gb']:.0f} | "
                     f"{r['f']:.2f} |")
    if done:
        lines += ["", "Personas en que el gemelo le gana a la persistencia: "
                  + ", ".join(f"{wins[h]} de {len(done)} a {h} min" for h in HORIZONS) + "."]
    skipped = [r for r in rows if "omitida" in r]
    if skipped:
        lines += ["", "Sin días suficientes: " + "; ".join(f"{r['codigo']} ({r['validos']} válidos de {r['dias']}, "
                                                           f"{r['unidad_carbohidratos']})" for r in skipped) + "."]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\n→ {DOC.relative_to(ROOT)}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--carpeta", default=str(ROOT / hupa.DEFAULT_DIR))
    ap.add_argument("--codigos", default="", help="separados por coma; por defecto, todas las personas")
    ap.add_argument("--min-dias", type=int, default=7, help="días válidos mínimos en la ventana de ajuste")
    ap.add_argument("--min-prueba", type=int, default=2, help="días de prueba mínimos para incluir a la persona")
    ap.add_argument("--max-dias", type=int, default=20, help="días de prueba máximos por persona")
    ap.add_argument("--n-starts", type=int, default=3)
    ap.add_argument("--procesos", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--solo-reporte", action="store_true")
    args = ap.parse_args()
    if not args.solo_reporte:
        codes = args.codigos.split(",") if args.codigos else hupa.list_codes(args.carpeta)
        if not codes:
            sys.exit(f"No hay archivos HUPA*P.csv en {args.carpeta}")
        OUT.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        with ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn")) as pool:
            for code in codes:
                path = OUT / f"{code}.json"
                if path.exists():
                    continue
                try:
                    res = run_person(pool, code, args.carpeta, args)
                except Exception as exc:
                    print(f"[{(time.time() - t0) / 60:5.1f} min] {code}: ERROR {exc!r}", flush=True)
                    continue
                path.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
                note = res.get("omitida") or (f"{res['dias_prueba']} días de prueba · 4 h: "
                                              f"{res['modelo']['240'][0]:.1f} contra {res['persistencia']['240'][0]:.1f}")
                print(f"[{(time.time() - t0) / 60:5.1f} min] {code}: {note}", flush=True)
    report()


if __name__ == "__main__":
    main()
