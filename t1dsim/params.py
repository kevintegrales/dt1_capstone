"""Parámetros del modelo: nombres, unidades, valores por defecto y carga de los archivos oficiales.

Un conjunto de parámetros es un diccionario ``{nombre: valor}``. Para simular muchos casos
a la vez se convierte en una matriz de ``N`` filas con :func:`to_matrix` (una fila por
paciente o escenario).

Los valores por defecto son los del «paciente estándar» del código oficial
(``params_standard.csv`` + ``params_insulin.csv``, commit 6bc0a4f), con
``Gb = 120`` mg/dL, ``Ib = 12`` μU/mL y ``BW = 70`` kg, como en la Fig. 4 del artículo.
"""

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data" / "original"

# (nombre, valor por defecto, unidad, descripción)
PARAM_SPECS = [
    # Núcleo glucosa-insulina (modelo de dos compartimentos de Cobelli)
    ("p1", 0.0126, "1/min", "efectividad de la glucosa"),
    ("p2", 0.0228, "1/min", "velocidad de la acción de la insulina"),
    ("p3", 2.78e-05, "mL/(μU·min²)", "ganancia de la acción de la insulina (sensibilidad = p3/p2)"),
    ("p4", 0.058, "1/min", "paso de glucosa del plasma al compartimento remoto"),
    ("p5", 0.0885, "1/min", "retorno de glucosa desde el compartimento remoto"),
    ("Vg", 1.289, "dL/kg", "volumen de distribución de la glucosa"),
    # Ejercicio
    ("tau_AC", 5.0, "min", "retardo del filtro de intensidad Y"),
    ("b", 3.64e-06, "1/count", "aumento de sensibilidad a la insulina por ejercicio"),
    ("tau_Z", 600.0, "min", "tiempo de retorno de la sensibilidad a su nivel basal"),
    ("alpha", 0.27, "-", "fracción del término dependiente de insulina atribuida a la producción"),
    ("q1", 6.46e-07, "1/(count·min)", "subida de la captación independiente de insulina"),
    ("q2", 0.0617, "1/min", "decaimiento de la captación independiente de insulina"),
    ("q3l", 4.46e-07, "1/(count·min)", "subida de la producción, intensidad moderada"),
    ("q4l", 0.0705, "1/min", "decaimiento de la producción, intensidad moderada"),
    ("q3h", 1.17e-06, "1/(count·min)", "subida de la producción, alta intensidad"),
    ("q4h", 0.0705, "1/min", "decaimiento de la producción, alta intensidad"),
    ("q5", 0.03, "1/min", "retardo de la salida del régimen de alta intensidad"),
    ("beta", 0.76, "-", "fracción de la producción atribuida a glucogenólisis"),
    ("q6", 0.1, "1/min", "velocidad de la caída por depleción de glucógeno"),
    ("adepl", 0.0108, "min²/count", "pendiente del tiempo hasta la depleción"),
    ("bdepl", 180.6, "min", "tiempo hasta la depleción a intensidad nula"),
    ("aY", 1500.0, "counts/min", "umbral de intensidad para considerar ejercicio"),
    ("aAC", 1000.0, "counts/min", "umbral de AC para contar la sesión"),
    ("ah", 5600.0, "counts/min", "umbral de alta intensidad"),
    ("n1", 20.0, "-", "pendiente de las transiciones lentas (funciones de Hill)"),
    ("n2", 100.0, "-", "pendiente de las transiciones rápidas (funciones de Hill)"),
    ("tp", 2.0, "min", "tiempo en alta intensidad para cambiar de régimen"),
    # Cinética de la insulina subcutánea (aspart)
    ("k1", 0.0085, "1/min", "paso de insulina x1 -> x2"),
    ("k2", 0.011, "1/min", "paso de insulina x2 -> plasma"),
    ("k3", 0.0247, "1/min", "degradación local de insulina en x2"),
    ("k4", 0.0357, "1/min", "eliminación de la insulina plasmática"),
    ("Vi", 104.0, "mL/kg", "volumen de distribución de la insulina"),
    # Paciente y día
    ("Gb", 120.0, "mg/dL", "glucosa basal"),
    ("Ib", 12.0, "μU/mL", "insulina plasmática basal"),
    ("BW", 70.0, "kg", "peso corporal"),
    # Sensor CGM (Fase 4)
    ("tau_s", 10.0, "min", "retardo plasma -> intersticio del sensor"),
    # Mundo de prueba (Fase 9): solo se usan si el interruptor correspondiente está activo
    ("glu_Gth", 80.0, "mg/dL", "umbral bajo el cual se activa la contrarregulación"),
    ("glu_k", 0.03, "mg/kg/min por mg/dL", "producción extra por cada mg/dL bajo el umbral"),
    ("glu_tau", 10.0, "min", "tiempo de respuesta de la contrarregulación"),
    ("circ_A", 0.2, "-", "amplitud de la variación intradiaria de la sensibilidad"),
    ("circ_phi", 1080.0, "min", "hora del día de máxima sensibilidad (mínima 12 h después)"),
    ("abs_kappa", 0.5, "-", "aumento relativo de k1 y k2 por ejercicio a intensidad de referencia"),
    ("abs_Yref", 4316.8, "counts/min", "intensidad de referencia (60 % VO2máx)"),
]

PARAM_NAMES = [s[0] for s in PARAM_SPECS]
P = {name: i for i, name in enumerate(PARAM_NAMES)}
N_PARAMS = len(PARAM_NAMES)
PARAM_UNITS = {s[0]: s[2] for s in PARAM_SPECS}
PARAM_DESCRIPTIONS = {s[0]: s[3] for s in PARAM_SPECS}

# Parámetros de comida por defecto del código original (compute_glucose_simulation).
DEFAULT_MEAL_F = 1.0
DEFAULT_MEAL_TAU = 40.0


def default_params(**overrides):
    """Paciente estándar del código oficial (o con los cambios indicados)."""
    params = {name: float(value) for name, value, _, _ in PARAM_SPECS}
    return update(params, **overrides)


def update(params, **overrides):
    """Copia de ``params`` con algunos valores cambiados (verifica que los nombres existan)."""
    unknown = set(overrides) - set(PARAM_NAMES)
    if unknown:
        raise KeyError(f"Parámetros desconocidos: {sorted(unknown)}")
    new = dict(params)
    new.update({k: float(v) for k, v in overrides.items()})
    return new


def to_matrix(params, n=None):
    """Convierte uno o varios conjuntos de parámetros en una matriz ``(N, N_PARAMS)``.

    ``params`` puede ser un diccionario, una lista de diccionarios o una matriz ya armada.
    Si se da ``n``, un único conjunto se repite ``n`` veces.
    """
    if isinstance(params, np.ndarray):
        mat = np.atleast_2d(np.asarray(params, dtype=float))
    elif isinstance(params, dict):
        mat = np.array([[float(params[name]) for name in PARAM_NAMES]])
    else:
        mat = np.array([[float(p[name]) for name in PARAM_NAMES] for p in params])
    if mat.shape[1] != N_PARAMS:
        raise ValueError(f"Se esperaban {N_PARAMS} columnas de parámetros, llegaron {mat.shape[1]}")
    if n is not None:
        if mat.shape[0] == 1:
            mat = np.repeat(mat, n, axis=0)
        elif mat.shape[0] != n:
            raise ValueError(f"Se pidieron {n} filas pero hay {mat.shape[0]} conjuntos")
    return np.ascontiguousarray(mat)


def from_row(row):
    """Fila de una matriz de parámetros -> diccionario."""
    return {name: float(row[i]) for i, name in enumerate(PARAM_NAMES)}


# ---------------------------------------------------------------------------
# Archivos oficiales
# ---------------------------------------------------------------------------

def _read_name_value(path):
    """Lee un archivo 'nombre;valor' sin encabezado (formato del código original)."""
    df = pd.read_csv(path, header=None, dtype={0: str}, delimiter=";")
    return {str(k).strip(): float(v) for k, v in zip(df[0], df[1])}


def load_original(name="standard", Gb=None, Ib=None, BW=None):
    """Carga un conjunto de parámetros del repositorio oficial.

    ``name`` es la parte variable del archivo ``params_<name>.csv``: ``standard``,
    ``T1D-V1``, ``T1D-V2``, ``T1D-V3``, ``healthy`` o ``patient1``…``patient5``.
    Se combina con la cinética de insulina (``params_insulin.csv``). ``Gb``, ``Ib`` y
    ``BW`` no están en esos archivos: si no se dan, quedan los del paciente estándar.
    """
    params = default_params()
    params.update(_read_name_value(DATA_DIR / f"params_{name}.csv"))
    params.update(_read_name_value(DATA_DIR / "params_insulin.csv"))
    extra = {k: v for k, v in (("Gb", Gb), ("Ib", Ib), ("BW", BW)) if v is not None}
    return update(params, **extra)


def load_original_table(name):
    """Carga un archivo con una fila por conjunto (``validation`` o ``T1D-V1_pred``) como lista de diccionarios."""
    df = pd.read_csv(DATA_DIR / f"params_{name}.csv", delimiter=";")
    insulin = _read_name_value(DATA_DIR / "params_insulin.csv")
    sets = []
    for _, row in df.iterrows():
        params = default_params()
        params.update({k: float(v) for k, v in row.items()})
        params.update(insulin)
        sets.append(params)
    return sets


def load_original_meals(name):
    """Parámetros de comida (f, tau_m) de ``meal_params/meal_params_<name>.csv``."""
    path = DATA_DIR / "meal_params" / f"meal_params_{name}.csv"
    with open(path, encoding="utf-8") as fh:
        delimiter = ";" if ";" in fh.readline() else ","
    return pd.read_csv(path, delimiter=delimiter)
