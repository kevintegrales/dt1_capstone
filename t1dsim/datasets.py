"""Casos del repositorio oficial de Deichmann, listos para simular.

Lee los datos públicos copiados en ``reference/deichmann2023/`` (decisión D2) y arma, para
cada caso, los parámetros, el estado inicial y las entradas exactamente como lo hace el
código original. Se usa en las pruebas de equivalencia (V2-V4) y en los scripts de figuras.
"""

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from .inputs import build_inputs, ra_from_meal_vector
from .params import load_original, load_original_meals, load_original_table, update
from .steady_state import initial_state, ub_from_Ib

REPO_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_DIR = REPO_ROOT / "reference"
ORIGINAL_DIR = REFERENCE_DIR / "deichmann2023"
OUTPUTS_DIR = REFERENCE_DIR / "outputs"

VALIDATION_STUDIES = [f"RabasaLhoret_{i}" for i in range(1, 9)] + ["Maran", "Iscoe", "Zaharieva", "Dube1", "Dube2"]

# Escenarios de la Fig. 4 (fullday_simulations.py)
FIG4_MEAL_MINUTES = (60, 420, 780)       # 7:00, 13:00, 19:00 con t = 0 a las 6:00
FIG4_MEAL_GRAMS = (40.0, 60.0, 50.0)
FIG4_INTENSITIES = {30: 2095.0, 60: 4317.0, 90: 6539.0}  # %VO2máx -> AC
FIG4_STARTS = (240, 600)                  # 10:00 y 16:00
FIG4_DURATIONS = (30, 60, 180)
FIG4_N_MINUTES = 1440                     # 1441 puntos


@dataclass
class Case:
    """Un caso listo para simular: parámetros, estado inicial, entradas y datos medidos."""

    name: str
    params: dict
    x0: np.ndarray
    inputs: np.ndarray
    info: dict = field(default_factory=dict)
    data: pd.DataFrame | None = None


def _info_dict(path):
    return pd.read_csv(path).iloc[0].to_dict()


def validation_case(study, params=None, meal_f=None, meal_tau=None):
    """Estudio de validación ``study`` (ver VALIDATION_STUDIES) con los parámetros dados.

    Si no se dan parámetros, se usan los ajustados del artículo (params_validation.csv) y las
    comidas de meal_params_RabasaLhoret.csv o meal_params_Dube.csv, como el script original.
    """
    idx = VALIDATION_STUDIES.index(study)
    inp = pd.read_csv(ORIGINAL_DIR / "data" / f"input_{study}.csv")
    info = _info_dict(ORIGINAL_DIR / "data" / f"info_{study}.csv")
    if params is None:
        params = load_original_table("validation")[idx]
    params = update(params, Gb=info["Gb"], Ib=info["Ib"], BW=info["w"])

    meal = inp["meal"].to_numpy()
    if meal_f is None:
        if study.startswith("RabasaLhoret") or study.startswith("Dube"):
            mp = load_original_meals("RabasaLhoret" if study.startswith("Rabasa") else "Dube")
            meal_f, meal_tau = mp["f"].to_numpy(), mp["tau_m"].to_numpy()
        else:
            meal_f, meal_tau = [1.0], [40.0]
    ra = ra_from_meal_vector(meal, meal_f, meal_tau)

    n = len(meal) - 1  # el original integra len(AC) - 1 minutos
    if "Ins" in inp:  # Maran e Iscoe: insulina plasmática medida como entrada
        inputs = build_inputs(n, ac=inp["AC"].to_numpy(), ra=ra, I_in=inp["Ins"].to_numpy()[:n])
        x0 = initial_state(params, insulin_input=True)
    else:
        u, ub = inp["u"].to_numpy(), inp["ub"].to_numpy()
        inputs = build_inputs(n, u=u, ub=ub[:n], ac=inp["AC"].to_numpy(), ra=ra)
        x0 = initial_state(params, ub=ub[0])
    data = pd.read_csv(ORIGINAL_DIR / "data" / f"data_{study}.csv")
    return Case(name=study, params=params, x0=x0, inputs=inputs, info=info, data=data)


def validation_pred_cases(study, n_sets=None):
    """Los conjuntos de parámetros de params_T1D-V1_pred.csv (intervalos de predicción) para un estudio."""
    sets = load_original_table("T1D-V1_pred")
    if n_sets is not None:
        sets = sets[:n_sets]
    if study.startswith("RabasaLhoret"):
        mp = load_original_meals("RabasaLhoret_pred")
        meals = [([f], [t]) for f, t in zip(mp["f"], mp["tau_m"])]
    elif study.startswith("Dube"):
        mp = load_original_meals("Dube_pred")
        meals = [([f1, f2], [t1, t2]) for f1, f2, t1, t2 in zip(mp["f1"], mp["f2"], mp["tau_m1"], mp["tau_m2"])]
    else:
        meals = [([1.0], [40.0])] * len(sets)
    return [validation_case(study, params=p, meal_f=f, meal_tau=t) for p, (f, t) in zip(sets, meals)]


def patient_day_case(patient, day):
    """Replay de un niño del artículo (1-5), día 1 o 2, con sus parámetros personalizados."""
    tag = f"patient{patient}_day{day}"
    folder = ORIGINAL_DIR / "data_patients"
    data = pd.read_csv(folder / f"data_{tag}.csv")
    inp = pd.read_csv(folder / f"input_{tag}.csv")
    info = _info_dict(folder / f"info_{tag}.csv")
    mp = load_original_meals(tag)

    params = load_original(f"patient{patient}", Gb=info["Gb"], Ib=info["Ib"], BW=info["w"])
    meal = inp["meal"].to_numpy()
    ra = ra_from_meal_vector(meal, mp["f"].to_numpy(), mp["tau_m"].to_numpy())
    u, ub = inp["u"].to_numpy(), inp["ub"].to_numpy()
    n = len(meal) - 1
    inputs = build_inputs(n, u=u, ub=ub[:n], ac=inp["AC"].to_numpy(), ra=ra)
    G0 = float(data["Glc"].iloc[0])
    x0 = initial_state(params, ub=ub[0], G0=G0)
    info = dict(info, meal_f=mp["f"].tolist(), meal_tau=mp["tau_m"].tolist())
    return Case(name=tag, params=params, x0=x0, inputs=inputs, info=info, data=data)


def patient_day_raw(patient, day):
    """Datos crudos de un día de un niño: (data, input, info) como DataFrames/dict."""
    tag = f"patient{patient}_day{day}"
    folder = ORIGINAL_DIR / "data_patients"
    return (pd.read_csv(folder / f"data_{tag}.csv"), pd.read_csv(folder / f"input_{tag}.csv"),
            _info_dict(folder / f"info_{tag}.csv"))


def patient_day_data(patient, day):
    """Un día de un niño del artículo en el formato común :class:`~t1dsim.data.schema.DayData`.

    Cada minuto con ingesta es una comida y cada minuto con insulina rápida es un bolo, igual que
    en el código original. Las sesiones son los tramos con la marca ``PA = 1`` de los datos.
    """
    from .data.schema import DayData

    data, inp, info = patient_day_raw(patient, day)
    n = len(inp) - 1
    u, meal, pa = inp["u"].to_numpy(), inp["meal"].to_numpy(), inp["PA"].to_numpy()
    boluses = [(int(k), float(u[k]) / 1e6) for k in np.nonzero(u[:n])[0]]
    meals = [(int(k), float(meal[k]) / 1e3) for k in np.nonzero(meal[:n])[0]]
    sessions, start = [], None
    for k in range(n + 1):
        on = k < n and pa[k] > 0
        if on and start is None:
            start = k
        elif not on and start is not None:
            sessions.append((start, k, "aerobic"))
            start = None
    keep = data["time"].astype(int) <= n
    return DayData(name=f"patient{patient}_day{day}", n_minutes=n,
                   cgm_t=data["time"].astype(int).to_numpy()[keep], cgm=data["Glc"].to_numpy()[keep],
                   boluses=boluses, meals=meals, ub=inp["ub"].to_numpy()[:n], ac=inp["AC"].to_numpy()[:n],
                   weight=float(info["w"]), sessions=sessions, Ib=float(info["Ib"]),
                   info={"Gb_paper": float(info["Gb"]), "patient": patient, "day": day})


def fig4_scenarios():
    """Lista de (nombre, inicio, duración, AC, %VO2máx) de la Fig. 4, en el orden de reference/outputs/fig4."""
    scenarios = [("rest", None, 0, 0.0, 0)]
    for start in FIG4_STARTS:
        for duration in FIG4_DURATIONS:
            for pct, ac in FIG4_INTENSITIES.items():
                if pct == 90 and duration != 30:
                    continue
                scenarios.append((f"pa{start:04d}_dur{duration:03d}_vo2{pct:02d}", start, duration, ac, pct))
    return scenarios


def fig4_params():
    """Paciente estándar de la Fig. 4: Gb = 120 mg/dL, Ib = 12 μU/mL, 70 kg."""
    return load_original("standard", Gb=120.0, Ib=12.0, BW=70.0)


def fig4_ac(start, duration, ac, n_minutes=FIG4_N_MINUTES):
    """Serie de AC por minuto de un escenario de la Fig. 4."""
    series = np.zeros(n_minutes)
    if start is not None:
        series[start:start + duration] = ac
    return series


def fig4_base_inputs(start, duration, ac):
    """Entradas de la Fig. 4 sin bolos (los bolos se deciden durante la simulación)."""
    params = fig4_params()
    meal = np.zeros(FIG4_N_MINUTES + 1)
    meal[list(FIG4_MEAL_MINUTES)] = np.array(FIG4_MEAL_GRAMS) * 1e3
    ra = ra_from_meal_vector(meal)  # f = 1, tau_m = 40 (valores por defecto del original)
    ub = ub_from_Ib(params["Ib"], params)
    return build_inputs(FIG4_N_MINUTES, ub=ub, ac=fig4_ac(start, duration, ac), ra=ra)


def load_reference_output(group, name):
    """Salida del código original guardada por reference/make_reference.py."""
    return pd.read_csv(OUTPUTS_DIR / group / f"{name}.csv")
