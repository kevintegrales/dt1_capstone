"""Ecuaciones del modelo de Deichmann et al. (2023).

Este es el único lugar donde están escritas las ecuaciones. Se escriben para **una fila**
(un paciente o escenario) con números simples, lo más parecido posible al artículo. Los
integradores (:mod:`t1dsim.integrate`) llaman a :func:`rhs_row` para cada fila; numba
compila todo a código de máquina, así que recorrer miles de filas es rápido.

Referencias a ecuaciones = numeración del artículo. Diferencias deliberadas con el código
original, todas sin efecto en los resultados (ver pruebas V2-V4):

* Funciones de Hill escritas de forma estable (sin desbordes); dan lo mismo que
  ``(x/p)**n / (1 + (x/p)**n)`` del original para los exponentes pares que usa el modelo.
* ``q3/q4`` protegido cuando ``q4 = 0`` (en el original sería 0/0 si ``beta = 0``).
* Término de perturbación ``d`` en dQ1/dt, que vale 0 salvo que el MPC lo use.
* Estados extra ``Gcgm`` (sensor) y ``H`` (glucagón, solo mundo de prueba), que no
  alimentan de vuelta al modelo base.
"""

import math

import numpy as np

from ._numba import njit
from .layout import N_STATES, S, U
from .params import P

# Índices como constantes (numba los fija al compilar).
_X1, _X2, _I, _X, _Q1, _Q2 = S["x1"], S["x2"], S["I"], S["X"], S["Q1"], S["Q2"]
_Y, _Z, _RGU, _RGP, _TPA, _PAINT = S["Y"], S["Z"], S["rGU"], S["rGP"], S["tPA"], S["PAint"]
_RDEPL, _TH, _GCGM, _H = S["rdepl"], S["th"], S["Gcgm"], S["H"]

_IN_U, _IN_UB, _IN_AC, _IN_RA = U["u"], U["ub"], U["AC"], U["Ra"]
_IN_D, _IN_RAN, _IN_IIN, _IN_TOD = U["d"], U["ran"], U["I_in"], U["tod"]

_P1, _P2, _P3, _P4, _P5, _VG = P["p1"], P["p2"], P["p3"], P["p4"], P["p5"], P["Vg"]
_TAU_AC, _B, _TAU_Z, _ALPHA = P["tau_AC"], P["b"], P["tau_Z"], P["alpha"]
_Q1P, _Q2P, _Q3L, _Q4L, _Q3H, _Q4H, _Q5 = P["q1"], P["q2"], P["q3l"], P["q4l"], P["q3h"], P["q4h"], P["q5"]
_BETA, _Q6, _ADEPL, _BDEPL = P["beta"], P["q6"], P["adepl"], P["bdepl"]
_AY, _AAC, _AH, _N1, _N2, _TP = P["aY"], P["aAC"], P["ah"], P["n1"], P["n2"], P["tp"]
_K1, _K2, _K3, _K4, _VI = P["k1"], P["k2"], P["k3"], P["k4"], P["Vi"]
_GB, _IB, _BW, _TAU_S = P["Gb"], P["Ib"], P["BW"], P["tau_s"]
_GLU_GTH, _GLU_K, _GLU_TAU = P["glu_Gth"], P["glu_k"], P["glu_tau"]
_CIRC_A, _CIRC_PHI = P["circ_A"], P["circ_phi"]
_ABS_KAPPA, _ABS_YREF = P["abs_kappa"], P["abs_Yref"]

# Posiciones de los interruptores en ModelConfig.as_array()
_FLAG_GLUCAGON, _FLAG_CIRCADIAN, _FLAG_ABSORPTION = 0, 1, 2


@njit(cache=True)
def hill(x, p, n):
    """Función de transferencia (ec. 4): f(x; p, n) = (x/p)^n / (1 + (x/p)^n).

    Es un «interruptor suave» entre 0 y 1 que vale 1/2 en x = p; con n grande es casi un
    escalón. Se calcula como 1 / (1 + exp(-n·ln|x/p|)) para evitar desbordes.
    """
    if p == 0.0:
        return 0.0
    r = abs(x / p)
    if r == 0.0:
        return 0.0
    z = -n * math.log(r)
    if z > 700.0:
        return 0.0
    if z < -700.0:
        return 1.0
    return 1.0 / (1.0 + math.exp(z))


@njit(cache=True)
def rhs_row(x, p, inp, flags, dx):
    """Derivadas de los estados para una fila. Escribe el resultado en ``dx``.

    x: estados (N_STATES,), p: parámetros (N_PARAMS,), inp: entradas del minuto (N_INPUTS,),
    flags: interruptores de ModelConfig (3,).
    """
    # --- estados
    x1, x2, I, X = x[_X1], x[_X2], x[_I], x[_X]
    Q1, Q2 = x[_Q1], x[_Q2]
    Y, Z, rGU, rGP = x[_Y], x[_Z], x[_RGU], x[_RGP]
    tPA, PAint, rdepl, th = x[_TPA], x[_PAINT], x[_RDEPL], x[_TH]
    Gcgm, H = x[_GCGM], x[_H]

    # --- entradas del minuto
    u, ub, AC, Ra = inp[_IN_U], inp[_IN_UB], inp[_IN_AC], inp[_IN_RA]
    d, ran, I_in, tod = inp[_IN_D], inp[_IN_RAN], inp[_IN_IIN], inp[_IN_TOD]

    # --- parámetros
    p1, p2, p3, p4, p5, Vg = p[_P1], p[_P2], p[_P3], p[_P4], p[_P5], p[_VG]
    k1, k2, k3, k4, Vi = p[_K1], p[_K2], p[_K3], p[_K4], p[_VI]
    Gb, Ib, BW = p[_GB], p[_IB], p[_BW]
    n1, n2 = p[_N1], p[_N2]

    # --- valores basales
    Qb = Gb * Vg                 # glucosa basal en plasma [mg/kg]
    Xb = p3 / p2 * Ib            # acción basal de la insulina [1/min]

    # --- funciones de transferencia (interruptores suaves)
    fY = hill(Y, p[_AY], n1)     # ¿hay ejercicio? (sobre la intensidad filtrada)
    fAC = hill(AC, p[_AAC], n2)  # ¿la sesión está en curso? (sobre el AC del minuto)
    fHI = hill(AC, p[_AH], n2)   # ¿el minuto es de alta intensidad?
    fp = hill(th, p[_TP], n2)    # ¿se acumuló suficiente tiempo en alta intensidad?

    # Tiempo hasta la depleción de glucógeno (ec. 7); igual que el original cuando tPA = 0.
    if tPA != 0.0:
        t_depl = -p[_ADEPL] * PAint / tPA + p[_BDEPL]
    else:
        t_depl = p[_BDEPL]
    ft = hill(tPA, t_depl, n1)   # ¿la sesión ya duró más que t_depl?

    # Régimen moderado / alto para la producción de glucosa (ec. 9)
    q3 = (1.0 - fp) * p[_Q3L] + fp * p[_Q3H]
    q4 = (1.0 - fp) * p[_Q4L] + fp * p[_Q4H]
    ratio = q3 / q4 if q4 != 0.0 else 0.0

    # Máxima caída de producción tras la depleción (ec. 8), con r_GPb = (1 - alpha)(p1 + Xb)
    rm = p[_BETA] * (ratio * Y + (1.0 - p[_ALPHA]) * (p1 + Xb))

    # --- módulos del mundo de prueba (apagados por defecto)
    if flags[_FLAG_ABSORPTION] > 0.5:
        boost = 1.0 + p[_ABS_KAPPA] * fY * Y / p[_ABS_YREF]
        k1 = k1 * boost
        k2 = k2 * boost
    p3_now = p3
    if flags[_FLAG_CIRCADIAN] > 0.5:
        p3_now = p3 * (1.0 + p[_CIRC_A] * math.cos(2.0 * math.pi * (tod - p[_CIRC_PHI]) / 1440.0))

    # --- cinética de la insulina (ec. 10)
    if math.isnan(I_in):
        I_eff = I
        dx[_X1] = -k1 * x1 + u + ub
        dx[_X2] = k1 * x1 - (k2 + k3) * x2
        dx[_I] = k2 / (Vi * BW) * x2 - k4 * I
    else:
        # Modo «insulina medida» (dos estudios de validación): el subsistema queda quieto.
        I_eff = I_in
        dx[_X1] = 0.0
        dx[_X2] = 0.0
        dx[_I] = 0.0

    # --- núcleo glucosa-insulina con ejercicio (ec. 1)
    G = Q1 / Vg
    dx[_X] = -p2 * X + p3_now * I_eff
    dQ1 = (-(p1 + rGU - (rGP - rdepl) + (1.0 + Z) * X) * Q1
           - p4 * Q1 + p5 * Q2 + (p1 + Xb) * Qb + Ra / BW + d)
    if flags[_FLAG_GLUCAGON] > 0.5:
        dQ1 += H
    dx[_Q1] = dQ1
    dx[_Q2] = p4 * Q1 - p5 * Q2

    # --- intensidad y «memoria» de la sesión (ecs. 2 y 3)
    dx[_Y] = (AC - Y) / p[_TAU_AC]
    dx[_TPA] = fAC - (1.0 - fAC) * tPA
    dx[_PAINT] = fAC * AC - (1.0 - fAC) * PAint
    dx[_TH] = fHI - (1.0 - fHI) * p[_Q5] * th

    # --- efectos del ejercicio (ecs. 5, 6 y 8)
    dx[_Z] = p[_B] * fY * Y - (1.0 - fY) / p[_TAU_Z] * Z
    dx[_RGU] = p[_Q1P] * fY * Y - p[_Q2P] * rGU
    dx[_RGP] = q3 * fY * Y - q4 * rGP
    dx[_RDEPL] = p[_Q6] * (ft * rm - rdepl)

    # --- extensiones
    dx[_GCGM] = (G + ran - Gcgm) / p[_TAU_S]   # sensor: retardo de primer orden (Fase 4)
    if flags[_FLAG_GLUCAGON] > 0.5:
        dx[_H] = (p[_GLU_K] * max(0.0, p[_GLU_GTH] - G) - H) / p[_GLU_TAU]
    else:
        dx[_H] = 0.0


@njit(cache=True)
def rhs(x, p, inp, flags):
    """Versión que devuelve un arreglo nuevo (útil desde Python y para el integrador de referencia)."""
    dx = np.empty(N_STATES)
    rhs_row(x, p, inp, flags, dx)
    return dx
