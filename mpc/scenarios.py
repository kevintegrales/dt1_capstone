"""Escenarios del MPC (Propuesta secc. 7): qué puede salir distinto de lo previsto.

Cada escenario fija, para **todas** las acciones candidatas (números aleatorios comunes):

* el error de la estimación de carbohidratos por foto de cada comida (factor log-normal);
* la absorción de cada comida (f y τm log-normales alrededor de la referencia del paciente);
* la intensidad y la duración reales de cada sesión planificada;
* los parámetros p1, p3 y Gb dentro de su intervalo de confianza (``FitResult``) o, sin
  ajuste, con desviaciones relativas por defecto;
* el estado actual, muestreado de la covarianza del filtro de Kalman (con la perturbación d y
  la sensibilidad relativa s). Si el filtro estima s, la p3 de cada escenario es p3·s con s de
  su distribución posterior: lo aprendido del paciente reemplaza a la incertidumbre a priori;
* el residuo anaeróbico (A, T) de la biblioteca del paciente, si hay fuerza o intervalos.

El escenario 0 es el **nominal**: todo en su valor central.

Un :class:`PlanningProblem` describe la situación al decidir (lo arma el estimador de estado);
:func:`sample_scenarios` devuelve los arreglos listos para el rollout.
"""

from dataclasses import dataclass, field

import numpy as np

from t1dsim.anaerobic import residual_shape
from t1dsim.layout import S, U
from t1dsim.params import P, to_matrix

from .estimation import FILTER_STATES


@dataclass
class PlanningProblem:
    """La situación del paciente en el momento de decidir, vista por el gemelo."""

    t0: int                      # minuto actual
    horizon: int                 # minutos a simular
    x0: np.ndarray               # estado estimado (N_STATES,)
    cov: np.ndarray              # covarianza de (X, Q1, Q2, Gcgm, d, s)
    d0: float                    # perturbación estimada [mg/kg/min]
    params: dict                 # parámetros del gemelo (estimación puntual)
    base_inputs: np.ndarray      # (horizon, N_INPUTS): lo que el gemelo prevé con valores nominales
    s0: float = 1.0              # sensibilidad relativa estimada (multiplica a p3)
    meals: list = field(default_factory=list)      # (t, gramos, f, τm) en la ventana de memoria y futuras
    sessions: list = field(default_factory=list)   # PlannedSession que tocan el horizonte
    boluses: list = field(default_factory=list)    # (t, U) registrados (para la IOB de la política base)
    future_meals: list = field(default_factory=list)  # (t, gramos anunciados) para la política base
    fit: object = None           # FitResult (incertidumbre de p1, p3, Gb), si existe
    anaerobic: object = None     # AnaerobicLibrary, si existe
    tau_d: float = 60.0
    base_plan: object = None     # BasePlan: decisiones futuras de la política base


@dataclass
class ScenarioArrays:
    n: int
    params: np.ndarray           # (S, N_PARAMS)
    x0: np.ndarray               # (S, N_STATES)
    inputs: np.ndarray           # (S, H, N_INPUTS)


def gamma_ra(minutes_since, mg, f, tau):
    """Aparición de glucosa (ec. 11) vectorizada: arreglos que se difunden entre sí."""
    s = np.asarray(minutes_since, dtype=float)
    on = s >= 0
    s = np.where(on, s, 0.0)
    return np.where(on, f * mg * s * np.exp(-s / tau) / tau ** 2, 0.0)


def _lognormal(rng, sd, n):
    out = np.exp(rng.normal(0.0, sd, n)) if sd > 0 else np.ones(n)
    out[0] = 1.0
    return out


def sample_scenarios(problem, n, rng, settings, nominal_first=True):
    """``n`` escenarios para ``problem`` (el primero, nominal)."""
    H = problem.horizon
    t0 = problem.t0
    minutes = t0 + np.arange(H)

    # --- parámetros
    base = dict(problem.params)
    Pm = to_matrix(base, n=n).copy()
    if problem.fit is not None:
        draws = problem.fit.sample_params(rng, n)
        for name in ("p1", "p3", "Gb"):
            Pm[:, P[name]] = [d[name] for d in draws]
    else:
        for name, sd in settings.param_log_sd:
            Pm[:, P[name]] *= np.exp(rng.normal(0.0, sd, n))
        Pm[:, P["Gb"]] += rng.normal(0.0, settings.Gb_sd, n)
        Pm[:, P["Gb"]] = np.maximum(Pm[:, P["Gb"]], 60.0)
    if nominal_first:
        Pm[0] = to_matrix(base, n=1)[0]
    Pm[:, P["p3"]] *= problem.s0

    # --- estado actual
    x0 = np.repeat(problem.x0[None], n, axis=0)
    d0 = np.full(n, problem.d0)
    joint = settings.sample_state and problem.cov is not None
    if joint:  # estado, d y s juntos desde la posterior del filtro
        mean = np.r_[problem.x0[list(FILTER_STATES)], problem.d0, problem.s0][:len(problem.cov)]
        draws = rng.multivariate_normal(mean, problem.cov, size=n, method="svd")
        if nominal_first:
            draws[0] = mean
        x0[:, list(FILTER_STATES)] = draws[:, :4]
        d0 = draws[:, 4]
        if draws.shape[1] > 5:
            Pm[:, P["p3"]] = base["p3"] * np.clip(draws[:, 5], 0.3, 3.0)
    if not (joint and problem.cov.shape[0] > 5):
        # p3 muestreada a priori: X se reescala para seguir coherente con la insulina presente
        x0[:, S["X"]] *= Pm[:, P["p3"]] / (base["p3"] * problem.s0)
    x0[:, S["X"]] = np.maximum(x0[:, S["X"]], 0.0)
    for name in ("Q1", "Q2"):
        x0[:, S[name]] = np.maximum(x0[:, S[name]], 1.0)
    x0[:, S["Gcgm"]] = np.maximum(x0[:, S["Gcgm"]], 20.0)

    # --- entradas: se parte de lo nominal y se reemplazan comidas, ejercicio, d y residuo
    inputs = np.repeat(problem.base_inputs[None], n, axis=0).copy()
    for t_m, grams, f, tau in problem.meals:
        carb = _lognormal(rng, settings.carb_log_sd, n)
        fs = f * _lognormal(rng, settings.meal_f_log_sd, n)
        taus = tau * _lognormal(rng, settings.meal_tau_log_sd, n)
        s = minutes - t_m
        nominal = gamma_ra(s, grams * 1e3, f, tau)
        inputs[:, :, U["Ra"]] += gamma_ra(s[None], (grams * 1e3 * carb)[:, None], fs[:, None], taus[:, None]) \
            - nominal[None]
    for sess in problem.sessions:
        _perturb_session(inputs, sess, t0, H, n, rng, settings)
        if problem.anaerobic is not None and sess.kind in ("intervals", "strength"):
            A, T = problem.anaerobic.sample(sess.kind, rng, n)
            if nominal_first:
                A[0], T[0] = np.mean(A), np.mean(T)
            for i in range(n):
                inputs[i, :, U["ran"]] += residual_shape(minutes, sess.t_start, sess.t_end, A[i], T[i])
    decay = np.exp(-np.arange(H) / problem.tau_d) if problem.tau_d > 0 else np.ones(H)
    inputs[:, :, U["d"]] = d0[:, None] * decay[None]
    np.clip(inputs[:, :, U["Ra"]], 0.0, None, out=inputs[:, :, U["Ra"]])
    return ScenarioArrays(n=n, params=Pm, x0=x0, inputs=inputs)


def _perturb_session(inputs, sess, t0, H, n, rng, settings):
    """Cambia la intensidad y la duración real de la parte futura de una sesión."""
    a, b = int(sess.t_start), int(sess.t_end)
    if b <= t0 or a >= t0 + H:
        return
    profile = sess.profile()
    lo, hi = max(a, t0), min(b, t0 + H)
    inputs[:, lo - t0:hi - t0, U["AC"]] -= profile[lo - a:hi - a][None]  # quitar lo nominal
    inten = _lognormal(rng, settings.exercise_intensity_log_sd, n)
    dur = _lognormal(rng, settings.exercise_duration_log_sd, n)
    for i in range(n):
        new_len = max(1, int(round((b - a) * dur[i])))
        pos = np.linspace(0, len(profile) - 1, new_len)
        prof = np.interp(pos, np.arange(len(profile)), profile) * inten[i]
        start, end = max(a, t0), min(a + new_len, t0 + H)
        if end > start:
            inputs[i, start - t0:end - t0, U["AC"]] += prof[start - a:end - a]
