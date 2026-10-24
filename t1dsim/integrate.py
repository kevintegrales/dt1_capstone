"""Integradores: avanzar el estado en el tiempo usando las ecuaciones de :mod:`t1dsim.model`.

Hay dos métodos, que deben dar lo mismo (prueba R1):

* ``"rk4"`` (por defecto): Runge-Kutta de orden 4 con paso fijo (1 min). Es rápido y simula
  muchas filas a la vez, en paralelo. Es el que usarán el MPC y el RL (Informe, ajuste 4).
* ``"odeint"``: el mismo esquema del código original. Avanza minuto a minuto con
  ``scipy.integrate.odeint`` (paso adaptativo). Es lento y sirve de regla para medir.

En ambos, las entradas (insulina, basal, AC, aparición de glucosa, etc.) se mantienen
constantes dentro de cada minuto, igual que en el código original.
"""

from dataclasses import dataclass

import numpy as np
from scipy.integrate import odeint

from ._numba import njit, prange
from .config import VANILLA
from .layout import N_INPUTS, N_STATES, S, STATE_NAMES
from .model import rhs, rhs_row
from .params import P, to_matrix

# Estados que físicamente no pueden ser negativos. El recorte es solo una red de seguridad:
# si se activa con valores apreciables, indica inestabilidad numérica (se cuenta en clip_count).
_NONNEG = np.array([S[name] for name in ("x1", "x2", "I", "Q1", "Q2", "Y", "Z", "tPA", "PAint", "th")],
                   dtype=np.int64)
_Q1_IDX = S["Q1"]
_GCGM_IDX = S["Gcgm"]
_VG_IDX = P["Vg"]
_CLIP_TOL = 1e-9


@njit(cache=True, parallel=True)
def _rk4_kernel(x0, Pm, inputs, flags, n_sub, save_every, states_out, g_out, gcgm_out, x_final, clips):
    n_rows = x0.shape[0]
    n_minutes = inputs.shape[1]
    stride = 0 if inputs.shape[0] == 1 else 1  # 0: todas las filas comparten las entradas
    h = 1.0 / n_sub
    for i in prange(n_rows):
        x = x0[i].copy()
        p = Pm[i]
        k1 = np.empty(N_STATES)
        k2 = np.empty(N_STATES)
        k3 = np.empty(N_STATES)
        k4 = np.empty(N_STATES)
        tmp = np.empty(N_STATES)
        vg = p[_VG_IDX]
        states_out[i, 0, :] = x
        g_out[i, 0] = x[_Q1_IDX] / vg
        gcgm_out[i, 0] = x[_GCGM_IDX]
        row_in = i * stride
        for k in range(n_minutes):
            inp = inputs[row_in, k]
            for _ in range(n_sub):
                rhs_row(x, p, inp, flags, k1)
                for j in range(N_STATES):
                    tmp[j] = x[j] + 0.5 * h * k1[j]
                rhs_row(tmp, p, inp, flags, k2)
                for j in range(N_STATES):
                    tmp[j] = x[j] + 0.5 * h * k2[j]
                rhs_row(tmp, p, inp, flags, k3)
                for j in range(N_STATES):
                    tmp[j] = x[j] + h * k3[j]
                rhs_row(tmp, p, inp, flags, k4)
                for j in range(N_STATES):
                    x[j] += h / 6.0 * (k1[j] + 2.0 * k2[j] + 2.0 * k3[j] + k4[j])
            for j in _NONNEG:
                if x[j] < 0.0:
                    if x[j] < -_CLIP_TOL:
                        clips[i] += 1
                    x[j] = 0.0
            g_out[i, k + 1] = x[_Q1_IDX] / vg
            gcgm_out[i, k + 1] = x[_GCGM_IDX]
            if (k + 1) % save_every == 0:
                states_out[i, (k + 1) // save_every, :] = x
        x_final[i, :] = x


@dataclass
class SimResult:
    """Resultado de una simulación de ``N`` filas durante ``T`` minutos.

    ``G`` y ``Gcgm`` se guardan cada minuto (``T + 1`` valores, incluido el inicial);
    los estados completos, cada ``save_every`` minutos (tiempos en ``t_states``).
    """

    t_states: np.ndarray   # (n_save,) minutos
    states: np.ndarray     # (N, n_save, N_STATES)
    G: np.ndarray          # (N, T + 1) glucosa en plasma [mg/dL]
    Gcgm: np.ndarray       # (N, T + 1) glucosa intersticial (sensor sin ruido) [mg/dL]
    final: np.ndarray      # (N, N_STATES) estado al final
    clip_count: np.ndarray  # (N,) veces que se recortó un estado negativo apreciable

    def state(self, name):
        """Trayectoria de un estado por nombre, forma (N, n_save)."""
        return self.states[:, :, STATE_NAMES.index(name)]

    @property
    def G_min(self):
        """Glucosa mínima de cada fila (para marcar G < 40 mg/dL sin detener la simulación)."""
        return self.G.min(axis=1)

    def below(self, threshold=40.0):
        """Filas en que la glucosa bajó del umbral en algún minuto."""
        return self.G_min < threshold


def _prepare(x0, params, inputs):
    x0 = np.atleast_2d(np.asarray(x0, dtype=float))
    n = x0.shape[0]
    Pm = to_matrix(params, n=n)
    inputs = np.asarray(inputs, dtype=float)
    if inputs.ndim == 2:
        inputs = inputs[None]
    if inputs.shape[0] not in (1, n):
        raise ValueError(f"Las entradas tienen {inputs.shape[0]} filas; se esperaban 1 o {n}")
    if inputs.shape[2] != N_INPUTS:
        raise ValueError(f"Se esperaban {N_INPUTS} canales de entrada, llegaron {inputs.shape[2]}")
    if x0.shape[1] != N_STATES:
        raise ValueError(f"Se esperaban {N_STATES} estados, llegaron {x0.shape[1]}")
    return np.ascontiguousarray(x0), Pm, np.ascontiguousarray(inputs)


def simulate(x0, params, inputs, config=VANILLA, method="rk4", h=1.0, save_every=1):
    """Simula ``N`` filas a la vez.

    Parámetros
    ----------
    x0 : (N, N_STATES) o (N_STATES,)
        Estado inicial de cada fila.
    params : dict, lista de dict o matriz (N, N_PARAMS)
        Parámetros (un solo conjunto se repite en todas las filas).
    inputs : (N, T, N_INPUTS), (1, T, N_INPUTS) o (T, N_INPUTS)
        Entradas por minuto (ver :mod:`t1dsim.layout`). Con una sola fila, se comparte.
    config : ModelConfig
        Interruptores del mundo de prueba (todo apagado = modelo del artículo).
    method : "rk4" u "odeint"
    h : float
        Paso del RK4 en minutos (debe dividir a 1 minuto: 1, 0.5, 0.25...).
    save_every : int
        Cada cuántos minutos guardar el estado completo.
    """
    x0, Pm, inputs = _prepare(x0, params, inputs)
    n, n_minutes = x0.shape[0], inputs.shape[1]
    save_every = max(1, int(save_every))
    n_save = n_minutes // save_every + 1
    flags = config.as_array()

    states = np.zeros((n, n_save, N_STATES))
    G = np.zeros((n, n_minutes + 1))
    Gcgm = np.zeros((n, n_minutes + 1))
    final = np.zeros((n, N_STATES))
    clips = np.zeros(n, dtype=np.int64)

    if method == "rk4":
        n_sub = int(round(1.0 / h))
        if abs(n_sub * h - 1.0) > 1e-12:
            raise ValueError("h debe dividir a 1 minuto (1, 0.5, 0.25, ...)")
        _rk4_kernel(x0, Pm, inputs, flags, n_sub, save_every, states, G, Gcgm, final, clips)
    elif method == "odeint":
        _odeint_loop(x0, Pm, inputs, flags, save_every, states, G, Gcgm, final)
    else:
        raise ValueError(f"Método desconocido: {method}")

    t_states = np.arange(n_save) * save_every
    return SimResult(t_states=t_states, states=states, G=G, Gcgm=Gcgm, final=final, clip_count=clips)


def _odeint_loop(x0, Pm, inputs, flags, save_every, states, G, Gcgm, final):
    """Integrador de referencia: igual que el código original, odeint minuto a minuto."""
    n, n_minutes = x0.shape[0], inputs.shape[1]
    shared = inputs.shape[0] == 1
    for i in range(n):
        y = x0[i].copy()
        p = Pm[i]
        vg = p[_VG_IDX]
        states[i, 0] = y
        G[i, 0] = y[_Q1_IDX] / vg
        Gcgm[i, 0] = y[_GCGM_IDX]
        row_inputs = inputs[0 if shared else i]
        for k in range(n_minutes):
            inp = np.ascontiguousarray(row_inputs[k])
            sol = odeint(lambda yy, _t: rhs(yy, p, inp, flags), y, [0.0, 1.0])
            y = sol[1]
            G[i, k + 1] = y[_Q1_IDX] / vg
            Gcgm[i, k + 1] = y[_GCGM_IDX]
            if (k + 1) % save_every == 0:
                states[i, (k + 1) // save_every] = y
        final[i] = y
