"""Fase 4: alarma de registro faltante («¿comiste algo que no registraste?»).

El filtro de Kalman del MPC estima una perturbación d: lo que la glucosa sube o baja sin que el registro lo explique.
Si d se mantiene alta sin una comida registrada cerca, lo más probable es que falte un registro. Aquí se mide, en
el mundo de Deichmann con el «MPC mejor»:

1. ``trazas``: días normales y días con **una comida sin registrar** (sin bolo, o con el bolo que la persona se pone
   por su cuenta y tampoco registra), con la alarma apagada. Se guarda d en cada lectura.
2. ``detector``: con esas trazas, para cada umbral y número de lecturas: tasa de detección (aviso dentro de las 3 h
   siguientes), retardo y falsas alarmas al día. Se elige en los días de ajuste.
3. ``lazo``: el detector elegido en lazo cerrado en los días de evaluación. Al avisar, la persona confirma y registra
   la comida (y su bolo); el MPC decide con eso. Se compara con los mismos días sin alarma.

Uso:  python archivo/scripts/fase4_alarma.py trazas|detector|lazo|reporte [--dias 6] [--procesos 4]
"""

import argparse
import json
import multiprocessing
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mpc.bench import EVAL, TUNE, get_world, variant  # noqa: E402
from mpc.closed_loop import MISSING_RECALL, SESSION_TYPES, make_day_plan, run_day  # noqa: E402
from mpc.virtual_patients import real_patient  # noqa: E402

OUT = ROOT / "archivo" / "experimentos_intermedios" / "fase4"
LOCAL = ROOT / "datos_locales" / "fase4"
DOC = ROOT / "archivo" / "experimentos_intermedios" / "resultados_fase4.md"
CASES = ("normal", "sin_bolo", "con_bolo")
CASE_LABEL = {"normal": "día normal", "sin_bolo": "comida sin registrar y sin bolo",
              "con_bolo": "comida y su bolo sin registrar"}
THRESHOLDS = (0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0)
CONFIRMS = (2, 3, 4, 6)
AFTER_MEAL = (60, 90, 120)
CGM_MIN = (0.0, 140.0, 180.0)
MAX_FALSE = 0.3          # falsas alarmas al día que se aceptan al elegir el detector


def day_plan(world, k, session, seed, case):
    p = world.patients[k]
    plan = make_day_plan(np.random.default_rng([seed, 2]), p, session, seed=seed)
    if case != "normal":
        i = int(np.random.default_rng([seed, 4]).integers(len(plan.meals)))
        meal = plan.meals[i]
        if case == "con_bolo":      # la persona se pone el bolo de su calculadora habitual (reglas 500/1800)
            meal = replace(meal, own_bolus=float(round(meal.grams_announced / (500.0 / (2.0 * p.basal_u_per_day)))))
        plan.meals = [m for j, m in enumerate(plan.meals) if j != i]
        plan.unlogged = [meal]
    return plan


def _job(job):
    k, session, seed, case, cfg = job
    world = get_world("deichmann")
    v = variant("MPC mejor", cfg=cfg)
    p, strat = world.strategy(k, v)
    real = real_patient(p, np.random.default_rng([seed, 1]))
    plan = day_plan(world, k, session, seed, case)
    out = run_day(p, real, strat, plan)
    m = out.metrics
    return {"k": k, "sesion": session, "seed": seed, "caso": case,
            "d": np.array(strat.estimator.d_hist, dtype=float), "cgm": out.cgm,
            "comidas": [mm.t for mm in plan.meals], "sin_registrar": [(mm.t, mm.grams_true) for mm in plan.unlogged],
            "carbs_registrados": [(t, kind) for t, _, kind in strat.record.carbs],
            "tir": m["tir_pct"], "tbr70": m["tbr70_pct"], "tbr54": m["tbr54_pct"], "tar180": m["tar180_pct"],
            "tar250": m["tar250_pct"], "insulina": out.insulin_bolus, "inyecciones": out.injections,
            "rescates": sum(1 for d in out.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0),
            "avisos": out.missing_alarms}


def jobs(world, n_days, seeds, cases, cfg=None):
    out = []
    for k in world.subjects():
        for session, day, seed in world.days(k, n_days, seeds):
            for case in cases:
                out.append((k, session, seed, case, cfg or {}))
    return out


def run(all_jobs, processes, label):
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=processes, mp_context=multiprocessing.get_context("spawn")) as pool:
        res = list(pool.map(_job, all_jobs, chunksize=4))
    print(f"[{(time.time() - t0) / 60:5.1f} min] {label}: {len(res)} días", flush=True)
    return res


# ---------------------------------------------------------------------------- detector fuera de línea
def alarms(trace, thr, confirm, after_meal, cgm_min, refractory=120):
    """Minutos en que avisaría el detector en un día simulado sin alarma (misma lógica que MPCStrategy)."""
    out, streak, last = [], 0, -np.inf
    meals = [t for t, kind in trace["carbs_registrados"] if kind == "meal"]
    cgm = trace["cgm"]
    for i, (t, d) in enumerate(trace["d"]):
        streak = streak + 1 if d >= thr else 0
        if streak < confirm or t - last < refractory:
            continue
        if any(abs(t - tm) < after_meal for tm in meals) or cgm[min(i, len(cgm) - 1)] < cgm_min:
            continue
        out.append(int(t))
        last, streak = t, 0
    return out


def evaluate(traces, thr, confirm, after_meal, cgm_min):
    false = {c: 0 for c in CASES}
    days = {c: 0 for c in CASES}
    hit = {c: [] for c in CASES}
    for tr in traces:
        a = alarms(tr, thr, confirm, after_meal, cgm_min)
        c = tr["caso"]
        days[c] += 1
        if tr["sin_registrar"]:
            t_m = tr["sin_registrar"][0][0]
            good = [t for t in a if 0 <= t - t_m <= MISSING_RECALL]
            hit[c].append(good[0] - t_m if good else np.nan)
            false[c] += len(a) - len(good[:1]) - max(len(good) - 1, 0)
        else:
            false[c] += len(a)
    out = {"umbral": thr, "lecturas": confirm, "tras_comida": after_meal, "cgm_min": cgm_min,
           "falsas_dia": false["normal"] / max(days["normal"], 1)}
    for c in CASES[1:]:
        h = np.array(hit[c], dtype=float)
        out[f"deteccion_{c}"] = float(np.mean(np.isfinite(h))) if len(h) else float("nan")
        out[f"retardo_{c}"] = float(np.nanmedian(h)) if np.isfinite(h).any() else float("nan")
        out[f"falsas_dia_{c}"] = false[c] / max(days[c], 1)
    return out


def choose(table):
    ok = [r for r in table if r["falsas_dia"] <= MAX_FALSE]
    pool = ok or [min(table, key=lambda r: r["falsas_dia"])]
    return max(pool, key=lambda r: (r["deteccion_sin_bolo"] + r["deteccion_con_bolo"], -r["retardo_sin_bolo"]))


def detector_cfg(r):
    return {"missing_d_min": r["umbral"], "missing_confirm": r["lecturas"], "missing_after_meal": r["tras_comida"],
            "missing_cgm_min": r["cgm_min"]}


def grid(traces):
    return [evaluate(traces, thr, c, a, g) for thr in THRESHOLDS for c in CONFIRMS for a in AFTER_MEAL for g in CGM_MIN]


# ---------------------------------------------------------------------------- resumen
def mean(rows, key):
    return float(np.mean([r[key] for r in rows])) if rows else float("nan")


def summarize_loop(res):
    out = {}
    for case in CASES:
        for label in ("sin_alarma", "con_alarma"):
            rows = [r for r in res[label] if r["caso"] == case]
            if not rows:
                continue
            s = {k: mean(rows, k) for k in ("tir", "tbr70", "tbr54", "tar180", "tar250", "insulina", "rescates")}
            s["n"] = len(rows)
            s["avisos_dia"] = float(np.mean([len(r["avisos"]) for r in rows]))
            s["avisos_confirmados"] = float(np.mean([any(ok for _, ok in r["avisos"]) for r in rows]))
            s["falsos_dia"] = float(np.mean([sum(1 for _, ok in r["avisos"] if not ok) for r in rows]))
            delays = [next(t for t, ok in r["avisos"] if ok) - r["sin_registrar"][0][0] for r in rows
                      if r["sin_registrar"] and any(ok for _, ok in r["avisos"])]
            s["retardo"] = float(np.median(delays)) if delays else float("nan")
            out.setdefault(case, {})[label] = s
        if case in out and len(out[case]) == 2:   # diferencia pareada por paciente
            a = {(r["k"], r["seed"]): r for r in res["con_alarma"] if r["caso"] == case}
            b = {(r["k"], r["seed"]): r for r in res["sin_alarma"] if r["caso"] == case}
            rng = np.random.default_rng(0)
            for key in ("tir", "tbr70", "tar180"):
                groups = {}
                for kk in a:
                    groups.setdefault(kk[0], []).append(a[kk][key] - b[kk][key])
                G = [np.array(v) for v in groups.values()]
                boot = [np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(4000)]
                out[case][f"dif_{key}"] = [float(np.concatenate(G).mean()), *map(float, np.percentile(boot, [2.5, 97.5]))]
    return out


def f(x, nd=1):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{nd}f}".replace(".", ",")


def report():
    lines = ["# Fase 4: alarma de registro faltante", "",
             "Generado por `archivo/scripts/fase4_alarma.py`. Resultados **simulados** (mundo de Deichmann, 6 pacientes, «MPC "
             "mejor»). El aviso se dispara cuando la perturbación d del filtro de Kalman se mantiene alta sin una comida "
             "registrada cerca; la persona confirma (y registra la comida y su bolo) o descarta.", ""]
    det = OUT / "detector.json"
    if det.exists():
        d = json.loads(det.read_text(encoding="utf-8"))
        c = d["elegido"]
        lines += ["## Detector (días de ajuste, sin alarma)", "",
                  f"{d['dias']} días simulados ({d['dias'] // 3} por caso). Regla de elección, fijada antes de mirar: "
                  f"a lo más {f(MAX_FALSE)} falsas alarmas al día en días normales; entre los que cumplen, la mayor "
                  "detección.", "",
                  f"**Elegido**: d ≥ {f(c['umbral'], 2)} mg/kg/min durante {c['lecturas']} lecturas seguidas, sin comida "
                  f"registrada a menos de {c['tras_comida']} min y con CGM ≥ {c['cgm_min']:.0f} mg/dL.", "",
                  "| Umbral d | Lecturas | Min. tras comida | CGM mín. | Falsas/día (día normal) | Detección sin bolo | "
                  "Retardo (min) | Detección con bolo | Retardo (min) |", "|---|---|---|---|---|---|---|---|---|"]
        for r in d["frontera"]:
            star = " ★" if all(r[k] == c[k] for k in ("umbral", "lecturas", "tras_comida", "cgm_min")) else ""
            lines.append(f"| {f(r['umbral'], 2)}{star} | {r['lecturas']} | {r['tras_comida']} | {r['cgm_min']:.0f} | "
                         f"{f(r['falsas_dia'], 2)} | {f(100 * r['deteccion_sin_bolo'], 0)} % | {f(r['retardo_sin_bolo'], 0)} | "
                         f"{f(100 * r['deteccion_con_bolo'], 0)} % | {f(r['retardo_con_bolo'], 0)} |")
        lines += ["", "La tabla muestra, para cada nivel de falsas alarmas, el detector con más detección (frontera).", ""]
    loop = OUT / "lazo.json"
    if loop.exists():
        d = json.loads(loop.read_text(encoding="utf-8"))
        lines += ["## Lazo cerrado con el detector elegido (días de evaluación)", "",
                  "| Caso | Alarma | Días | TIR | Bajo 70 | Bajo 54 | Sobre 180 | Sobre 250 | Rescates/día | Avisos/día | "
                  "Falsos/día | Días con aviso confirmado | Retardo (min) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for case in CASES:
            for label, name in (("sin_alarma", "no"), ("con_alarma", "sí")):
                s = d["resumen"].get(case, {}).get(label)
                if s:
                    lines.append(f"| {CASE_LABEL[case]} | {name} | {s['n']} | {f(s['tir'])} % | {f(s['tbr70'])} % | "
                                 f"{f(s['tbr54'], 2)} % | {f(s['tar180'])} % | {f(s['tar250'])} % | {f(s['rescates'])} | "
                                 f"{f(s['avisos_dia'], 2)} | {f(s['falsos_dia'], 2)} | "
                                 f"{f(100 * s['avisos_confirmados'], 0)} % | {f(s['retardo'], 0)} |")
        lines += ["", "Diferencia pareada con alarma − sin alarma (mismos días; IC 95 % remuestreando pacientes):", ""]
        for case in CASES:
            r = d["resumen"].get(case, {})
            if "dif_tir" in r:
                parts = [f"{name} {r[k][0]:+.1f} [{r[k][1]:+.1f}; {r[k][2]:+.1f}]"
                         for k, name in (("dif_tir", "TIR"), ("dif_tbr70", "bajo 70"), ("dif_tar180", "sobre 180"))]
                lines.append(f"- **{CASE_LABEL[case]}**: " + "; ".join(parts) + " puntos porcentuales.")
        lines.append("")
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {DOC.relative_to(ROOT)}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paso", choices=("trazas", "detector", "lazo", "reporte"))
    ap.add_argument("--dias", type=int, default=6, help="días por paciente y tipo de sesión")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    LOCAL.mkdir(parents=True, exist_ok=True)
    world = get_world("deichmann")
    traces_path = LOCAL / "trazas.pkl"
    if args.paso == "trazas":
        res = run(jobs(world, args.dias, TUNE, CASES), args.procesos, "trazas (ajuste)")
        traces_path.write_bytes(pickle.dumps(res))
    if args.paso in ("trazas", "detector"):
        traces = pickle.loads(traces_path.read_bytes())
        table = grid(traces)
        best = choose(table)
        frontier, seen = [], -1.0
        for r in sorted(table, key=lambda r: (r["falsas_dia"], -r["deteccion_sin_bolo"] - r["deteccion_con_bolo"])):
            score = r["deteccion_sin_bolo"] + r["deteccion_con_bolo"]
            if score > seen:
                frontier.append(r)
                seen = score
        (OUT / "detector.json").write_text(json.dumps({"dias": len(traces), "elegido": best, "frontera": frontier,
                                                       "grilla": table}, indent=1, ensure_ascii=False), encoding="utf-8")
        print("elegido:", best, flush=True)
    if args.paso == "lazo":
        best = json.loads((OUT / "detector.json").read_text(encoding="utf-8"))["elegido"]
        cfg = detector_cfg(best)
        res = {"sin_alarma": run(jobs(world, args.dias, EVAL, CASES), args.procesos, "sin alarma (evaluación)"),
               "con_alarma": run(jobs(world, args.dias, EVAL, CASES, cfg), args.procesos, "con alarma (evaluación)")}
        (LOCAL / "lazo.pkl").write_bytes(pickle.dumps(res))
        (OUT / "lazo.json").write_text(json.dumps({"detector": cfg, "resumen": summarize_loop(res)}, indent=1,
                                                  ensure_ascii=False), encoding="utf-8")
    report()


if __name__ == "__main__":
    main()
