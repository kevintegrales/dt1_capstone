"""Residuo anaeróbico: efecto empírico de intervalos y fuerza (Informe, Anexo A.1; Fase 7).

El modelo de Deichmann solo describe ejercicio aeróbico, y no hay un modelo fisiológico
validado de intervalos y fuerza en DT1. La parte aeróbica de la sesión ya entra por la FC.
Lo que el modelo no explica se representa con una forma simple ajustada a las sesiones del
paciente: un escalón de amplitud A durante la sesión que se apaga con escala T después,

    r_an(t) = A                        si t_ini ≤ t ≤ t_fin
            = A·exp(-(t - t_fin)/T)    si t > t_fin

Es un modelo de «caja gris»: mecanismo conocido (ecuaciones) + término empírico. El residuo
se suma a la glucosa que ve el sensor y a las métricas; no cambia la dinámica del modelo
(no cambia la captación de glucosa ni la acción de la insulina).
"""

from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import least_squares


def residual_shape(t, t_ini, t_fin, A, T):
    """Forma del residuo en los minutos ``t``."""
    t = np.asarray(t, dtype=float)
    out = np.zeros_like(t)
    during = (t >= t_ini) & (t <= t_fin)
    after = t > t_fin
    out[during] = A
    out[after] = A * np.exp(-(t[after] - t_fin) / T)
    return out


@dataclass
class AnaerobicFit:
    A: float          # mg/dL
    T: float          # min
    rmse_before: float
    rmse_after: float
    n_points: int


def fit_session(t, residual, t_ini, t_fin, bias_window=30.0, T_bounds=(5.0, 600.0), A_bounds=(-150.0, 150.0)):
    """Ajusta (A, T) a un residuo CGM − modelo de una sesión.

    ``t`` y ``residual`` son los puntos medidos (minutos y mg/dL). Antes de ajustar se resta
    el sesgo medio de los ``bias_window`` minutos previos al inicio (error que no se debe al
    ejercicio). Se usan los puntos desde ``t_ini`` hasta 4 h después del fin.
    """
    t = np.asarray(t, dtype=float)
    r = np.asarray(residual, dtype=float)
    ok = np.isfinite(r)
    t, r = t[ok], r[ok]
    pre = (t >= t_ini - bias_window) & (t < t_ini)
    bias = float(np.mean(r[pre])) if pre.any() else 0.0
    use = (t >= t_ini) & (t <= t_fin + 240.0)
    t_use, r_use = t[use], r[use] - bias
    if len(t_use) < 3:
        raise ValueError("Muy pocos puntos para ajustar el residuo")

    def res(theta):
        return residual_shape(t_use, t_ini, t_fin, theta[0], theta[1]) - r_use

    A0 = float(np.clip(np.mean(r_use[t_use <= t_fin]) if (t_use <= t_fin).any() else 0.0, *A_bounds))
    sol = least_squares(res, x0=[A0, 60.0], bounds=([A_bounds[0], T_bounds[0]], [A_bounds[1], T_bounds[1]]))
    rmse_before = float(np.sqrt(np.mean(r_use ** 2)))
    rmse_after = float(np.sqrt(np.mean(sol.fun ** 2)))
    return AnaerobicFit(A=float(sol.x[0]), T=float(sol.x[1]), rmse_before=rmse_before, rmse_after=rmse_after,
                        n_points=len(t_use))


@dataclass
class AnaerobicLibrary:
    """Pares (A, T) ajustados, agrupados por tipo de sesión, para muestrear en el MPC y el RL."""

    pairs: dict = field(default_factory=lambda: defaultdict(list))

    def add(self, kind, fit):
        self.pairs[kind].append((fit.A, fit.T))

    def sample(self, kind, rng, n=1):
        """Muestrea pares completos (conserva la relación entre A y T). Sin datos: (0, 60)."""
        pairs = self.pairs.get(kind, [])
        if not pairs:
            return np.zeros(n), np.full(n, 60.0)
        idx = rng.integers(0, len(pairs), size=n)
        arr = np.array(pairs)[idx]
        return arr[:, 0], arr[:, 1]
