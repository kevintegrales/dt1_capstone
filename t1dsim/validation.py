"""Validación del gemelo: «ajustar un día, predecir el siguiente», por tipo de sesión (Fase 6).

Dos modos (corrección C6 del plan):

* ``"paper"`` (*replay*, como el artículo): el día d+1 usa p1 y p3 del día d, pero se
  reajustan Gb y las comidas con los datos del día d+1. Es comparable con la Tabla 1.
* ``"prediction"`` (lo que verá el MPC): todo queda fijo desde el día d. Las comidas del día
  d+1 usan valores de referencia: la mediana de las comidas ya ajustadas del paciente
  (decisión D9) o, con ``share_unknowns`` (decisión D11, recomendado), el f y el tau_m
  comunes ajustados en la ventana junto con un Gb común.

El re-ajuste cada 24 h es la ventana deslizante: ajustar d, predecir d+1, avanzar.

Por tipo de sesión (estratos): sin ejercicio, aeróbico bajo 80 % VO2máx, aeróbico sobre
80 %, intervalos y fuerza. El error se mide en ventanas desde 1 h antes hasta 6 h después
de cada sesión (días completos para «sin ejercicio»). Si un estrato tiene RMSD ≥ 25 mg/dL,
se marca para usar la regla conservadora (calculadora de bolo con reducciones de Riddell).
"""

from dataclasses import dataclass, field

import numpy as np

from .exercise_hr import vo2pct_to_ac
from .fit import FitSettings, fit_day, fit_days, meal_prior
from .integrate import simulate
from .metrics import mard, rmsd
from .params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, update
from .steady_state import Ib_from_ub, initial_states

STRATA = ("no_exercise", "aerobic_low", "aerobic_high", "intervals", "strength")
STRATUM_LABELS = {
    "no_exercise": "sin ejercicio",
    "aerobic_low": "aeróbico < 80 % VO2máx",
    "aerobic_high": "aeróbico ≥ 80 % VO2máx",
    "intervals": "intervalos",
    "strength": "fuerza",
}
RMSD_GOAL = 25.0   # mg/dL (artículo)
MARD_GOAL = 10.0   # %
AC_80 = float(vo2pct_to_ac(80.0))


@dataclass
class DayPrediction:
    """Glucosa del modelo para un día y su error frente al CGM."""

    day_name: str
    mode: str
    G: np.ndarray
    Gcgm: np.ndarray
    model_at_cgm: np.ndarray
    rmsd: float
    mard: float
    x_end: np.ndarray = None
    params: dict = None
    meal_f: np.ndarray = None
    meal_tau: np.ndarray = None


def predict_day(day, params, meal_f, meal_tau, x0=None, use_sensor_delay=True, mode="prediction"):
    """Simula un día con parámetros dados. Sin ``x0``, parte del equilibrio con G0 = primera lectura."""
    Ib = day.Ib if day.Ib is not None else Ib_from_ub(float(np.mean(day.ub_series)), update(params, BW=day.weight))
    params = update(params, BW=day.weight, Ib=Ib)
    if x0 is None:
        x0 = initial_states(params, n=1, ub=float(day.ub_series[0]), G0=day.G0)
    res = simulate(np.atleast_2d(x0), params, day.inputs(meal_f, meal_tau))
    trace = res.Gcgm[0] if use_sensor_delay else res.G[0]
    at_cgm = trace[np.asarray(day.cgm_t, dtype=int)]
    return DayPrediction(day_name=day.name, mode=mode, G=res.G[0], Gcgm=res.Gcgm[0], model_at_cgm=at_cgm,
                         rmsd=rmsd(at_cgm, day.cgm), mard=mard(at_cgm, day.cgm), x_end=res.final[0], params=params,
                         meal_f=np.broadcast_to(meal_f, (len(day.meals),)), meal_tau=np.broadcast_to(meal_tau, (len(day.meals),)))


@dataclass
class NextDayResult:
    fit: object                 # FitResult del día de ajuste
    prediction: DayPrediction   # día siguiente
    paper_fit: object = None    # FitResult del día siguiente en modo artículo


def fit_and_predict(day_fit, day_next, base_params, settings=FitSettings(), mode="prediction",
                    consecutive=False, prior_fits=(), warmup=None):
    """Ajusta ``day_fit`` y predice ``day_next`` en el modo pedido.

    ``consecutive``: si los días son seguidos, el día siguiente parte del estado final del
    ajuste (incluye insulina activa y efecto del ejercicio); si no, del equilibrio con su
    primera lectura (como el artículo).
    """
    fit = fit_day(day_fit, base_params, settings, warmup=warmup)
    if mode == "paper":
        paper_settings = FitSettings(**{**settings.__dict__, "fit_p1": False, "fit_p3": False})
        warm = (day_fit, fit.meal_f, fit.meal_tau) if consecutive else None
        paper = fit_day(day_next, fit.params, paper_settings, warmup=warm)
        pred = DayPrediction(day_name=day_next.name, mode="paper", G=paper.G, Gcgm=paper.Gcgm,
                             model_at_cgm=paper.residuals + day_next.cgm, rmsd=paper.rmsd, mard=paper.mard,
                             x_end=paper.x_end, params=paper.params, meal_f=paper.meal_f, meal_tau=paper.meal_tau)
        return NextDayResult(fit=fit, prediction=pred, paper_fit=paper)
    f_ref, tau_ref = meal_prior(list(prior_fits) + [fit])
    x0 = fit.x_end if consecutive else None
    pred = predict_day(day_next, fit.params, f_ref, tau_ref, x0=x0, use_sensor_delay=settings.use_sensor_delay)
    return NextDayResult(fit=fit, prediction=pred)


def rolling_validation(days, base_params, settings=FitSettings(), mode="prediction", consecutive=True,
                       use_warmup=True, window_days=1, share_unknowns=False, n_jobs=1):
    """Re-ajuste cada 24 h: para cada día d+1, ajusta con los días anteriores y lo predice.

    Solo se usan días válidos. Con ``window_days = 1`` se ajusta solo el día d (como el
    artículo); con más días, p1 y p3 se ajustan en común con los últimos ``window_days`` días
    (:func:`~t1dsim.fit.fit_days`), lo que los determina mejor.

    ``share_unknowns`` (solo modo predicción, decisión D11): en la ventana, todas las comidas
    comparten f y tau_m, y todos los días comparten Gb; el día predicho usa esos mismos valores.
    Se ajusta igual que se predice. Cada día se ajusta por separado, así que se puede repartir
    en ``n_jobs`` procesos.
    """
    if share_unknowns:
        if mode != "prediction":
            raise ValueError("share_unknowns solo tiene sentido en modo predicción")
        jobs = [(days, d, base_params, settings, window_days, consecutive)
                for d in range(len(days) - 1) if days[d].valid and days[d + 1].valid]
        if n_jobs > 1 and len(jobs) > 1:
            import multiprocessing
            from concurrent.futures import ProcessPoolExecutor
            # «spawn» y no «fork»: numba usa hilos (OpenMP) y copiar el proceso con fork no es seguro.
            with ProcessPoolExecutor(max_workers=n_jobs, mp_context=multiprocessing.get_context("spawn")) as pool:
                return list(pool.map(_shared_window_job, jobs))
        return [_shared_window_job(job) for job in jobs]

    results, previous_fits = [], []
    for d in range(len(days) - 1):
        day_fit, day_next = days[d], days[d + 1]
        if not (day_fit.valid and day_next.valid):
            continue
        if window_days > 1 and mode == "prediction":
            window = [day for day in days[max(0, d - window_days + 1):d + 1] if day.valid]
            multi = fit_days(window, base_params, settings)
            fit = multi.days[-1]
            f_ref, tau_ref = meal_prior(previous_fits + multi.days)
            pred = predict_day(day_next, fit.params, f_ref, tau_ref, x0=fit.x_end if consecutive else None,
                               use_sensor_delay=settings.use_sensor_delay)
            out = NextDayResult(fit=fit, prediction=pred)
        else:
            warm = None
            if use_warmup and consecutive and d > 0 and previous_fits and days[d - 1].valid:
                prev = previous_fits[-1]
                warm = (days[d - 1], prev.meal_f, prev.meal_tau)
            out = fit_and_predict(day_fit, day_next, base_params, settings, mode, consecutive, previous_fits, warm)
        results.append(out)
        previous_fits.append(out.fit)
    return results


def _shared_window_job(job):
    """Ajusta la ventana que termina en el día d con comidas y Gb comunes, y predice d+1."""
    days, d, base_params, settings, window_days, consecutive = job
    window = [day for day in days[max(0, d - window_days + 1):d + 1] if day.valid]
    multi = fit_days(window, base_params, settings, share_meals=True, share_Gb=True)
    fit = multi.days[-1]
    f_ref = multi.shared("f", DEFAULT_MEAL_F)
    tau_ref = multi.shared("tau", DEFAULT_MEAL_TAU)
    pred = predict_day(days[d + 1], fit.params, f_ref, tau_ref, x0=fit.x_end if consecutive else None,
                       use_sensor_delay=settings.use_sensor_delay)
    return NextDayResult(fit=fit, prediction=pred)


# ------------------------------------------------------------------ pronóstico a horizonte
@dataclass
class HorizonForecast:
    """Error de pronóstico a varios horizontes, partiendo cada vez de la lectura de CGM del momento."""

    horizons: tuple
    rmsd: dict
    mard: dict
    n: dict
    origins: np.ndarray
    pairs: dict = None   # {H: (predicho, observado)}, para juntar varios días


def horizon_forecast(day, params, meal_f, meal_tau, horizons=(30, 60, 120, 240), every=30, x0=None,
                     use_sensor_delay=True, trend_lookback=15, trend_decay=30.0):
    """Cómo usaría el gemelo el MPC: en cada decisión, corregir la glucosa con el CGM y predecir H minutos.

    Cada ``every`` minutos (origen t0 con lectura de CGM) se toma el estado del modelo y se
    corrige con el CGM, como haría (de forma simple) el filtro de Kalman del MPC:

    * **Nivel:** se escalan Q1 y Q2 para que la glucosa intersticial del modelo coincida con
      la lectura.
    * **Tendencia** (decisión D11): la pendiente del error (CGM − modelo) en las lecturas de los
      últimos ``trend_lookback`` minutos entra como perturbación d(t) que decae con constante
      de tiempo ``trend_decay`` minutos. Es una estimación en línea de lo que el modelo no
      explica (comidas mal registradas, cambios de Gb). Con ``trend_decay=None`` solo se corrige
      el nivel.

    Desde ahí se simula con las entradas registradas y se mide el error a cada horizonte. Las
    comidas usan ``meal_f`` y ``meal_tau`` (en el modo predicción, los valores de referencia).
    """
    from .layout import S, U

    Ib = day.Ib if day.Ib is not None else Ib_from_ub(float(np.mean(day.ub_series)), update(params, BW=day.weight))
    params = update(params, BW=day.weight, Ib=Ib)
    inputs = day.inputs(meal_f, meal_tau)
    if x0 is None:
        x0 = initial_states(params, n=1, ub=float(day.ub_series[0]), G0=day.G0)
    base = simulate(np.atleast_2d(x0), params, inputs)
    cgm_at = dict(zip(np.asarray(day.cgm_t, dtype=int), np.asarray(day.cgm, dtype=float)))
    h_max = max(horizons)
    origins, last = [], -np.inf
    for t0 in sorted(cgm_at):  # orígenes: lecturas reales separadas al menos `every` minutos
        if t0 - last >= every and t0 + min(horizons) <= day.n_minutes:
            origins.append(int(t0))
            last = t0
    if not origins:
        return HorizonForecast(tuple(horizons), {}, {}, {}, np.array([]), {h: ([], []) for h in horizons})

    x = base.states[0, origins].copy()
    trace_now = x[:, S["Gcgm"]] if use_sensor_delay else x[:, S["Q1"]] / params["Vg"]
    factor = np.array([cgm_at[t0] for t0 in origins]) / trace_now
    x[:, S["Q1"]] *= factor
    x[:, S["Q2"]] *= factor
    x[:, S["Gcgm"]] *= factor
    rows = np.zeros((len(origins), h_max, inputs.shape[1]))
    for i, t0 in enumerate(origins):
        seg = inputs[t0:t0 + h_max]
        rows[i, :len(seg)] = seg
        if len(seg) < h_max:  # después del final del día: se repite el último minuto
            rows[i, len(seg):] = seg[-1]
    if trend_decay:
        model_trace = base.Gcgm[0] if use_sensor_delay else base.G[0]
        decay = np.exp(-np.arange(h_max) / trend_decay)
        for i, t0 in enumerate(origins):
            recent = [t for t in cgm_at if t0 - trend_lookback <= t <= t0]
            if len(recent) < 2:
                continue
            error = [cgm_at[t] - model_trace[t] for t in recent]
            slope = np.polyfit(np.array(recent, dtype=float), error, 1)[0]  # mg/dL/min
            rows[i, :, U["d"]] += slope * params["Vg"] * decay               # d en mg/kg/min
    fc = simulate(x, params, rows)
    trace = fc.Gcgm if use_sensor_delay else fc.G

    out_r, out_m, out_n, out_p = {}, {}, {}, {}
    for h in horizons:
        model, obs = [], []
        for i, t0 in enumerate(origins):
            if t0 + h in cgm_at:
                model.append(trace[i, h])
                obs.append(cgm_at[t0 + h])
        out_n[h] = len(obs)
        out_r[h] = rmsd(model, obs) if obs else float("nan")
        out_m[h] = mard(model, obs) if obs else float("nan")
        out_p[h] = (model, obs)
    return HorizonForecast(tuple(horizons), out_r, out_m, out_n, np.array(origins), out_p)


# ------------------------------------------------------------------ estratos
def session_stratum(day, start, end, kind):
    """Estrato de una sesión según su tipo y su intensidad (más de la mitad sobre 80 % => alta)."""
    if kind in ("intervals", "strength"):
        return kind
    ac = np.asarray(day.ac[int(start):int(end)], dtype=float)
    if ac.size and np.mean(ac >= AC_80) > 0.5:
        return "aerobic_high"
    return "aerobic_low"


def stratified_windows(day, model_at_cgm):
    """Errores (modelo − CGM) por estrato en un día: [(estrato, residuos)]."""
    t = np.asarray(day.cgm_t, dtype=float)
    err = np.asarray(model_at_cgm, dtype=float) - np.asarray(day.cgm, dtype=float)
    if not day.sessions:
        return [("no_exercise", err, np.asarray(day.cgm, float))]
    out = []
    for start, end, kind in day.sessions:
        sel = (t >= start - 60) & (t <= end + 360)
        out.append((session_stratum(day, start, end, kind), err[sel], np.asarray(day.cgm, float)[sel]))
    return out


@dataclass
class StratifiedReport:
    table: dict = field(default_factory=dict)   # estrato -> métricas

    def fallback_flags(self, threshold=RMSD_GOAL):
        """Marcas de respaldo para :class:`~t1dsim.simulator.Simulator` (RMSD ≥ umbral)."""
        return {s: row["rmsd"] >= threshold for s, row in self.table.items() if row["n_sessions"] > 0}

    def as_rows(self):
        rows = []
        for s in STRATA:
            row = self.table.get(s)
            if row:
                rows.append({"estrato": STRATUM_LABELS[s], **row})
        return rows


def stratified_report(day_predictions):
    """Tabla de RMSD y MARD por estrato a partir de pares (DayData, DayPrediction)."""
    pooled = {s: ([], [], 0) for s in STRATA}
    for day, pred in day_predictions:
        for stratum, err, obs in stratified_windows(day, pred.model_at_cgm):
            e, o, n = pooled[stratum]
            pooled[stratum] = (e + [err], o + [obs], n + 1)
    report = StratifiedReport()
    for s, (errs, obs, n) in pooled.items():
        if n == 0:
            report.table[s] = {"n_sessions": 0, "n_points": 0, "rmsd": float("nan"), "mard": float("nan"),
                               "fallback": False}
            continue
        e, o = np.concatenate(errs), np.concatenate(obs)
        r = rmsd(e + o, o)
        report.table[s] = {"n_sessions": n, "n_points": int(e.size), "rmsd": r, "mard": mard(e + o, o),
                           "fallback": bool(r >= RMSD_GOAL)}
    return report
