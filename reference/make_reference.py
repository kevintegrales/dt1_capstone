"""Genera las salidas de referencia del código original de Deichmann et al. (2023).

Ejecuta, sin modificarlo, el código oficial copiado en ``reference/deichmann2023/``
(commit 6bc0a4f de https://gitlab.com/csb.ethz/t1d-exercise-model) y guarda sus
trayectorias en ``reference/outputs/``. Nuestra reimplementación se compara contra
estos archivos (pruebas V2-V4 del plan de implementación).

Genera tres grupos de salidas:

1. ``fig4/``: las 15 simulaciones de día completo de la Fig. 4 (decisión D1).
2. ``patients/``: el replay de los 5 niños, 2 días cada uno (Fig. 5 y Tabla 1).
3. ``validation/``: las trayectorias ajustadas de los 13 estudios de validación
   (líneas continuas de la Fig. 3 y de la Fig. F del material suplementario).

Además verifica que el código original, corrido con las librerías actuales, sigue
dando las trayectorias que los autores guardaron (``results_validation/BGpred_*.csv``),
y compara el RMSD y el MARD de los replays con la Tabla 1 del artículo.

Uso (requiere numpy, scipy y pandas):

    python reference/make_reference.py
"""

import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import scipy

HERE = Path(__file__).resolve().parent
ORIG = HERE / "deichmann2023"
OUT = HERE / "outputs"

ORIGINAL_COMMIT = "6bc0a4f6b728a274a51d271a79cb59c24848b19a"

# El código original lee 'parameters/...' con rutas relativas, así que se ejecuta
# desde su propia carpeta.
os.chdir(ORIG)
sys.path.insert(0, str(ORIG))
import functions.PAmodel as GIM  # noqa: E402
import functions.compute_ub as basal  # noqa: E402

STATES = ["x1", "x2", "I", "X", "Q1", "Q2", "Y", "Z", "rGU", "rGP", "tPA", "PAint", "rdepl", "th"]
FLOAT_FORMAT = "%.10g"

# Tabla 1 del artículo: (RMSD [mg/dl], MARD [%]) de las 24 h completas.
# Donde los autores excluyeron excursiones inexplicables, este es el valor entre paréntesis.
TABLE1_FULL_DAY = {
    (1, 1): (11.4, 6.7), (1, 2): (84.6, 22.0),
    (2, 1): (34.2, 7.8), (2, 2): (36.6, 15.7),
    (3, 1): (9.3, 5.9), (3, 2): (15.8, 7.6),
    (4, 1): (11.0, 5.3), (4, 2): (16.8, 10.7),
    (5, 1): (12.8, 10.1), (5, 2): (43.1, 15.9),
}

VALIDATION_STUDIES = [f"RabasaLhoret_{i}" for i in range(1, 9)] + ["Maran", "Iscoe", "Zaharieva", "Dube1", "Dube2"]
N_DRIFT_CHECK = 10  # conjuntos de parámetros por estudio para comparar con BGpred_*.csv


def load_params(path):
    """Lee un archivo de parámetros 'nombre;valor' sin encabezado, como el código original."""
    return pd.read_csv(path, header=None, dtype={0: str}, delimiter=";").set_index(0).squeeze().to_dict()


def save_trajectory(path, model, inputs):
    """Guarda entradas por minuto y estados del modelo en un CSV."""
    columns = [c for c in STATES + ["G"] if c in model.columns]
    df = pd.DataFrame({"t": np.arange(len(model)), **inputs})
    df = pd.concat([df, model[columns].reset_index(drop=True)], axis=1)
    df.to_csv(path, index=False, float_format=FLOAT_FORMAT)


def fig4():
    """Simulaciones de día completo de la Fig. 4 (copia de los escenarios de fullday_simulations.py)."""
    out = OUT / "fig4"
    out.mkdir(parents=True, exist_ok=True)

    Gb, Ib, weight = 120, 12, 70
    t_sim = 1441
    t_meal = [60, 420, 780]
    D = [4e4, 6e4, 5e4]
    params = load_params("parameters/params_standard.csv")

    meal = np.zeros(t_sim)
    meal[t_meal] = D
    ub = basal.compute_ub(Ib, weight)

    # (nombre, inicio del ejercicio [min], duración [min], intensidad [AC], %VO2max)
    scenarios = [("rest", None, 0, 0.0, 0)]
    for pa_start in (240, 600):
        for duration in (30, 60, 180):
            for pct, ac in ((30, 2095.0), (60, 4317.0), (90, 6539.0)):
                if pct == 90 and duration != 30:  # el script original solo simula 90 % durante 30 min
                    continue
                scenarios.append((f"pa{pa_start:04d}_dur{duration:03d}_vo2{pct:02d}", pa_start, duration, ac, pct))

    index = []
    for name, pa_start, duration, ac, pct in scenarios:
        u = np.zeros(t_sim)
        AC = np.zeros(t_sim)
        if pa_start is not None:
            AC[pa_start:pa_start + duration] = ac

        model = GIM.compute_glucose_simulation(params, [Gb, Ib], weight, AC, meal, u=u, bolus_calc=True)

        # El código original agrega a 'u' los bolos que calcula en cada comida.
        save_trajectory(out / f"{name}.csv", model, {"u": u, "ub": np.full(t_sim, ub), "AC": AC, "meal": meal})
        boluses = {int(k): u[k] / 1e6 for k in np.nonzero(u)[0]}
        index.append({
            "file": f"fig4/{name}.csv",
            "pa_start_min": pa_start,
            "pa_duration_min": duration,
            "AC_counts_per_min": ac,
            "vo2max_pct": pct,
            "boluses_U_at_min": boluses,
            "G_min": float(model["G"].min()),
            "G_max": float(model["G"].max()),
        })
        print(f"  fig4/{name}: G entre {model['G'].min():.1f} y {model['G'].max():.1f} mg/dl")

    return {
        "description": "Fig. 4: día completo desde las 6:00 (t = 0), paciente estándar",
        "params_file": "parameters/params_standard.csv",
        "Gb_mg_dl": Gb, "Ib_uU_ml": Ib, "weight_kg": weight, "ub_uU_min": ub,
        "meals_min": t_meal, "meals_mg": D,
        "bolus_calculator": {"Gt_mg_dl": 120, "ICR_g_per_U": 17, "CF_mg_dl_per_U": 28, "rounding_U": 0.5},
        "scenarios": index,
    }


def patients():
    """Replay de los 5 niños con sus parámetros personalizados (copia de run_patient_simulation.py)."""
    out = OUT / "patients"
    out.mkdir(parents=True, exist_ok=True)

    results = []
    for patient in range(1, 6):
        params = load_params(f"parameters/params_patient{patient}.csv")
        for day in range(1, 3):
            tag = f"patient{patient}_day{day}"
            data = pd.read_csv(f"data_patients/data_{tag}.csv")
            inputs = pd.read_csv(f"data_patients/input_{tag}.csv")
            info = pd.read_csv(f"data_patients/info_{tag}.csv")
            meal_params = pd.read_csv(f"parameters/meal_params/meal_params_{tag}.csv", delimiter=",")

            Gb, Ib = info[["Gb", "Ib"]].iloc[0]
            G0 = data["Glc"].iloc[0]
            w = info["w"].iloc[0]
            AC = np.array(inputs["AC"])
            u = np.array(inputs["u"])
            ub = np.array(inputs["ub"])
            meal = np.array(inputs["meal"])

            model = GIM.compute_glucose_replay(params, [Gb, Ib], w, AC, meal, u, ub, G0=G0,
                                               params_meal={"f": meal_params["f"].to_list(),
                                                            "tau_m": meal_params["tau_m"].to_list()})
            save_trajectory(out / f"{tag}.csv", model, {"u": u, "ub": ub, "AC": AC, "meal": meal})

            # Error del replay frente al CGM en las 24 h completas.
            minutes = data["time"].astype(int).to_numpy()
            observed = data["Glc"].to_numpy()
            simulated = model["G"].to_numpy()[minutes]
            rmsd = float(np.sqrt(np.mean((simulated - observed) ** 2)))
            mard = float(100 * np.mean(np.abs(simulated - observed) / observed))
            paper_rmsd, paper_mard = TABLE1_FULL_DAY[(patient, day)]
            results.append({
                "file": f"patients/{tag}.csv",
                "Gb_mg_dl": float(Gb), "Ib_uU_ml": float(Ib), "G0_mg_dl": float(G0), "weight_kg": float(w),
                "rmsd_mg_dl": round(rmsd, 2), "mard_pct": round(mard, 2),
                "table1_rmsd_mg_dl": paper_rmsd, "table1_mard_pct": paper_mard,
            })
            print(f"  patients/{tag}: RMSD {rmsd:.1f} (Tabla 1: {paper_rmsd}), MARD {mard:.1f} % (Tabla 1: {paper_mard})")

    return {
        "description": "Fig. 5 y Tabla 1: replay de 24 h desde la primera lectura de CGM; RMSD y MARD sobre todas las lecturas",
        "days": results,
    }


def validation():
    """Estudios de validación (copia de suppl/run_PAmodel_validation.py) y control de deriva numérica."""
    out = OUT / "validation"
    out.mkdir(parents=True, exist_ok=True)

    pval = pd.read_csv("parameters/params_validation.csv", delimiter=";")
    p_pred = pd.read_csv("parameters/params_T1D-V1_pred.csv", delimiter=";")
    k = N_DRIFT_CHECK

    results = []
    for idx, study in enumerate(VALIDATION_STUDIES):
        inputs = pd.read_csv(f"data/input_{study}.csv")
        info = pd.read_csv(f"data/info_{study}.csv")
        params = pval.iloc[idx].to_dict()

        Gb, Ib = info[["Gb", "Ib"]].iloc[0]
        w = info["w"].iloc[0]
        AC = np.array(inputs["AC"])
        meal = np.array(inputs["meal"])

        if idx in (8, 9):  # Maran e Iscoe: la entrada es la insulina plasmática medida
            I = np.array(inputs["Ins"])
            model = GIM.compute_glucose_data(params, [Gb, Ib], w, AC, meal, I=I)
            pred_kwargs = {"I": I}
            saved_inputs = {"Ins": I, "AC": AC, "meal": meal}
        elif idx == 10:  # Zaharieva: insulina inyectada, sin parámetros de comida
            u = np.array(inputs["u"])
            ub = np.array(inputs["ub"])
            model = GIM.compute_glucose_data(params, [Gb, Ib], w, AC, meal, u=u, ub=ub)
            pred_kwargs = {"u": u, "ub": ub}
            saved_inputs = {"u": u, "ub": ub, "AC": AC, "meal": meal}
        else:
            u = np.array(inputs["u"])
            ub = np.array(inputs["ub"])
            meal_name = "RabasaLhoret" if idx < 8 else "Dube"
            meal_params = pd.read_csv(f"parameters/meal_params/meal_params_{meal_name}.csv", delimiter=",")
            model = GIM.compute_glucose_data(params, [Gb, Ib], w, AC, meal, u=u, ub=ub,
                                             params_meal={"f": meal_params["f"].to_list(),
                                                          "tau_m": meal_params["tau_m"].to_list()})
            meal_pred = pd.read_csv(f"parameters/meal_params/meal_params_{meal_name}_pred.csv", delimiter=";")
            if idx < 8:
                f_pred = np.array(meal_pred["f"]).reshape(meal_pred.shape[0], 1)
                tau_pred = np.array(meal_pred["tau_m"]).reshape(meal_pred.shape[0], 1)
            else:
                f_pred = np.array(meal_pred[["f1", "f2"]])
                tau_pred = np.array(meal_pred[["tau_m1", "tau_m2"]])
            pred_kwargs = {"u": u, "ub": ub, "params_meal": {"f": f_pred[:k], "tau_m": tau_pred[:k]}}
            saved_inputs = {"u": u, "ub": ub, "AC": AC, "meal": meal}

        save_trajectory(out / f"{study}.csv", model, saved_inputs)

        # ¿El código original, con las librerías de hoy, reproduce lo que guardaron los autores?
        G_now = GIM.compute_glucose_pred_interval(p_pred.iloc[:k], [Gb, Ib], w, AC, meal, **pred_kwargs)
        G_stored = np.genfromtxt(f"results_validation/BGpred_{study}.csv", delimiter=",")[:k]
        drift = float(np.max(np.abs(G_now - G_stored)))
        results.append({"file": f"validation/{study}.csv", "params_row": idx,
                        "max_abs_diff_vs_BGpred_mg_dl": drift})
        print(f"  validation/{study}: diferencia máxima con BGpred (primeros {k} conjuntos) = {drift:.2e} mg/dl")

    return {
        "description": "Trayectorias ajustadas de los 13 estudios de validación (parámetros de params_validation.csv)",
        "drift_check": f"Primeros {k} conjuntos de params_T1D-V1_pred.csv recalculados y comparados con results_validation/BGpred_*.csv",
        "studies": results,
    }


def main():
    OUT.mkdir(exist_ok=True)
    print("Fig. 4 (día completo)")
    fig4_meta = fig4()
    print("Replay de pacientes (Fig. 5, Tabla 1)")
    patients_meta = patients()
    print("Estudios de validación (Fig. 3, Fig. F)")
    validation_meta = validation()

    metadata = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "original_code": {
            "repository": "https://gitlab.com/csb.ethz/t1d-exercise-model",
            "commit": ORIGINAL_COMMIT,
            "files_used": ["functions/PAmodel.py", "functions/compute_Ra.py",
                           "functions/compute_ub.py", "functions/bolus_calc.py"],
            "license": "BSD-3-Clause (ver deichmann2023/LICENSE)",
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "pandas": pd.__version__,
        },
        "state_columns": STATES + ["G"],
        "time_unit": "min",
        "fig4": fig4_meta,
        "patients": patients_meta,
        "validation": validation_meta,
    }
    with open(OUT / "metadata.json", "w", encoding="utf-8") as fh:
        json.dump(metadata, fh, indent=2, ensure_ascii=False)
    print(f"Listo: {OUT}")


if __name__ == "__main__":
    main()
