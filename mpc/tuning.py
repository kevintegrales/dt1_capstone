"""Ajuste del filtro de Kalman del MPC (UKF) a cada paciente con sus datos reales (decisión M29).

`PLATFORM_15MIN` se eligió con HUPA-0027 (M19). Otro paciente puede tener otro sensor (5 o 15
min), otra calidad de registro y otra variabilidad, así que la mejor confianza en la lectura
(``R``), la soltura de la perturbación (``q_d``) y su decaimiento al predecir (``tau_d``)
cambian. Aquí se eligen por grilla con el mismo criterio de M19: el pronóstico a 30–240 min
desde cada lectura (:func:`mpc.forecast.ukf_forecast`), juntando los días de calibración.

Uso típico (lo hace ``scripts/tune_estimator.py``):

1. Personalizar con D11 y la ventana deslizante (``rolling_validation(..., share_unknowns=True)``).
2. :func:`cases_from_validation` convierte cada día predicho en un :class:`ForecastCase`.
3. :func:`split_cases` separa días de calibración y de prueba (los de prueba son posteriores).
4. :func:`tune_estimator` elige la configuración con los de calibración; :func:`evaluate`
   la mide en los de prueba junto con las configuraciones de referencia.
"""

import itertools
from dataclasses import dataclass, field, replace

import numpy as np

from .config import PLATFORM_15MIN, PLATFORM_15MIN_TAU_D, EstimatorSettings
from .forecast import ukf_forecast

HORIZONS = (30, 60, 120, 240)
# Grilla por omisión: incluye los valores por defecto (R = 10², q_d = 0.15) y los de
# PLATFORM_15MIN (R = 4², q_d = 0.8, tau_d = 15). q_G escala el ruido de proceso de la glucosa
# (Q1, Q2 y Gcgm) respecto de EstimatorSettings.
DEFAULT_GRID = {
    "R": (2.0 ** 2, 4.0 ** 2, 7.0 ** 2, 10.0 ** 2, 15.0 ** 2),
    "q_d": (0.15, 0.4, 0.8, 1.6),
    "q_G": (0.5, 1.0, 2.0),
    "tau_d": (15.0, 30.0, 60.0, 120.0),
}


@dataclass
class ForecastCase:
    """Un día de datos con los parámetros con que se pronostica (sin haberlo visto)."""

    day: object                 # DayData
    params: dict
    meal_f: object
    meal_tau: object
    x0: np.ndarray = None       # estado al inicio del día (fin del día anterior), si se conoce


@dataclass
class TuningResult:
    settings: EstimatorSettings
    tau_d: float
    score: float                          # RMSD medio sobre los horizontes (calibración)
    rmsd: dict                            # {H: RMSD} de la mejor configuración (calibración)
    table: list = field(default_factory=list)   # una fila por configuración probada
    horizons: tuple = HORIZONS
    n_cases: int = 0

    def describe(self):
        s = self.settings
        return (f"R = {np.sqrt(s.R):.0f}², q_d = {s.q_d:g}, q_G = {s.q_Q1 / EstimatorSettings().q_Q1:g}×, "
                f"tau_d = {self.tau_d:g} min")


def cases_from_validation(days, results):
    """Casos de pronóstico desde la salida de :func:`t1dsim.validation.rolling_validation`.

    Cada día predicho usa los parámetros y las comidas con que se predijo, y parte del estado
    final del ajuste del día anterior.
    """
    by_name = {d.name: d for d in days}
    return [ForecastCase(by_name[o.prediction.day_name], o.fit.params, o.prediction.meal_f, o.prediction.meal_tau,
                         o.fit.x_end) for o in results]


def split_cases(cases, test_fraction=0.3):
    """Calibración = los primeros días; prueba = los últimos (no se elige mirando el futuro)."""
    n_test = int(round(len(cases) * test_fraction))
    return cases[:len(cases) - n_test], cases[len(cases) - n_test:]


def with_glucose_noise(settings, q_G):
    """Escala el ruido de proceso de Q1, Q2 y Gcgm (q_G = 1: el de ``EstimatorSettings``)."""
    ref = EstimatorSettings()
    return replace(settings, q_Q1=ref.q_Q1 * q_G, q_Q2=ref.q_Q2 * q_G, q_Gcgm=ref.q_Gcgm * q_G)


def _pooled(pairs, horizons):
    out = {}
    for h in horizons:
        m = np.concatenate([np.asarray(p[h][0], float) for p in pairs]) if pairs else np.zeros(0)
        o = np.concatenate([np.asarray(p[h][1], float) for p in pairs]) if pairs else np.zeros(0)
        out[h] = float(np.sqrt(np.mean((m - o) ** 2))) if m.size else float("nan")
    return out


def evaluate(cases, settings, tau_d, horizons=HORIZONS, every=30):
    """RMSD juntando los casos, a cada horizonte. ``tau_d`` puede ser una lista: {tau_d: {H: RMSD}}."""
    taus = list(np.atleast_1d(tau_d))
    pairs = {tau: [] for tau in taus}
    for c in cases:
        res = ukf_forecast(c.day, c.params, c.meal_f, c.meal_tau, settings=settings, horizons=horizons, every=every,
                           x0=c.x0, tau_d=taus)
        for tau, r in zip(taus, res):
            pairs[tau].append(r.pairs)
    out = {tau: _pooled(p, horizons) for tau, p in pairs.items()}
    return out if np.ndim(tau_d) > 0 else out[taus[0]]


def _score(rmsd_by_h, weights):
    return float(sum(w * rmsd_by_h[h] for h, w in weights.items()) / sum(weights.values()))


def _grid_job(job):
    cases, settings, taus, horizons, every = job
    return evaluate(cases, settings, taus, horizons, every)


def tune_estimator(cases, grid=None, base=None, horizons=HORIZONS, weights=None, every=30, n_jobs=1):
    """Elige R, q_d, q_G y tau_d que minimizan el RMSD medio del pronóstico en ``cases``.

    ``weights`` = {H: peso} (por omisión, todos los horizontes pesan igual). Las demás opciones
    del filtro se toman de ``base`` (por omisión, ``EstimatorSettings()``). Cada combinación de
    R, q_d y q_G pasa el filtro una sola vez por día; los tau_d se evalúan en la misma pasada.
    """
    if not cases:
        raise ValueError("Se necesita al menos un día para ajustar el filtro")
    grid = {**DEFAULT_GRID, **(grid or {})}
    base = base or EstimatorSettings()
    weights = weights or {h: 1.0 for h in horizons}
    taus = tuple(float(t) for t in grid["tau_d"])
    combos = list(itertools.product(grid["R"], grid["q_d"], grid["q_G"]))
    settings = [with_glucose_noise(replace(base, R=float(R), q_d=float(q_d)), q_G) for R, q_d, q_G in combos]
    jobs = [(cases, s, taus, horizons, every) for s in settings]
    if n_jobs > 1 and len(jobs) > 1:
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor
        # «spawn» y no «fork»: numba usa hilos y copiar el proceso con fork no es seguro.
        with ProcessPoolExecutor(max_workers=n_jobs, mp_context=multiprocessing.get_context("spawn")) as pool:
            outputs = list(pool.map(_grid_job, jobs))
    else:
        outputs = [_grid_job(job) for job in jobs]

    table, best = [], None
    for (R, q_d, q_G), s, by_tau in zip(combos, settings, outputs):
        for tau in taus:
            row = {"R": float(R), "q_d": float(q_d), "q_G": float(q_G), "tau_d": tau,
                   "score": _score(by_tau[tau], weights), **{f"rmsd_{h}": by_tau[tau][h] for h in horizons}}
            table.append(row)
            if best is None or row["score"] < best[0]["score"]:
                best = (row, s, by_tau[tau])
    row, s, rmsd = best
    return TuningResult(settings=s, tau_d=row["tau_d"], score=row["score"], rmsd=rmsd, table=table,
                        horizons=tuple(horizons), n_cases=len(cases))


@dataclass
class PatientTuning:
    """Ajuste del filtro para un paciente y su comparación en días de prueba."""

    result: TuningResult
    calibration: list           # ForecastCase de calibración
    test: list                  # ForecastCase de prueba (posteriores)
    test_rmsd: dict             # {nombre: {H: RMSD}} en los días de prueba (filtro ajustado y referencias)
    calibration_rmsd: dict      # lo mismo en los días de calibración


def tune_for_patient(days, base_params, fit_settings=None, window_days=None, test_fraction=0.3, grid=None,
                     horizons=HORIZONS, weights=None, n_jobs=1):
    """Todo el proceso para un paciente: D11 con ventana deslizante, ajuste del filtro y prueba.

    ``days`` son los :class:`~t1dsim.data.schema.DayData` del paciente en orden (con los no
    válidos marcados; la ventana deslizante los salta). Devuelve un :class:`PatientTuning`; la
    configuración elegida es ``.result.settings`` con ``.result.tau_d``.
    """
    from t1dsim.baselines import persistence
    from t1dsim.fit import PREDICTION_SETTINGS, PREDICTION_WINDOW_DAYS
    from t1dsim.validation import rolling_validation

    fit_settings = fit_settings or PREDICTION_SETTINGS
    window_days = window_days or PREDICTION_WINDOW_DAYS
    results = rolling_validation(days, base_params, fit_settings, mode="prediction", window_days=window_days,
                                 share_unknowns=True, n_jobs=n_jobs)
    cases = cases_from_validation(days, results)
    calibration, test = split_cases(cases, test_fraction)
    result = tune_estimator(calibration, grid=grid, horizons=horizons, weights=weights, n_jobs=n_jobs)

    def compare(subset):
        if not subset:
            return {}
        out = {"ajustado al paciente": evaluate(subset, result.settings, result.tau_d, horizons)}
        for name, (s, tau) in reference_settings().items():
            out[name] = evaluate(subset, s, tau, horizons)
        out["persistencia"] = _pooled([persistence(c.day, horizons) for c in subset], horizons)
        return out

    return PatientTuning(result=result, calibration=calibration, test=test, test_rmsd=compare(test),
                         calibration_rmsd=compare(calibration))


def reference_settings():
    """Configuraciones con que se compara un ajuste: {nombre: (EstimatorSettings, tau_d)}."""
    return {"por defecto (lazo cerrado)": (EstimatorSettings(), 60.0),
            "PLATFORM_15MIN (HUPA-0027)": (PLATFORM_15MIN, PLATFORM_15MIN_TAU_D)}
