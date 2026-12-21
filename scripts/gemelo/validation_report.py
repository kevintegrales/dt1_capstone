"""Calcula todos los resultados de validación y los escribe en resultados/validacion_simulador/resultados_validacion.md.

Uso:  python scripts/gemelo/validation_report.py
"""

import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT / "tests"))

from helpers import run_fig4  # noqa: E402
from make_figures import horizon_data, identifiability_data  # noqa: E402

from t1dsim import datasets as ds, simulate  # noqa: E402
from t1dsim.fit import FitSettings, fit_day  # noqa: E402
from t1dsim.metrics import rmsd  # noqa: E402
from t1dsim.params import load_original  # noqa: E402
from t1dsim.validation import STRATUM_LABELS, fit_and_predict, stratified_report  # noqa: E402

TABLE1 = {(1, 1): (11.4, 6.7), (1, 2): (84.6, 22.0), (2, 1): (34.2, 7.8), (2, 2): (36.6, 15.7),
          (3, 1): (9.3, 5.9), (3, 2): (15.8, 7.6), (4, 1): (11.0, 5.3), (4, 2): (16.8, 10.7),
          (5, 1): (12.8, 10.1), (5, 2): (43.1, 15.9)}


def fmt(x, nd=1):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{nd}f}"


def equivalence():
    rows = []
    worst = {"odeint": 0.0, "rk4": 0.0}
    for study in ds.VALIDATION_STUDIES:
        case = ds.validation_case(study)
        ref = ds.load_reference_output("validation", study)["G"].to_numpy()
        for m in worst:
            worst[m] = max(worst[m], np.abs(simulate(case.x0, case.params, case.inputs, method=m).G[0] - ref).max())
    rows.append(("13 estudios de validación (parámetros ajustados)", worst["odeint"], worst["rk4"]))

    w_ode, w_rk4 = 0.0, 0.0
    for study in ds.VALIDATION_STUDIES:
        stored = np.genfromtxt(ds.ORIGINAL_DIR / "results_validation" / f"BGpred_{study}.csv", delimiter=",")
        cases = ds.validation_pred_cases(study)
        for c, row in zip(cases[:5], stored[:5]):
            w_ode = max(w_ode, np.abs(simulate(c.x0, c.params, c.inputs, method="odeint").G[0] - row).max())
        res = simulate(np.vstack([c.x0 for c in cases]), [c.params for c in cases], np.stack([c.inputs for c in cases]))
        w_rk4 = max(w_rk4, np.abs(res.G - stored).max())
    rows.append(("13 × 261 trayectorias de los autores (BGpred; odeint en 5 por estudio)", w_ode, w_rk4))

    w_rk4 = 0.0
    for name, start, dur, ac, _ in ds.fig4_scenarios():
        ref = ds.load_reference_output("fig4", name)["G"].to_numpy()
        w_rk4 = max(w_rk4, np.abs(run_fig4(name, start, dur, ac)[0].G_hist[0] - ref).max())
    name, start, dur, ac, _ = ds.fig4_scenarios()[3]
    w_ode = np.abs(run_fig4(name, start, dur, ac, method="odeint")[0].G_hist[0]
                   - ds.load_reference_output("fig4", name)["G"].to_numpy()).max()
    rows.append(("Fig. 4: 15 días completos con calculadora de bolo (odeint en 1)", w_ode, w_rk4))

    worst = {"odeint": 0.0, "rk4": 0.0}
    for p in range(1, 6):
        for d in (1, 2):
            case = ds.patient_day_case(p, d)
            ref = ds.load_reference_output("patients", case.name)["G"].to_numpy()
            for m in worst:
                worst[m] = max(worst[m], np.abs(simulate(case.x0, case.params, case.inputs, method=m).G[0] - ref).max())
    rows.append(("Replay de 5 niños × 2 días", worst["odeint"], worst["rk4"]))
    return rows


def children():
    base = load_original("T1D-V1")
    rows, pred_pairs = [], []
    for p in range(1, 6):
        d1, d2 = ds.patient_day_data(p, 1), ds.patient_day_data(p, 2)
        replay = []
        for d in (1, 2):
            case = ds.patient_day_case(p, d)
            g = simulate(case.x0, case.params, case.inputs).G[0][case.data["time"].astype(int).to_numpy()]
            replay.append(rmsd(g, case.data["Glc"].to_numpy()))
        fit_paper = fit_day(d1, base, FitSettings(use_sensor_delay=False, n_starts=3))
        paper = fit_and_predict(d1, d2, base, FitSettings(n_starts=3), mode="paper")
        pred = fit_and_predict(d1, d2, base, FitSettings(n_starts=3), mode="prediction")
        pred_pairs.append((d2, pred.prediction))
        rows.append({
            "p": p, "t1_d1": TABLE1[(p, 1)][0], "t1_d2": TABLE1[(p, 2)][0], "replay_d1": replay[0], "replay_d2": replay[1],
            "fit_paper": fit_paper.rmsd, "fit_delay": paper.fit.rmsd, "paper_d2": paper.prediction.rmsd,
            "paper_d2_mard": paper.prediction.mard, "pred_d2": pred.prediction.rmsd, "pred_d2_mard": pred.prediction.mard,
            "p1": fit_paper.value("p1"), "p3": fit_paper.value("p3"), "Gb": fit_paper.value("Gb"),
            "p3_paper": load_original(f"patient{p}")["p3"],
        })
    return rows, stratified_report(pred_pairs)


def main():
    t0 = time.time()
    out = ["# Resultados de validación del simulador\n",
           f"> Generado por `scripts/gemelo/validation_report.py` el {date.today().isoformat()}. "
           "No editar a mano: volver a correr el script.\n"]

    print("Equivalencia con el código original…")
    out.append("## 1. Equivalencia con el código original (Fases 1 y 2)\n")
    out.append("Diferencia máxima de glucosa contra las salidas del código original (`reference/outputs/`) "
               "y las trayectorias guardadas por los autores. Meta del plan: < 0.5 mg/dL para RK4.\n")
    out.append("| Conjunto | odeint (mismo esquema que el original) [mg/dL] | RK4 de paso fijo [mg/dL] |")
    out.append("|---|---|---|")
    for label, ode, rk in equivalence():
        out.append(f"| {label} | {ode:.1e} | {rk:.3f} |")

    print("Tiempos…")
    import timing
    out.append("\n## 2. Tiempos de cómputo (Fase 2, prueba R6)\n")
    out.append("Medidos en el contenedor de desarrollo (4 núcleos), mejor de 3 repeticiones, tras compilar.\n")
    out.append("| Carga | Tiempo [s] |")
    out.append("|---|---|")
    for label, func in [
        ("1 paciente × 1 día (una evaluación de la personalización)",
         lambda: timing.Simulator(ds.fig4_params()).advance(1440)),
        ("MPC: 198 acciones × 20 escenarios × 6 h", lambda: timing.mpc_decision()),
        ("MPC: certificar 5 acciones × 200 escenarios × 6 h", lambda: timing.mpc_decision(5, 200)),
        ("MPC hora de dormir: 66 acciones × 20 escenarios × 10 h", lambda: timing.mpc_decision(66, 20, 600)),
        ("RL: 1000 pacientes × 1 día", lambda: timing.Simulator(ds.fig4_params(), horizon=1440).replicate(1000).advance(1440)),
    ]:
        func()
        best = min(timing._once(func) for _ in range(3))
        out.append(f"| {label} | {best:.3f} |")

    print("Niños del artículo…")
    rows, report = children()
    out.append("\n## 3. Niños del artículo (Fase 6)\n")
    out.append("RMSD [mg/dL] sobre todas las lecturas de CGM de 24 h. «Tabla 1» = valor del artículo para las 24 h "
               "completas (entre paréntesis en el artículo cuando excluye excursiones).\n")
    out.append("| Niño | Tabla 1 día 1 | Replay día 1 | Nuestro ajuste día 1 (como el artículo) | Ajuste día 1 con sensor | "
               "Tabla 1 día 2 | Replay día 2 | Día 2 modo artículo | Día 2 modo predicción |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        out.append(f"| #{r['p']} | {r['t1_d1']} | {fmt(r['replay_d1'])} | {fmt(r['fit_paper'])} | {fmt(r['fit_delay'])} | "
                   f"{r['t1_d2']} | {fmt(r['replay_d2'])} | {fmt(r['paper_d2'])} | {fmt(r['pred_d2'])} |")
    mean = lambda k: np.mean([r[k] for r in rows])  # noqa: E731
    out.append(f"| **media** | {mean('t1_d1'):.1f} | {mean('replay_d1'):.1f} | {mean('fit_paper'):.1f} | "
               f"{mean('fit_delay'):.1f} | {mean('t1_d2'):.1f} | {mean('replay_d2'):.1f} | {mean('paper_d2'):.1f} | "
               f"{mean('pred_d2'):.1f} |")
    out.append("\nParámetros del ajuste del día 1 (como el artículo) frente a los publicados:\n")
    out.append("| Niño | p1 nuestro | p3 nuestro | p3 artículo | Gb nuestro [mg/dL] |")
    out.append("|---|---|---|---|---|")
    for r in rows:
        out.append(f"| #{r['p']} | {r['p1']:.2e} | {r['p3']:.2e} | {r['p3_paper']:.2e} | {r['Gb']:.0f} |")

    out.append("\n### Por tipo de sesión (modo predicción, día 2)\n")
    out.append("| Estrato | Sesiones | Lecturas | RMSD [mg/dL] | MARD [%] | ¿Regla de respaldo? |")
    out.append("|---|---|---|---|---|---|")
    for s, row in report.table.items():
        out.append(f"| {STRATUM_LABELS[s]} | {row['n_sessions']} | {row['n_points']} | {fmt(row['rmsd'])} | "
                   f"{fmt(row['mard'])} | {'sí' if row['fallback'] else ('no' if row['n_sessions'] else '—')} |")

    print("Pronóstico a horizonte…")
    model, persist = horizon_data()
    out.append("\n### Pronóstico desde la lectura actual (día 2, media de 5 niños)\n")
    out.append("| Horizonte [min] | Gemelo personalizado RMSD [mg/dL] | Persistencia RMSD [mg/dL] |")
    out.append("|---|---|---|")
    for h in sorted(model):
        out.append(f"| {h} | {np.mean(model[h]):.1f} | {np.mean(persist[h]):.1f} |")

    print("Identificabilidad…")
    ident = identifiability_data()
    out.append("\n## 4. Identificabilidad de p3 con datos sintéticos (Fase 6)\n")
    out.append("Días sintéticos con p3 conocido, ruido de sensor de Breton-Kovatchev y lecturas cada 5 min; "
               "8 repeticiones por configuración.\n")
    out.append("| Configuración | Error de p3: mediana [%] | media [%] | máximo [%] |")
    out.append("|---|---|---|---|")
    for label, errs in ident.items():
        out.append(f"| {label} | {np.median(errs):.0f} | {np.mean(errs):.0f} | {np.max(errs):.0f} |")

    path = ROOT / "resultados" / "validacion_simulador" / "resultados_validacion.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Listo: {path} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
