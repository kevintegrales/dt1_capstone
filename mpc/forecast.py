"""Pronóstico desde la lectura actual con el estimador del MPC, sobre días de datos reales.

Es la misma prueba que :func:`t1dsim.validation.horizon_forecast` (Fase 6), con una sola
diferencia: el estado de partida de cada pronóstico lo da el estimador del MPC (UKF con la
perturbación d), en vez de escalar la glucosa del modelo a la lectura. Así se mide cuánto
mejora la predicción a 30–240 min, que es lo que usa el MPC al decidir.
"""

import numpy as np

from t1dsim.integrate import simulate
from t1dsim.layout import U
from t1dsim.metrics import mard, rmsd
from t1dsim.params import update
from t1dsim.steady_state import Ib_from_ub
from t1dsim.validation import HorizonForecast

from .config import EstimatorSettings
from .estimation import StateEstimator


def ukf_forecast(day, params, meal_f, meal_tau, settings=None, horizons=(30, 60, 120, 240), every=30, x0=None,
                 tau_d=60.0, config=None):
    """RMSD y MARD del pronóstico a cada horizonte, con orígenes cada ``every`` minutos (en lecturas reales).

    ``tau_d`` puede ser una lista: entonces devuelve un resultado por valor (un solo paso del filtro).
    ``config``: módulos del modelo del gemelo (por defecto, el del artículo).
    """
    taus = list(np.atleast_1d(tau_d))
    many = np.ndim(tau_d) > 0
    settings = settings or EstimatorSettings()
    Ib = day.Ib if day.Ib is not None else Ib_from_ub(float(np.mean(day.ub_series)), update(params, BW=day.weight))
    params = update(params, BW=day.weight, Ib=Ib)
    h_max = max(horizons)
    inputs = day.inputs(meal_f, meal_tau)
    est = StateEstimator(params, float(day.ub_series[0]), settings, tod0=day.tod0, G0=day.G0,
                         horizon=day.n_minutes + h_max + 1, **({"config": config} if config is not None else {}))
    sim = est.sim
    sim.timeline[0, :day.n_minutes] = inputs
    sim.timeline[0, day.n_minutes:] = inputs[-1]
    sim.timeline[0, day.n_minutes:, U["u"]] = 0.0
    if x0 is not None:
        sim.x[0] = x0

    cgm_t = np.asarray(day.cgm_t, dtype=int)
    cgm = np.asarray(day.cgm, dtype=float)
    at = dict(zip(cgm_t, cgm))
    origins, last = [], -np.inf
    for t0 in cgm_t:
        if t0 - last >= every and t0 + min(horizons) <= day.n_minutes:
            origins.append(int(t0))
            last = t0
    origin_set = set(origins)
    pairs = [{h: ([], []) for h in horizons} for _ in taus]
    decays = np.array([np.exp(-np.arange(h_max) / tau) if tau > 0 else np.ones(h_max) for tau in taus])
    for t, y in zip(cgm_t, cgm):
        est.update(int(t), y)
        if int(t) in origin_set:
            seg = np.repeat(sim.timeline[:, t:t + h_max], len(taus), axis=0)
            seg[:, :, U["d"]] = est.d * decays[:, :seg.shape[1]]
            fc = simulate(np.repeat(sim.x, len(taus), axis=0), sim.P, seg, est.config, save_every=h_max)
            for k in range(len(taus)):
                for h in horizons:
                    if t + h in at:
                        pairs[k][h][0].append(fc.Gcgm[k, h])
                        pairs[k][h][1].append(at[t + h])
    results = []
    for pk in pairs:
        out_r = {h: rmsd(*pk[h]) if pk[h][0] else float("nan") for h in horizons}
        out_m = {h: mard(*pk[h]) if pk[h][0] else float("nan") for h in horizons}
        out_n = {h: len(pk[h][0]) for h in horizons}
        result = HorizonForecast(tuple(horizons), out_r, out_m, out_n, np.array(origins), pk)
        result.resets = list(est.resets)
        results.append(result)
    return results if many else results[0]


def ukf_forecast_modes(day, params, meal_f, meal_tau, futures, settings=None, horizons=(30, 60, 120, 240), every=30,
                       x0=None, tau_d=60.0, config=None):
    """Pronóstico desde cada origen con distintos supuestos sobre lo que pasará después (barrido de ventanas).

    ``futures``: {nombre: función}. Cada función recibe el minuto del origen ``t`` y devuelve ``(ra, u)``, las series
    de aparición de glucosa [mg/min] y de bolos [μU/min] de los minutos ``t .. t + max(horizons) - 1`` que el
    pronóstico supone; ``None`` deja las registradas en el día (el pronóstico «conoce» las comidas y bolos futuros).

    El filtro siempre ve el día como se registró: solo cambia lo que se supone desde el origen en adelante.
    Devuelve {h: [fila]}; cada fila es un dict con ``t`` (origen), ``obs``, ``pers`` (persistencia) y una
    predicción por nombre de ``futures``.
    """
    settings = settings or EstimatorSettings()
    Ib = day.Ib if day.Ib is not None else Ib_from_ub(float(np.mean(day.ub_series)), update(params, BW=day.weight))
    params = update(params, BW=day.weight, Ib=Ib)
    h_max = max(horizons)
    inputs = day.inputs(meal_f, meal_tau)
    est = StateEstimator(params, float(day.ub_series[0]), settings, tod0=day.tod0, G0=day.G0,
                         horizon=day.n_minutes + h_max + 1, **({"config": config} if config is not None else {}))
    sim = est.sim
    sim.timeline[0, :day.n_minutes] = inputs
    sim.timeline[0, day.n_minutes:] = inputs[-1]
    sim.timeline[0, day.n_minutes:, U["u"]] = 0.0
    if x0 is not None:
        sim.x[0] = x0

    cgm_t = np.asarray(day.cgm_t, dtype=int)
    cgm = np.asarray(day.cgm, dtype=float)
    at = dict(zip(cgm_t, cgm))
    origins, last = set(), -np.inf
    for t0 in cgm_t:
        if t0 - last >= every and t0 + min(horizons) <= day.n_minutes:
            origins.add(int(t0))
            last = t0
    names = list(futures)
    decay = np.exp(-np.arange(h_max) / tau_d) if tau_d > 0 else np.ones(h_max)
    rows = {h: [] for h in horizons}
    for t, y in zip(cgm_t, cgm):
        t = int(t)
        est.update(t, y)
        if t not in origins or not any(t + h in at for h in horizons):
            continue
        seg = np.repeat(sim.timeline[:, t:t + h_max], len(names), axis=0)
        n = seg.shape[1]
        seg[:, :, U["d"]] = est.d * decay[:n]
        for k, name in enumerate(names):
            future = futures[name](t) if futures[name] is not None else None
            if future is not None:
                seg[k, :, U["Ra"]] = np.asarray(future[0], dtype=float)[:n]
                seg[k, :, U["u"]] = np.asarray(future[1], dtype=float)[:n]
        fc = simulate(np.repeat(sim.x, len(names), axis=0), sim.P, seg, est.config, save_every=h_max)
        for h in horizons:
            if t + h in at:
                rows[h].append({"t": t, "obs": float(at[t + h]), "pers": float(y),
                                **{name: float(fc.Gcgm[k, h]) for k, name in enumerate(names)}})
    return rows
