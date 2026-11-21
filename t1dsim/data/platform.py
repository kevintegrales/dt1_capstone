"""Adaptador de la plataforma del equipo (servidor MCP «Gemelo P7») al formato común DayData (decisión D3).

Lee, solo para pacientes autorizados para uso con IA, la glucosa, los tratamientos y el
ejercicio, y arma un :class:`~t1dsim.data.schema.DayData` por **día local** del paciente.

Reglas (explicadas en docs/simulador_explicado.md, sección «Datos de la plataforma»):

* **Días locales.** De medianoche a medianoche en la zona horaria del paciente. Por dentro
  todo se mide en minutos UTC desde esa medianoche, así que los días de cambio de horario
  duran 1380 o 1500 minutos y nada se duplica.
* **Solo lecturas medidas.** La grilla de 5 min de la plataforma interpola huecos cortos; el
  ajuste usa solo las celdas ``observado = True``.
* **Eventos en su hora real.** Bolos y comidas van en la hora del evento (no en la de
  recepción, que importa para decidir en tiempo real pero no para reconstruir el pasado).
* **Basal constante** (Informe, ajuste 3), estimada desde las inyecciones de los últimos
  días: dosis típica por inyección × inyecciones típicas por día. Así un día sin la basal
  anotada (frecuente en los registros) no se pierde.
* **Ejercicio** desde la FC cada 5 min de cada actividad (Fase 5); sin actividades, AC = 0.
* **Día válido** con un criterio que respeta el intervalo real del sensor (5 o 15 min): la
  regla de la plataforma mide cobertura sobre celdas de 5 min y con un sensor de 15 min
  nunca llega al 70 %. El intervalo se infiere **día por día**, porque un paciente puede
  cambiar de sensor, y la cobertura es la fracción de casillas de ese intervalo con al menos
  una lectura (así las lecturas extra no la llevan sobre 100 %).
"""

import pickle
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from ..exercise_hr import HRProfile, hr_to_ac, session_from_hr
from ..inputs import ub_from_daily_basal
from .schema import DEFAULT_WEIGHT_KG, DayData

MEAL_TYPES = ("meal", "rescue_carbs")
BOLUS_TYPES = ("rapid_insulin",)
BASAL_TYPES = ("basal_insulin",)
ASSUMED_HR_REST = 60.0  # lpm, si no hay perfil de FC (decisión D4)


@dataclass(frozen=True)
class DayRules:
    """Criterio de día válido (adaptado al intervalo del sensor) y reglas de la basal."""

    min_coverage: float = 0.7          # casillas del intervalo del sensor con al menos una lectura
    max_gap_min: float = 180.0         # mayor hueco permitido sin lecturas (incluye los bordes del día)
    sensor_interval_min: float | None = None  # fijo para todos los días; si no se da, se infiere cada día
    min_interval_share: float = 0.25   # fracción de separaciones que debe tener un intervalo para ser el del día
    min_meals: int = 2
    min_boluses: int = 2
    basal_lookback_days: int = 14      # días hacia atrás para estimar la basal


class PlatformSource:
    """Lee tablas del servidor MCP (con caché local opcional, fuera del repositorio)."""

    def __init__(self, client, cache_dir=None):
        self.client = client
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self._patients = None

    def _table(self, tool, codigo, desde, hasta, **kwargs):
        key = f"{tool}_{codigo}_{desde}_{hasta}.pkl".replace("/", "-")
        if self.cache_dir and (self.cache_dir / key).exists():
            with open(self.cache_dir / key, "rb") as fh:
                return pickle.load(fh)
        table, meta = self.client.table(tool, codigo=codigo, desde=str(desde), hasta=str(hasta), orden="asc", **kwargs)
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            with open(self.cache_dir / key, "wb") as fh:
                pickle.dump((table, meta), fh)
        return table, meta

    def patient(self, codigo):
        if self._patients is None:
            self._patients = {p["codigo"]: p for p in self.client.call("listar_pacientes")["pacientes"]}
        if codigo not in self._patients:
            raise KeyError(f"{codigo} no está autorizado para uso con IA (o no existe)")
        return self._patients[codigo]

    def glucose(self, codigo, desde, hasta):
        return self._table("serie_glucosa", codigo, desde, hasta)[0]

    def treatments(self, codigo, desde, hasta):
        return self._table("tratamientos", codigo, desde, hasta)[0]

    def activities(self, codigo, desde, hasta):
        return self._table("actividades", codigo, desde, hasta)[0]

    def exercise_5min(self, codigo, desde, hasta):
        return self._table("ejercicio_5min", codigo, desde, hasta)[0]


def _utc(series):
    return pd.to_datetime(series, utc=True)


def sensor_interval_min(times_utc):
    """Intervalo del sensor: la separación más frecuente entre lecturas medidas (5 o 15 min…).

    Se usa la moda y no la mediana para que las lecturas perdidas no lo inflen. :func:`build_days`
    la calcula sobre todo el rango pedido y la usa como respaldo para los días con pocas
    lecturas (el intervalo de cada día lo da :func:`day_sensor_interval`).
    """
    t = pd.DatetimeIndex(times_utc).sort_values()
    if len(t) < 2:
        return 5.0
    diffs = np.round(np.asarray((t[1:] - t[:-1]).total_seconds(), dtype=float) / 60.0)  # sin suponer la resolución interna
    diffs = diffs[(diffs > 0) & (diffs <= 60)]
    if not diffs.size:
        return 5.0
    values, counts = np.unique(diffs, return_counts=True)
    return float(values[np.argmax(counts)])


SENSOR_INTERVALS = (1.0, 5.0, 15.0)  # intervalos con que informan los CGM [min]


def day_sensor_interval(cgm_t, fallback, min_share=0.25, min_diffs=12):
    """Intervalo del sensor en un día: el **mayor** intervalo estándar presente en al menos ``min_share`` de las separaciones.

    El mayor y no el más frecuente porque el FreeStyle Libre guarda una lectura cada 15 min y,
    mientras el teléfono está cerca, agrega tramos cada 5 min (o cada minuto). Un día con la
    serie de 15 min completa y algunas horas cada 5 min debe medirse contra la de 15 min; uno
    que mide cada 5 min casi todo el día, contra la de 5. Solo se aceptan intervalos estándar
    (1, 5 o 15 min): si faltan lecturas sueltas, las separaciones de 10 o 30 min no lo cambian.
    Con pocas lecturas, o si ningún intervalo estándar llega a ``min_share``, se usa ``fallback``.
    """
    t = np.unique(np.asarray(cgm_t, dtype=float))
    diffs = np.diff(t)
    diffs = diffs[(diffs > 0) & (diffs <= 60)]
    if diffs.size < min_diffs:
        return float(fallback)
    present = [s for s in SENSOR_INTERVALS if np.mean(np.abs(diffs - s) <= max(0.5, 0.1 * s)) >= min_share]
    return float(max(present)) if present else float(fallback)


def slot_coverage(cgm_t, n_minutes, interval):
    """Fracción de casillas de ``interval`` minutos del día con al menos una lectura (entre 0 y 1)."""
    t = np.asarray(cgm_t, dtype=float)
    t = t[(t >= 0) & (t < n_minutes)]
    expected = int(np.ceil(n_minutes / interval))
    return len(np.unique(np.floor(t / interval))) / expected if expected else 0.0


def daily_basal_estimate(basal, day_start_local, lookback_days, zone):
    """Dosis diaria de basal [U] estimada de las inyecciones de los últimos días (o None).

    dosis diaria = mediana de la dosis por inyección × inyecciones típicas por día (redondeado,
    mínimo 1). Devuelve también si hubo una inyección registrada ese mismo día.
    """
    if basal.empty:
        return None, False
    end = day_start_local + timedelta(days=1)
    start = day_start_local - timedelta(days=lookback_days - 1)
    local = basal["t"].dt.tz_convert(zone)
    sel = basal[(local >= start) & (local < end)]
    if sel.empty:
        return None, False
    days_with = sel["t"].dt.tz_convert(zone).dt.date.nunique()
    per_day = max(1, int(round(len(sel) / days_with)))
    today = ((local >= day_start_local) & (local < end)).any()
    return float(np.median(sel["insulina_u"].to_numpy(dtype=float)) * per_day), bool(today)


def session_kind(sport):
    """Tipo de sesión desde el deporte registrado (texto de la fuente, tratado como dato)."""
    s = str(sport or "").lower()
    if any(k in s for k in ("weight", "strength", "fuerza", "crossfit", "gym")):
        return "strength"
    if any(k in s for k in ("hiit", "interval")):
        return "intervals"
    return "aerobic"


def build_days(source, codigo, desde, hasta, rules=DayRules(), hr_profile=None, weight=None):
    """Un DayData por día local entre ``desde`` y ``hasta`` (inclusive, AAAA-MM-DD).

    Devuelve todos los días del rango, en orden, con ``valid`` y el motivo cuando no lo son:
    la validación encadena días consecutivos y necesita saber cuáles faltan.
    """
    d0, d1 = date.fromisoformat(str(desde)), date.fromisoformat(str(hasta))
    patient = source.patient(codigo)
    zone = ZoneInfo(patient["zona"])
    attribution = patient.get("atribucion")

    glu = source.glucose(codigo, d0, d1)
    glu = glu[glu["observado"].astype(bool) & glu["glucosa_mg_dl"].notna()].copy()
    glu["t"] = _utc(glu["hora_utc"])
    # Intervalo de todo el rango: respaldo para los días con pocas lecturas
    range_interval = rules.sensor_interval_min or (sensor_interval_min(glu["t"]) if len(glu) else 5.0)

    tr = source.treatments(codigo, d0 - timedelta(days=rules.basal_lookback_days), d1)
    tr = tr.copy()
    tr["t"] = _utc(tr["hora_utc"]) if len(tr) else pd.Series(dtype="datetime64[ns, UTC]")
    basal = tr[tr["tipo"].isin(BASAL_TYPES) & (tr["insulina_u"].fillna(0) > 0)] if len(tr) else tr

    acts = source.activities(codigo, d0, d1)
    ex = source.exercise_5min(codigo, d0, d1) if len(acts) else pd.DataFrame()
    if len(ex):
        ex = ex.copy()
        ex["t"] = _utc(ex["hora_utc"])
    if hr_profile is None and len(ex) and ex["fc_prom_lpm"].notna().any():
        hr_profile = HRProfile(hr_rest=ASSUMED_HR_REST, hr_max=float(np.nanpercentile(ex["fc_prom_lpm"], 99.5)),
                               source="FC máx: percentil 99.5 en sesiones; FC reposo supuesta")

    days = []
    for k in range((d1 - d0).days + 1):
        day = d0 + timedelta(days=k)
        start_local = datetime(day.year, day.month, day.day, tzinfo=zone)
        start = start_local.astimezone(timezone.utc)
        # Sumar un día a una hora con zona avanza el reloj local: la medianoche siguiente,
        # aunque ese día tenga 23 o 25 horas.
        end = (start_local + timedelta(days=1)).astimezone(timezone.utc)
        n_minutes = int(round((end - start).total_seconds() / 60))
        t0 = pd.Timestamp(start)

        def minutes(ts):
            return ((ts - t0).dt.total_seconds() / 60).to_numpy()

        g = glu[(glu["t"] >= start) & (glu["t"] < end)]
        cgm_t = np.round(minutes(g["t"])).astype(int)
        cgm = g["glucosa_mg_dl"].to_numpy(dtype=float)

        d_tr = tr[(tr["t"] >= start) & (tr["t"] < end)] if len(tr) else tr
        bol = d_tr[d_tr["tipo"].isin(BOLUS_TYPES) & (d_tr["insulina_u"].fillna(0) > 0)] if len(d_tr) else d_tr
        boluses = [(int(m), float(u)) for m, u in zip(np.floor(minutes(bol["t"])), bol["insulina_u"])] if len(bol) else []
        meal_rows = d_tr[d_tr["tipo"].isin(MEAL_TYPES)] if len(d_tr) else d_tr
        with_grams = meal_rows[meal_rows["carbohidratos_g"].fillna(0) > 0] if len(meal_rows) else meal_rows
        meals = ([(int(m), float(gr)) for m, gr in zip(np.floor(minutes(with_grams["t"])), with_grams["carbohidratos_g"])]
                 if len(with_grams) else [])

        dose, basal_today = daily_basal_estimate(basal, start_local, rules.basal_lookback_days, zone)
        ub = ub_from_daily_basal(dose) if dose is not None else 0.0

        ac = np.zeros(n_minutes)
        sessions, incomplete = [], 0
        day_acts = acts[(_utc(acts["inicio_utc"]) >= start) & (_utc(acts["inicio_utc"]) < end)] if len(acts) else acts
        for _, act in day_acts.iterrows():
            a = int(np.floor((pd.Timestamp(act["inicio_utc"]).tz_convert("UTC") - t0).total_seconds() / 60))
            b = min(n_minutes, a + int(np.ceil(float(act["duracion_s"] or 0) / 60)))
            if b <= a:
                continue
            kind = session_kind(act.get("deporte"))
            rows = ex[ex["actividad_id"] == act["id"]] if len(ex) else ex
            if hr_profile is not None and len(rows) and rows["fc_prom_lpm"].notna().any():
                sess = session_from_hr(minutes(rows["t"]), rows["fc_prom_lpm"].to_numpy(dtype=float), a, b,
                                       hr_profile, kind=kind)
                ac[a:b] += sess.ac[:b - a]
                incomplete += int(not sess.complete)
            elif hr_profile is not None and pd.notna(act.get("fc_prom_lpm")):
                ac[a:b] += float(hr_to_ac(float(act["fc_prom_lpm"]), hr_profile))  # solo FC promedio
            else:
                incomplete += 1
            sessions.append((a, b, kind))

        reasons = []
        interval = rules.sensor_interval_min or day_sensor_interval(cgm_t, range_interval, rules.min_interval_share)
        coverage = slot_coverage(cgm_t, n_minutes, interval)
        edges = np.r_[0, np.sort(cgm_t), n_minutes] if len(cgm_t) else np.array([0, n_minutes])
        max_gap = float(np.max(np.diff(edges)))
        if coverage < rules.min_coverage:
            reasons.append(f"cobertura {coverage:.0%} < {rules.min_coverage:.0%}")
        if max_gap > rules.max_gap_min:
            reasons.append(f"hueco de {max_gap:.0f} min")
        if len(meals) < rules.min_meals:
            reasons.append(f"{len(meals)} comidas con gramos")
        if len(boluses) < rules.min_boluses:
            reasons.append(f"{len(boluses)} bolos")
        if dose is None:
            reasons.append(f"sin basal registrada en {rules.basal_lookback_days} días")
        if incomplete:
            reasons.append(f"{incomplete} sesiones sin FC suficiente")

        days.append(DayData(
            name=f"{codigo} {day.isoformat()}", n_minutes=n_minutes, cgm_t=cgm_t, cgm=cgm, boluses=boluses,
            meals=meals, ub=ub, ac=ac, weight=float(weight or DEFAULT_WEIGHT_KG), sessions=sessions, tod0=0.0,
            Ib=None, valid=not reasons,
            info={"codigo": codigo, "dia": day.isoformat(), "zona": patient["zona"], "motivo": "; ".join(reasons),
                  "cobertura": coverage, "max_hueco_min": max_gap, "intervalo_sensor_min": interval,
                  "basal_u_dia": dose, "basal_registrada_hoy": basal_today, "weight_assumed": weight is None,
                  "hr_profile": hr_profile, "atribucion": attribution}))
    return days


def valid_runs(days):
    """Tramos de días válidos consecutivos: [(índice inicial, largo)], de mayor a menor."""
    runs, start = [], None
    for i, d in enumerate(days + [None]):
        ok = d is not None and d.valid
        if ok and start is None:
            start = i
        elif not ok and start is not None:
            runs.append((start, i - start))
            start = None
    return sorted(runs, key=lambda r: -r[1])
