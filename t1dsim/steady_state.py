"""Condición inicial: el paciente en reposo, solo con su insulina basal.

En equilibrio todas las derivadas valen cero. Igualándolas a cero se obtiene (artículo y
código original):

* insulina subcutánea: x1 = ub/k1, x2 = ub/(k2 + k3);
* insulina plasmática: I = Ib;
* acción de la insulina: X = Xb = (p3/p2)·Ib;
* glucosa: Q1 = G0·Vg y Q2 = (p4/p5)·Q1, con G0 = Gb (o la primera lectura de CGM en los
  replays de pacientes, como hace el código original);
* estados de ejercicio en cero.

Ojo: Gb es un parámetro del paciente, no una consecuencia de la basal. El término
(p1 + Xb)·Qb del modelo es la producción de glucosa que hace que, con su basal habitual,
el paciente se quede en Gb.
"""

import numpy as np

from .layout import N_STATES, S
from .params import P, to_matrix


def ub_from_Ib(Ib, params):
    """Tasa basal [μU/min] que deja la insulina plasmática en ``Ib`` (compute_ub del original)."""
    p = params
    return Ib * (p["k2"] + p["k3"]) / p["k2"] * (p["k4"] * p["Vi"] * p["BW"])


def Ib_from_ub(ub, params):
    """Insulina plasmática de equilibrio [μU/mL] para una basal constante ``ub`` [μU/min]."""
    p = params
    return p["k2"] * ub / ((p["k2"] + p["k3"]) * p["k4"] * p["Vi"] * p["BW"])


def initial_states(params, n=None, ub=None, G0=None, insulin_input=False):
    """Estado inicial de equilibrio basal para ``N`` filas.

    Parámetros
    ----------
    params : dict, lista de dict o matriz
    ub : float o arreglo (N,), opcional
        Basal [μU/min] con que se inicializan x1 y x2. Si no se da, se calcula desde Ib.
    G0 : float o arreglo (N,), opcional
        Glucosa inicial [mg/dL]. Si no se da, se usa Gb.
    insulin_input : bool
        Modo «insulina medida» del original: x1 = x2 = I = 0 (la insulina entra como dato).
    """
    Pm = to_matrix(params, n=n)
    col = {name: Pm[:, i] for name, i in P.items()}
    n_rows = Pm.shape[0]

    if ub is None:
        ub = ub_from_Ib(col["Ib"], col)
    ub = np.broadcast_to(np.asarray(ub, dtype=float), (n_rows,))
    G0 = col["Gb"] if G0 is None else np.broadcast_to(np.asarray(G0, dtype=float), (n_rows,))

    x = np.zeros((n_rows, N_STATES))
    if not insulin_input:
        x[:, S["x1"]] = ub / col["k1"]
        x[:, S["x2"]] = ub / (col["k2"] + col["k3"])
        x[:, S["I"]] = col["Ib"]
    x[:, S["X"]] = col["p3"] / col["p2"] * col["Ib"]
    x[:, S["Q1"]] = G0 * col["Vg"]
    x[:, S["Q2"]] = col["p4"] / col["p5"] * x[:, S["Q1"]]
    x[:, S["Gcgm"]] = G0
    return x


def initial_state(params, ub=None, G0=None, insulin_input=False):
    """Estado inicial de una sola fila (vector de N_STATES)."""
    return initial_states(params, n=1, ub=ub, G0=G0, insulin_input=insulin_input)[0]
