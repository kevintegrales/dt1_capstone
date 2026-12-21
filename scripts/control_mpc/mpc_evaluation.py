"""Evaluación del MPC en lazo cerrado contra la calculadora con reducciones de Riddell (Informe 5.4).

Para cada paciente virtual (5 niños del artículo y HUPA-0027) y cada tipo de sesión (sin
ejercicio, aeróbico < 80 %, aeróbico ≥ 80 %, intervalos y fuerza) se simulan días en el mundo
de prueba. Cada día se genera con una semilla y es el mismo para todas las estrategias:
comidas, error de la foto, ejercicio real, paciente «real» y ruido del sensor.

Estrategias: la calculadora calibrada (línea base); el MPC con ε = 5 % (el valor de la
Propuesta) y con otros ε (``--eps``); como ablación, el MPC sin filtro de Kalman (solo
reconstrucción, con el nivel ajustado a cada lectura); el MPC con la restricción en el tiempo
esperado bajo 70 (decisión M26); y, con ``--prebolo``, las mismas con las comidas anunciadas
20 min antes de comer (decisión M25).

Uso:  python scripts/control_mpc/mpc_evaluation.py [--dias 2] [--eps 0.2,0.4] [--sin-ablacion] [--sin-prebolo] [--procesos N]
Escribe resultados/diseno_mpc/resultados_mpc.md y resultados/diseno_mpc/figuras/mpc_*.png.
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")  # un proceso por día simulado; numba en un hilo

import argparse  # noqa: E402
import multiprocessing  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT))

from mpc.calibration import calibrate_calculator  # noqa: E402
from mpc.closed_loop import SESSION_LABELS, SESSION_TYPES, make_day_plan, run_day  # noqa: E402
from mpc.config import EstimatorSettings, MPCConfig  # noqa: E402
from mpc.strategies import CalculatorStrategy, MPCStrategy  # noqa: E402
from mpc.virtual_patients import cohort, real_patient  # noqa: E402
from t1dsim.anaerobic import AnaerobicFit, AnaerobicLibrary  # noqa: E402
from t1dsim.metrics import glycemic_metrics  # noqa: E402

DOC = ROOT / "resultados" / "diseno_mpc" / "resultados_mpc.md"
FIG = ROOT / "resultados" / "diseno_mpc" / "figuras"
METRICS = (("tir_pct", "TIR 70–180 [%]"), ("tbr70_pct", "TBR < 70 [%]"), ("tbr54_pct", "TBR < 54 [%]"),
           ("tar180_pct", "TAR > 180 [%]"), ("tar250_pct", "TAR > 250 [%]"), ("lbgi", "LBGI"), ("hbgi", "HBGI"),
           ("cv_pct", "CV [%]"))


def anaerobic_library(seed):
    """Biblioteca (A, T) «ajustada» a sesiones previas del paciente (misma distribución que el mundo de prueba)."""
    rng = np.random.default_rng(seed)
    lib = AnaerobicLibrary()
    for _ in range(10):
        lib.add("intervals", AnaerobicFit(float(rng.uniform(20, 60)), float(rng.uniform(30, 120)), 0, 0, 0))
        lib.add("strength", AnaerobicFit(float(rng.uniform(10, 40)), float(rng.uniform(30, 120)), 0, 0, 0))
    return lib


PREBOLUS = ", pre-bolo"
PREBOLUS_LEAD = 20   # min de anticipación del anuncio (decisión M25)


def strategies(p, k, eps_list, ablation, prebolus):
    """[(estrategia, anticipación del anuncio de comidas [min])]."""
    lib = anaerobic_library(1000 + k)

    def mpc(name, cfg, **kw):
        strat = MPCStrategy(p, cfg=cfg, anaerobic=lib, **kw)
        strat.name = name
        return strat

    eps_all = (0.05,) + tuple(e for e in eps_list if e != 0.05)
    out = [(CalculatorStrategy(p), 0)]
    out += [(mpc(f"MPC (ε = {100 * e:g} %)", MPCConfig(epsilon=e)), 0) for e in eps_all]
    if ablation:
        e = eps_list[0]
        out.append((mpc(f"MPC (ε = {100 * e:g} %) sin UKF", MPCConfig(epsilon=e),
                        estimator=replace(EstimatorSettings(), mode="level")), 0))
    out.append((mpc("MPC (TBR ≤ 4 %)", MPCConfig(constraint="tbr")), 0))
    if prebolus:
        calc = CalculatorStrategy(p)
        calc.name = "calculadora" + PREBOLUS
        out.append((calc, PREBOLUS_LEAD))
        out += [(mpc(f"MPC (ε = {100 * e:g} %){PREBOLUS}", MPCConfig(epsilon=e)), PREBOLUS_LEAD) for e in eps_list]
        out.append((mpc("MPC (TBR ≤ 4 %)" + PREBOLUS, MPCConfig(constraint="tbr")), PREBOLUS_LEAD))
    return out


def one_day(task):
    """Un día de un paciente con todas las estrategias (se ejecuta en un proceso aparte)."""
    k, calc, j, stype, day, eps, ablation, prebolus = task
    p = cohort()[k].with_calc(calc)
    # Semillas distintas de las usadas para elegir ε y de las de calibración: días nunca vistos.
    seed = 500_000 + 10_000 * (k + 1) + 100 * j + day
    real = real_patient(p, np.random.default_rng([seed, 1]))
    plan = make_day_plan(np.random.default_rng([seed, 2]), p, stype, seed=seed)
    return [(p.name, stype, day, strat.name, run_day(p, real, strat, plan, announce_lead=lead), plan)
            for strat, lead in strategies(p, k, eps, ablation, prebolus)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=2, help="días por paciente y tipo de sesión")
    ap.add_argument("--eps", default="0.2,0.4", help="valores de ε a evaluar además del 5 %% de la Propuesta")
    ap.add_argument("--sin-ablacion", action="store_true")
    ap.add_argument("--sin-prebolo", action="store_true")
    ap.add_argument("--pacientes", type=int, default=None, help="solo los primeros N pacientes (pruebas rápidas)")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    args = ap.parse_args()
    args.eps = tuple(float(e) for e in str(args.eps).split(","))
    t_start = time.time()
    patients = cohort()[:args.pacientes]
    calib = {}
    tasks = []
    for k, p in enumerate(patients):
        calc, table = calibrate_calculator(p)
        calib[p.name] = (calc, [r for r in table if r["icr"] == calc.icr and r["cf"] == calc.cf][0])
        for j, stype in enumerate(SESSION_TYPES):
            for day in range(args.dias):
                tasks.append((k, calc, j, stype, day, args.eps, not args.sin_ablacion, not args.sin_prebolo))
    print(f"calibración lista ({time.time() - t_start:.0f} s); {len(tasks)} días a simular", flush=True)
    runs, examples = [], {}
    # «spawn»: el proceso principal ya usó numba (OpenMP) al calibrar, y fork() no es seguro después.
    with ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn")) as pool:
        for i, result in enumerate(pool.map(one_day, tasks)):
            for name, stype, day, strat, out, plan in result:
                runs.append((name, stype, day, strat, out))
                if day == 0 and stype == "aerobic_low" and name == patients[-1].name:
                    examples[strat] = (out, plan)
            if (i + 1) % 10 == 0:
                print(f"  {i + 1}/{len(tasks)} días ({time.time() - t_start:.0f} s)", flush=True)
    write_report(args, patients, runs, calib, time.time() - t_start)
    make_figures(runs, examples, patients)
    print(f"Listo en {time.time() - t_start:.0f} s")


# ---------------------------------------------------------------------------- reporte
def pooled(runs, **filters):
    sel = [r for r in runs if all(getattr_or(r, k) == v for k, v in filters.items())]
    if not sel:
        return None, []
    return glycemic_metrics(np.concatenate([r[4].G[:-1] for r in sel])), sel


def getattr_or(run, key):
    return {"patient": run[0], "stype": run[1], "day": run[2], "strategy": run[3]}[key]


def fmt(x, nd=1):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{nd}f}"


def write_report(args, patients, runs, calib, elapsed):
    names = [p.name for p in patients]
    strat_names = list(dict.fromkeys(r[3] for r in runs))
    lines = [
        "# Resultados del MPC en lazo cerrado",
        "",
        f"> Generado por `scripts/control_mpc/mpc_evaluation.py` ({elapsed / 60:.0f} min). No editar a mano.",
        "",
        "Mundo de prueba: parámetros del paciente muestreados alrededor del gemelo, glucagón, sensibilidad "
        "intradiaria, absorción de insulina acelerada por el ejercicio, residuo anaeróbico en intervalos y fuerza, y "
        "un sensor más ruidoso que el del planificador. Cada día es idéntico para todas las estrategias. "
        f"{args.dias} día(s) por paciente y tipo de sesión; {len(names)} pacientes; días de 6:00 a 6:00.",
        "",
        "Estrategias: la calculadora calibrada (línea base); el MPC con ε = 5 %, el valor de la Propuesta; "
        "el MPC con " + ", ".join(f"ε = {100 * e:g} %" for e in args.eps)
        + (f"; como ablación, el MPC con ε = {100 * args.eps[0]:g} % sin filtro de Kalman (solo reconstrucción "
           "con el nivel ajustado a cada lectura)" if not args.sin_ablacion else "")
        + "; y el MPC que restringe el tiempo esperado bajo 70 (≤ 4 %) y bajo 54 (≤ 1 %) en el horizonte."
        + ("" if args.sin_prebolo else f" Las estrategias marcadas «{PREBOLUS.strip(', ')}» reciben el anuncio de cada "
           f"comida {PREBOLUS_LEAD} min antes de comer (las demás, al comer) y se comparan contra la calculadora "
           "con pre-bolo.")
        + " Los días evaluados usan semillas distintas de las usadas para elegir ε y para calibrar la calculadora.",
        "",
        "## 1. Calculadora calibrada (línea base)",
        "",
        "ICR y CF elegidos en el gemelo nominal (días de calibración distintos de los de evaluación): máximo TIR con "
        "TBR < 70 ≤ 4 %.",
        "",
        "| Paciente | Peso [kg] | Basal [U/día] | ICR [g/U] | CF [mg/dL/U] | TIR en calibración [%] | TBR < 70 en calibración [%] |",
        "|---|---|---|---|---|---|---|",
    ]
    for p in patients:
        calc, best = calib[p.name]
        lines.append(f"| {p.name} | {p.weight:.1f} | {p.basal_u_per_day:.1f} | {calc.icr:g} | {calc.cf:g} | "
                     f"{best['tir_pct']:.1f} | {best['tbr70_pct']:.1f} |")

    lines += ["", "## 2. Resultado por paciente (todos los días juntos)", "",
              "| Paciente | Estrategia | " + " | ".join(lab for _, lab in METRICS) + " |",
              "|---|---|" + "---|" * len(METRICS)]
    success = {}
    for name in names:
        per = {}
        for s in strat_names:
            m, _ = pooled(runs, patient=name, strategy=s)
            per[s] = m
            lines.append(f"| {name} | {s} | " + " | ".join(fmt(m[key], 2 if key in ('lbgi', 'hbgi') else 1)
                                                         for key, _ in METRICS) + " |")
        success[name] = per
    lines += ["", "## 3. Criterio de éxito del proyecto (Informe 5.4)", "",
              "Por paciente: TBR < 70 ≤ 4 %, TBR < 54 ≤ 1 %, TAR > 180 ≤ 25 %, y frente a la calculadora más TIR sin "
              "más TBR < 70.", "",
              "| Paciente | Estrategia | Metas clínicas | Más TIR que la calculadora | Sin más hipoglicemia | Cumple |",
              "|---|---|---|---|---|---|"]
    n_ok = defaultdict(int)
    for name in names:
        for s in strat_names:
            m = success[name][s]
            goals = m["tbr70_pct"] <= 4 and m["tbr54_pct"] <= 1 and m["tar180_pct"] <= 25
            base = "calculadora" + (PREBOLUS if s.endswith(PREBOLUS) else "")
            if s == base:
                lines.append(f"| {name} | {s} | {'sí' if goals else 'no'} | — | — | {'sí' if goals else 'no'} |")
                n_ok[s] += goals
                continue
            more_tir = m["tir_pct"] > success[name][base]["tir_pct"]
            no_more_hypo = m["tbr70_pct"] <= success[name][base]["tbr70_pct"] + 1e-9
            ok = goals and more_tir and no_more_hypo
            n_ok[s] += ok
            lines.append(f"| {name} | {s} | {'sí' if goals else 'no'} | {'sí' if more_tir else 'no'} | "
                         f"{'sí' if no_more_hypo else 'no'} | {'sí' if ok else 'no'} |")
    lines += ["", "Pacientes que cumplen: " + "; ".join(f"{s}: {n_ok[s]} de {len(names)}" for s in strat_names) + "."]

    lines += ["", "## 4. Por tipo de sesión (todos los pacientes juntos)", "",
              "| Tipo de sesión | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] | LBGI | HBGI |",
              "|---|---|---|---|---|---|---|---|"]
    for stype in SESSION_TYPES:
        for s in strat_names:
            m, _ = pooled(runs, stype=stype, strategy=s)
            lines.append(f"| {SESSION_LABELS[stype]} | {s} | {fmt(m['tir_pct'])} | {fmt(m['tbr70_pct'])} | "
                         f"{fmt(m['tbr54_pct'])} | {fmt(m['tar180_pct'])} | {fmt(m['lbgi'], 2)} | {fmt(m['hbgi'], 2)} |")

    lines += ["", "## 5. Cómo decide", "",
              "| Estrategia | Insulina rápida [U/día] | Inyecciones/día | Carbohidratos extra [g/día] | "
              "Decisiones/día | Certificadas [%] | Tiempo por decisión: mediana / p95 / máx [s] |",
              "|---|---|---|---|---|---|---|"]
    for s in strat_names:
        sel = [r[4] for r in runs if r[3] == s]
        decs = [d for o in sel for d in o.decisions]
        secs = np.array([d["segundos"] for d in decs])
        cert = 100 * np.mean([d["certificada"] for d in decs]) if s != base else float("nan")
        lines.append(f"| {s} | {np.mean([o.insulin_bolus for o in sel]):.1f} | {np.mean([o.injections for o in sel]):.1f} | "
                     f"{np.mean([o.carbs_extra for o in sel]):.0f} | {len(decs) / len(sel):.0f} | {fmt(cert, 0)} | "
                     f"{np.median(secs):.2f} / {np.percentile(secs, 95):.2f} / {secs.max():.2f} |")
    by_kind = defaultdict(list)
    main_mpc = f"MPC (ε = {100 * args.eps[0]:g} %)"
    for r in runs:
        if r[3] == main_mpc:
            for d in r[4].decisions:
                by_kind[d["evento"]].append(d)
    lines += ["", f"Decisiones del {main_mpc} por evento:", "",
              "| Evento | Número | Certificadas [%] | Con insulina [%] | Con carbohidratos [%] | Dosis media si inyecta [U] |",
              "|---|---|---|---|---|---|"]
    for kind, ds in by_kind.items():
        doses = [d["dosis"] for d in ds if d["dosis"] > 0]
        lines.append(f"| {kind} | {len(ds)} | {100 * np.mean([d['certificada'] for d in ds]):.0f} | "
                     f"{100 * np.mean([d['dosis'] > 0 for d in ds]):.0f} | "
                     f"{100 * np.mean([d['carbohidratos'] > 0 for d in ds]):.0f} | "
                     f"{fmt(np.mean(doses) if doses else float('nan'))} |")
    lines += ["", "![Ejemplo](figuras/mpc_ejemplo.png)", "", "![Por paciente](figuras/mpc_pacientes.png)", ""]
    if any(n.endswith(PREBOLUS) for n in strat_names):
        lines += ["![Con pre-bolo](figuras/mpc_prebolo.png)", ""]
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print(f"  {DOC.relative_to(ROOT)}")


def make_figures(runs, examples, patients):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    import _style
    _style.FIG_DIR = ROOT / "resultados" / "diseno_mpc" / "figuras"
    from _style import AQUA, BLUE, ORANGE, RAMP3, REF, SHADE, save, setup

    setup()
    strat_names = list(dict.fromkeys(r[3] for r in runs))

    def color(name):
        base = name.replace(PREBOLUS, "")
        if base == "calculadora":
            return REF
        if "sin UKF" in base:
            return AQUA
        if "TBR" in base:
            return ORANGE
        eps = [n for n in dict.fromkeys(x.replace(PREBOLUS, "") for x in strat_names)
               if n.startswith("MPC (ε") and "sin UKF" not in n]
        ramp = RAMP3 if len(eps) == 3 else [BLUE] * len(eps)   # ε es ordinal: un tono, de claro a oscuro
        return dict(zip(eps, ramp)).get(base, BLUE)

    clock = FuncFormatter(lambda x, _: f"{x % 24:.0f}:00")
    shown = [n for n in examples if not n.endswith(PREBOLUS) and "sin UKF" not in n and "5 %" not in n]
    if shown:
        fig, ax = plt.subplots(figsize=(10, 3.6))
        ax.axhspan(70, 180, color="#eef5ee", zorder=0, lw=0)
        plan = examples[shown[0]][1]
        for s in plan.actual:
            ax.axvspan(6 + s.t_start / 60, 6 + s.t_end / 60, color=SHADE, zorder=0, lw=0)
        for m in plan.meals:
            ax.axvline(6 + m.t / 60, color=REF, lw=0.8, ls=":")
        for name in shown:
            out = examples[name][0]
            hours = 6 + np.arange(len(out.G)) / 60
            ax.plot(hours, out.G, label=name, color=color(name), lw=1.6)
        ax.xaxis.set_major_formatter(clock)
        ax.set_xlabel("hora del día (líneas punteadas: comidas; banda gris: ejercicio)")
        ax.set_ylabel("glucosa en sangre [mg/dL]")
        ax.set_title(f"Un mismo día de {patients[-1].name} con ejercicio aeróbico, con cada estrategia")
        ax.legend(loc="upper right", ncol=2)
        fig.tight_layout()
        save(fig, "mpc_ejemplo.png")

    names = [p.name for p in patients]
    groups = [("mpc_pacientes.png", [n for n in strat_names if not n.endswith(PREBOLUS)], "comidas anunciadas al comer"),
              ("mpc_prebolo.png", [n for n in strat_names if n.endswith(PREBOLUS)],
               f"comidas anunciadas {PREBOLUS_LEAD} min antes (pre-bolo)")]
    for fname, group, subtitle in groups:
        if not group:
            continue
        fig, axes = plt.subplots(1, 2, figsize=(11, 3.4))
        width = 0.8 / len(group)
        for i, s in enumerate(group):
            tir = [pooled(runs, patient=n, strategy=s)[0]["tir_pct"] for n in names]
            tbr = [pooled(runs, patient=n, strategy=s)[0]["tbr70_pct"] for n in names]
            x = np.arange(len(names)) + (i - (len(group) - 1) / 2) * width
            label = s.replace(PREBOLUS, "")
            axes[0].bar(x, tir, width, label=label, color=color(s))
            axes[1].bar(x, tbr, width, label=label, color=color(s))
        axes[0].set_ylabel("TIR 70–180 [%]")
        axes[0].set_title(f"Tiempo en rango ({subtitle})")
        axes[1].set_ylabel("TBR < 70 [%]")
        axes[1].set_title("Tiempo bajo 70 (meta ≤ 4 %, línea)")
        axes[1].axhline(4, color=REF, lw=1, ls="--")
        for ax in axes:
            ax.set_xticks(np.arange(len(names)))
            ax.set_xticklabels(names, rotation=20)
        axes[1].legend(loc="upper right", fontsize=7)
        fig.tight_layout()
        save(fig, fname)


if __name__ == "__main__":
    main()
