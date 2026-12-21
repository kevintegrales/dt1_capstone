"""Predictores de referencia, sin modelo fisiológico (para saber si el gemelo aporta algo).

Un modelo que conoce las comidas y la insulina debería ganarles. Si no les gana, el modelo
está agregando subidas y bajadas que no ocurren (ver resultados/gemelo_datos_reales/resultados_plataforma.md).

Día siguiente completo (sin mirar su CGM):

* :func:`flat_line`: la media del CGM de los días previos, igual todo el día.
* :func:`linear_reference`: regresión lineal (ridge) de la glucosa sobre las comidas y la
  insulina registradas (respuestas con varias constantes de tiempo) más la hora del día,
  entrenada con los días previos. Es flexible y no supone fisiología: su error es una cota
  empírica de lo que se puede predecir con esos registros.

Desde la lectura actual (horizonte H):

* :func:`persistence`: la glucosa se queda igual.
* :func:`damped_trend`: la tendencia de las últimas lecturas, que se apaga con el tiempo.
"""

import numpy as np

RESPONSE_TAUS = (30.0, 60.0, 120.0, 240.0)  # min


def flat_line(prev_days, day):
    """Glucosa de ``day`` (en sus lecturas) predicha como la media del CGM de ``prev_days``."""
    level = float(np.mean(np.concatenate([d.cgm for d in prev_days])))
    return np.full(len(day.cgm), level)


def _responses(n_minutes, events, taus=RESPONSE_TAUS):
    """Respuesta de cada evento (minuto, cantidad) con forma s/τ·e^(−s/τ), una columna por τ."""
    t = np.arange(n_minutes, dtype=float)
    cols = []
    for tau in taus:
        x = np.zeros(n_minutes)
        for te, amount in events:
            s = t - te
            m = s >= 0
            x[m] += amount * (s[m] / tau) * np.exp(-s[m] / tau)
        cols.append(x)
    return np.array(cols).T


def linear_features(day, prev_day=None):
    """Variables de la regresión en las lecturas de ``day``: comidas e insulina (incluido el día previo) y hora."""
    shift = prev_day.n_minutes if prev_day is not None else 0
    meals = list(day.meals) + ([(t - shift, g) for t, g in prev_day.meals] if prev_day is not None else [])
    boluses = list(day.boluses) + ([(t - shift, u) for t, u in prev_day.boluses] if prev_day is not None else [])
    angle = (day.tod0 + np.arange(day.n_minutes)) / 1440.0 * 2 * np.pi
    clock = np.c_[np.ones(day.n_minutes), np.sin(angle), np.cos(angle), np.sin(2 * angle), np.cos(2 * angle)]
    X = np.hstack([_responses(day.n_minutes, meals), _responses(day.n_minutes, boluses), clock])
    return X[np.asarray(day.cgm_t, dtype=int)]


def linear_reference(train, day, prev_day=None, ridge=1e-3):
    """Ajusta la regresión con ``train`` [(día, día previo o None)] y predice ``day`` en sus lecturas.

    El castigo ``ridge`` (por lectura) se aplica solo a las respuestas a comidas e insulina.
    """
    X = np.vstack([linear_features(d, p) for d, p in train])
    y = np.concatenate([d.cgm for d, _ in train])
    penalty = np.full(X.shape[1], ridge * len(y))
    penalty[-5:] = 0.0  # la hora del día y el nivel no se castigan
    beta = np.linalg.solve(X.T @ X + np.diag(penalty), X.T @ y)
    return linear_features(day, prev_day) @ beta


def _origins(day, every, first_horizon):
    cgm_at = dict(zip(np.asarray(day.cgm_t, dtype=int), np.asarray(day.cgm, dtype=float)))
    origins, last = [], -np.inf
    for t0 in sorted(cgm_at):
        if t0 - last >= every and t0 + first_horizon <= day.n_minutes:
            origins.append(int(t0))
            last = t0
    return cgm_at, origins


def persistence(day, horizons=(30, 60, 120, 240), every=30):
    """{H: (predicho, observado)} con la glucosa igual a la lectura del origen."""
    return damped_trend(day, horizons, every, decay=None)


def damped_trend(day, horizons=(30, 60, 120, 240), every=30, lookback=15, decay=15.0):
    """{H: (predicho, observado)} con la pendiente de las últimas lecturas que se apaga (constante ``decay``).

    El cambio total predicho tiende a pendiente × ``decay``. Con ``decay=None``, persistencia.
    Los orígenes son los mismos que los de :func:`t1dsim.validation.horizon_forecast`.
    """
    cgm_at, origins = _origins(day, every, min(horizons))
    out = {h: ([], []) for h in horizons}
    for t0 in origins:
        slope = 0.0
        recent = [t for t in cgm_at if t0 - lookback <= t <= t0]
        if decay and len(recent) >= 2:
            slope = np.polyfit(np.array(recent, dtype=float), [cgm_at[t] for t in recent], 1)[0]
        for h in horizons:
            if t0 + h in cgm_at:
                change = slope * decay * (1 - np.exp(-h / decay)) if decay else 0.0
                out[h][0].append(cgm_at[t0] + change)
                out[h][1].append(cgm_at[t0 + h])
    return out
