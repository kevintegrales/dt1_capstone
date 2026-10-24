"""Insulina activa (IOB) y carbohidratos activos (COB), calculados solo con lo registrado.

La política del RL y la calculadora de bolo no ven el estado interno del modelo, pero sí
pueden calcular estas dos cantidades a partir de lo que el paciente registró:

* **IOB**: insulina rápida que todavía no ha llegado a la sangre. Se usa la misma cinética
  subcutánea del modelo (compartimentos x1 → x2, ec. 10), alimentada solo con los bolos
  informados. Como esos compartimentos son lineales, tiene fórmula cerrada: tras un bolo de
  d U a los s minutos queda d·r(s), con

      r(s) = e^(-k1·s) + k1/(k12 - k1)·(e^(-k1·s) - e^(-k12·s)),   k12 = k2 + k3.

* **COB**: carbohidratos que todavía no aparecen en la sangre, del submodelo de absorción
  (ec. 11): de una comida de D gramos a los s minutos queda f·D·(1 + s/τm)·e^(-s/τm).
  Se usan los gramos informados y valores de referencia de f y τm (los del código original:
  f = 1, τm = 40 min), nunca los verdaderos.
"""

import numpy as np

from .params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU


def insulin_remaining_fraction(s, k1, k2, k3):
    """Fracción de un bolo que sigue en x1 + x2 a los ``s`` minutos (1 en s = 0)."""
    s = np.asarray(s, dtype=float)
    k12 = k2 + k3
    e1 = np.exp(-k1 * s)
    e12 = np.exp(-k12 * s)
    frac = e1 + k1 / (k12 - k1) * (e1 - e12)
    return np.where(s >= 0, frac, 0.0)


def iob_from_boluses(t_now, boluses, params):
    """IOB [U] en el minuto ``t_now`` a partir de una lista de bolos ``(minuto, U)``."""
    if not boluses:
        return 0.0
    times, units = np.array(boluses, dtype=float).T
    s = t_now - times
    frac = insulin_remaining_fraction(s, params["k1"], params["k2"], params["k3"])
    return float(np.sum(units * np.where(s >= 0, frac, 0.0)))


def iob_curve(n_minutes, boluses, params):
    """IOB [U] en cada minuto 0 … n_minutes - 1."""
    t = np.arange(n_minutes)
    out = np.zeros(n_minutes)
    for tb, units in boluses:
        s = t - tb
        out += units * np.where(s >= 0, insulin_remaining_fraction(np.maximum(s, 0), params["k1"],
                                                                   params["k2"], params["k3"]), 0.0)
    return out


def carbs_remaining_fraction(s, tau_m=DEFAULT_MEAL_TAU):
    """Fracción de una comida que aún no aparece en la sangre a los ``s`` minutos (curva gamma)."""
    s = np.asarray(s, dtype=float)
    return np.where(s >= 0, (1.0 + s / tau_m) * np.exp(-s / tau_m), 0.0)


def cob_from_meals(t_now, meals, f=DEFAULT_MEAL_F, tau_m=DEFAULT_MEAL_TAU):
    """COB [g] en el minuto ``t_now`` a partir de una lista de comidas ``(minuto, gramos)``."""
    if not meals:
        return 0.0
    times, grams = np.array(meals, dtype=float).T
    return float(np.sum(f * grams * carbs_remaining_fraction(t_now - times, tau_m)))
