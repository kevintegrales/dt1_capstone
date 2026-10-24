"""Entradas del modelo: de eventos («me inyecté 4 U a las 13:05», «comí 60 g») a series por minuto.

El integrador necesita, en cada minuto, el valor de cada entrada (ver :mod:`t1dsim.layout`).
Las entradas se mantienen constantes dentro de cada minuto, como en el código original.

Convenciones (iguales al código original):

* Un bolo de ``d`` U en el minuto ``k`` es un pulso de ``d·10^6`` μU/min durante ese minuto.
* Una comida de ``D`` mg en el minuto ``k`` aporta, en el minuto ``k + s``,
  ``Ra = f·D·s·exp(-s/tau_m)/tau_m²`` mg/min (ec. 11). Las comidas se suman.
* Fuera de las sesiones de ejercicio, ``AC = 0``.
"""

from dataclasses import dataclass, field

import numpy as np

from .layout import N_INPUTS, U
from .params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU

MICRO = 1e6  # μU por U


@dataclass
class Bolus:
    """Bolo de insulina rápida (pinchazo de lápiz)."""

    t: int          # minuto
    units: float    # U


@dataclass
class Meal:
    """Comida o rescate de carbohidratos."""

    t: int                      # minuto
    grams: float                # g de carbohidratos
    f: float = DEFAULT_MEAL_F   # fracción absorbida (se personaliza)
    tau_m: float = DEFAULT_MEAL_TAU  # minuto de máxima aparición [min] (se personaliza)
    kind: str = "meal"          # "meal" o "rescue"


@dataclass
class ExerciseSession:
    """Sesión de ejercicio con intensidad en counts/min (constante o un perfil por minuto)."""

    t_start: int
    t_end: int
    ac: float | np.ndarray = 0.0
    kind: str = "aerobic"       # "aerobic", "intervals", "strength", "other"
    info: dict = field(default_factory=dict)


def round_to_pen(units, step=1.0):
    """Redondea una dosis a la escala del lápiz (1 o 0.5 U)."""
    return float(np.round(np.asarray(units) / step) * step)


def ub_from_daily_basal(units_per_day):
    """Basal de acción prolongada aproximada como tasa constante [μU/min] (Informe, ajuste 3)."""
    return units_per_day * MICRO / 1440.0


def empty_inputs(n_minutes, tod0=0.0):
    """Arreglo de entradas (n_minutes, N_INPUTS) en cero, sin insulina medida y con la hora del día."""
    inp = np.zeros((n_minutes, N_INPUTS))
    inp[:, U["I_in"]] = np.nan
    inp[:, U["tod"]] = (tod0 + np.arange(n_minutes)) % 1440.0
    return inp


def meal_ra(n_minutes, times, mg, f, tau_m, start=0):
    """Aparición de glucosa [mg/min] en los minutos ``start .. start + n_minutes - 1``.

    ``times`` [min], ``mg``, ``f`` y ``tau_m`` son arreglos con un valor por comida.
    """
    ra = np.zeros(n_minutes)
    minutes = start + np.arange(n_minutes)
    for t_m, d_m, f_m, tau in zip(np.atleast_1d(times), np.atleast_1d(mg),
                                  np.broadcast_to(f, np.shape(np.atleast_1d(times))),
                                  np.broadcast_to(tau_m, np.shape(np.atleast_1d(times)))):
        s = minutes - int(t_m)
        on = s >= 0
        ra[on] += f_m * d_m * s[on] * np.exp(-s[on] / tau) / tau ** 2
    return ra


def ra_from_meal_vector(meal, f=(DEFAULT_MEAL_F,), tau_m=(DEFAULT_MEAL_TAU,)):
    """Igual que ``compute_Ra`` del código original.

    ``meal`` es un vector por minuto con los mg ingeridos en cada minuto (puede tener varios
    minutos seguidos para una misma comida). ``f`` y ``tau_m`` traen un valor compartido o uno
    por cada minuto con ingesta, en orden.
    """
    meal = np.asarray(meal, dtype=float)
    t_meal = np.nonzero(meal)[0]
    f = np.atleast_1d(np.asarray(f, dtype=float))
    tau_m = np.atleast_1d(np.asarray(tau_m, dtype=float))
    if len(f) == 1:
        f = np.repeat(f, len(t_meal))
        tau_m = np.repeat(tau_m, len(t_meal))
    return meal_ra(len(meal), t_meal, meal[t_meal], f[:len(t_meal)], tau_m[:len(t_meal)])


def build_inputs(n_minutes, boluses=(), meals=(), sessions=(), ub=0.0, ac=None, u=None, ra=None,
                 d=None, ran=None, I_in=None, tod0=0.0):
    """Arma las entradas por minuto (n_minutes, N_INPUTS) de una fila.

    Se pueden combinar eventos (``boluses``, ``meals``, ``sessions``) y series ya hechas
    (``u``, ``ra``, ``ac``, ``d``, ``ran``, ``I_in``); las series se suman a los eventos.
    ``ub`` es un número (basal constante) o una serie por minuto.
    """
    inp = empty_inputs(n_minutes, tod0)
    inp[:, U["ub"]] = ub

    if u is not None:
        inp[:, U["u"]] += np.asarray(u, dtype=float)[:n_minutes]
    for bolus in boluses:
        if 0 <= bolus.t < n_minutes:
            inp[int(bolus.t), U["u"]] += bolus.units * MICRO

    if ra is not None:
        inp[:, U["Ra"]] += np.asarray(ra, dtype=float)[:n_minutes]
    if meals:
        inp[:, U["Ra"]] += meal_ra(n_minutes, [m.t for m in meals], [m.grams * 1e3 for m in meals],
                                   np.array([m.f for m in meals]), np.array([m.tau_m for m in meals]))

    if ac is not None:
        inp[:, U["AC"]] += np.asarray(ac, dtype=float)[:n_minutes]
    for sess in sessions:
        a, b = max(0, int(sess.t_start)), min(n_minutes, int(sess.t_end))
        if b > a:
            prof = np.broadcast_to(np.asarray(sess.ac, dtype=float), (int(sess.t_end) - int(sess.t_start),))
            inp[a:b, U["AC"]] += prof[a - int(sess.t_start):b - int(sess.t_start)]

    if d is not None:
        inp[:, U["d"]] = d
    if ran is not None:
        inp[:, U["ran"]] = ran
    if I_in is not None:
        inp[:, U["I_in"]] = I_in
    return inp
