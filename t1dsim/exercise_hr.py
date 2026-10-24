"""Ejercicio desde la frecuencia cardíaca: FC → %VO2máx → counts de acelerómetro (Informe, ajuste 1).

El modelo mide el ejercicio en counts de acelerómetro (AC), pero los pacientes registran FC
(Strava, Garmin, Fitbit). El AC es solo la «moneda interna» del modelo: sus parámetros se
calibraron convirtiendo %VO2máx a AC con la ec. (12) del artículo,

    %VO2máx = 0.0135·AC + 1.7228.

Basta entonces con estimar el %VO2máx desde la FC e invertir esa recta. Se usa la relación
de Swain y Leutholtz (1997): el porcentaje de FC de reserva es igual al de VO2 de reserva.

    HRR      = (FC − FC_rep)/(FC_máx − FC_rep), recortado a [0, 1]
    VO2      = 3.5 + HRR·(VO2máx − 3.5)            [mL/kg/min]  (3.5 = VO2 en reposo)
    %VO2máx  = 100·VO2/VO2máx = 100·[HRR + (1 − HRR)·3.5/VO2máx]
    AC       = max(0, (%VO2máx − 1.7228)/0.0135)

VO2máx pesa poco (solo en el término 3.5/VO2máx); FC_rep y FC_máx pesan mucho.

Reglas (plan, Fase 5): fuera de las sesiones registradas AC = 0 (no se usa la FC del resto
del día); la serie de FC puede venir en cualquier resolución (cada segundo o agregada cada
5 min por la plataforma) y se lleva a una grilla de 1 minuto.
"""

from dataclasses import dataclass

import numpy as np

AC_SLOPE = 0.0135       # ec. (12)
AC_INTERCEPT = 1.7228
VO2_REST = 3.5          # mL/kg/min (1 MET)
DEFAULT_VO2MAX = 45.0   # mL/kg/min, si no hay medición (pesa poco; decisión D4)


@dataclass(frozen=True)
class HRProfile:
    """Perfil de frecuencia cardíaca de un paciente (se revisa cada pocos meses)."""

    hr_rest: float          # lpm
    hr_max: float           # lpm
    vo2max: float = DEFAULT_VO2MAX
    source: str = ""        # de dónde salió (prueba de esfuerzo, reloj, estimado de los datos)


def ac_to_vo2pct(ac):
    """Ec. (12): counts/min → %VO2máx."""
    return AC_SLOPE * np.asarray(ac, dtype=float) + AC_INTERCEPT


def vo2pct_to_ac(pct):
    """Ec. (12) invertida: %VO2máx → counts/min (nunca negativo)."""
    return np.maximum(0.0, (np.asarray(pct, dtype=float) - AC_INTERCEPT) / AC_SLOPE)


def hr_reserve_fraction(hr, profile):
    hr = np.asarray(hr, dtype=float)
    return np.clip((hr - profile.hr_rest) / (profile.hr_max - profile.hr_rest), 0.0, 1.0)


def hr_to_vo2pct(hr, profile):
    """FC [lpm] → %VO2máx (Swain y Leutholtz, 1997)."""
    hrr = hr_reserve_fraction(hr, profile)
    return 100.0 * (hrr + (1.0 - hrr) * VO2_REST / profile.vo2max)


def hr_to_ac(hr, profile):
    """FC [lpm] → counts/min. NaN se mantiene como NaN."""
    hr = np.asarray(hr, dtype=float)
    ac = vo2pct_to_ac(hr_to_vo2pct(hr, profile))
    return np.where(np.isnan(hr), np.nan, ac)


def clean_hr(hr, profile, low=30.0, margin=10.0):
    """Descarta lecturas imposibles (FC < 30 o FC > FC_máx + 10) → NaN."""
    hr = np.asarray(hr, dtype=float).copy()
    hr[(hr < low) | (hr > profile.hr_max + margin)] = np.nan
    return hr


def hr_to_minute_grid(times, hr, t_start, t_end, max_gap=2):
    """Lleva una serie de FC (tiempos en minutos, cualquier resolución) a una grilla de 1 min.

    * Varias lecturas en un minuto → promedio.
    * Lecturas agregadas (p. ej. cada 5 min) → cada valor se mantiene hasta la siguiente lectura,
      como máximo un período de muestreo.
    * Huecos de hasta ``max_gap`` minutos → interpolación lineal.

    Devuelve ``(hr_por_minuto, n_minutos_faltantes)`` para los minutos [t_start, t_end).
    """
    times = np.asarray(times, dtype=float)
    hr = np.asarray(hr, dtype=float)
    ok = np.isfinite(times) & np.isfinite(hr)
    times, hr = times[ok], hr[ok]
    n = int(t_end) - int(t_start)
    grid = np.full(n, np.nan)
    if n <= 0 or times.size == 0:
        return grid, n

    order = np.argsort(times)
    times, hr = times[order], hr[order]
    idx = np.floor(times - t_start).astype(int)
    inside = (idx >= 0) & (idx < n)
    sums = np.bincount(idx[inside], weights=hr[inside], minlength=n)
    counts = np.bincount(idx[inside], minlength=n)
    has = counts > 0
    grid[has] = sums[has] / counts[has]

    # Mantener valores agregados durante su período de muestreo
    if times.size > 1:
        period = int(round(np.median(np.diff(times))))
        if period > 1:
            last, held = np.nan, 0
            for k in range(n):
                if has[k]:
                    last, held = grid[k], 0
                elif np.isfinite(last) and held < period - 1:
                    grid[k] = last
                    held += 1
                else:
                    last = np.nan

    # Interpolar huecos cortos
    missing = np.isnan(grid)
    if missing.any() and (~missing).sum() >= 2:
        k = np.arange(n)
        filled = np.interp(k, k[~missing], grid[~missing])
        start = 0
        while start < n:
            if missing[start]:
                stop = start
                while stop < n and missing[stop]:
                    stop += 1
                inner = start > 0 and stop < n
                if inner and stop - start <= max_gap:
                    grid[start:stop] = filled[start:stop]
                start = stop
            else:
                start += 1
    return grid, int(np.isnan(grid).sum())


@dataclass
class HRSession:
    """Sesión convertida a AC por minuto, con marcas de calidad."""

    t_start: int
    t_end: int
    ac: np.ndarray
    kind: str
    missing_minutes: int
    complete: bool
    vo2pct: np.ndarray


def session_from_hr(times, hr, t_start, t_end, profile, kind="aerobic", max_missing_frac=0.1):
    """Convierte la FC de una sesión registrada en su perfil de AC por minuto.

    Los minutos sin dato quedan con AC = 0 y la sesión se marca incompleta si faltan más de
    ``max_missing_frac`` de sus minutos.
    """
    hr = clean_hr(hr, profile)
    grid, missing = hr_to_minute_grid(times, hr, t_start, t_end)
    vo2 = hr_to_vo2pct(grid, profile)
    ac = np.nan_to_num(hr_to_ac(grid, profile), nan=0.0)
    n = max(1, int(t_end) - int(t_start))
    return HRSession(t_start=int(t_start), t_end=int(t_end), ac=ac, kind=kind, missing_minutes=missing,
                     complete=missing <= max_missing_frac * n, vo2pct=vo2)


def detect_sessions(times, hr, profile, hrr_min=0.3, min_duration=10, max_gap=5):
    """Detecta sesiones de ejercicio en una FC continua sin sesiones marcadas (p. ej. Fitbit; decisión D5).

    Una sesión es un tramo de al menos ``min_duration`` minutos con FC de reserva ≥ ``hrr_min``
    (≈ 35 % VO2máx, sobre el umbral de ejercicio del modelo), uniendo cortes de hasta ``max_gap``
    minutos. Devuelve una lista de (inicio, fin) en minutos.
    """
    times = np.asarray(times, dtype=float)
    if times.size == 0:
        return []
    t0, t1 = int(np.floor(times.min())), int(np.ceil(times.max())) + 1
    grid, _ = hr_to_minute_grid(times, clean_hr(hr, profile), t0, t1)
    active = hr_reserve_fraction(np.nan_to_num(grid, nan=0.0), profile) >= hrr_min
    sessions, start, last_on = [], None, None
    for k, on in enumerate(active):
        if on:
            if start is None:
                start = k
            elif k - last_on > max_gap + 1:
                if last_on + 1 - start >= min_duration:
                    sessions.append((t0 + start, t0 + last_on + 1))
                start = k
            last_on = k
    if start is not None and last_on + 1 - start >= min_duration:
        sessions.append((t0 + start, t0 + last_on + 1))
    return sessions


def estimate_hr_profile(hr_all, hr_sessions=None, vo2max=None, age=None):
    """Estima el perfil de FC cuando no hay prueba de esfuerzo (decisión D4).

    * FC_máx: percentil 99.5 de la FC en las sesiones; si no hay sesiones, 208 − 0.7·edad; si
      tampoco hay edad, el máximo observado.
    * FC_rep: percentil 5 de toda la FC (aproxima la mínima nocturna).
    * VO2máx: el dado o 45 mL/kg/min (pesa poco).
    """
    hr_all = np.asarray(hr_all, dtype=float)
    hr_rest = float(np.nanpercentile(hr_all, 5))
    if hr_sessions is not None and np.isfinite(hr_sessions).any():
        hr_max, source = float(np.nanpercentile(hr_sessions, 99.5)), "percentil 99.5 en sesiones"
    elif age is not None:
        hr_max, source = 208.0 - 0.7 * age, "fórmula por edad"
    else:
        hr_max, source = float(np.nanmax(hr_all)), "máximo observado"
    return HRProfile(hr_rest=hr_rest, hr_max=hr_max, vo2max=vo2max or DEFAULT_VO2MAX, source=source)
