"""Lector del conjunto público HUPA-UCM (Hidalgo et al., 2024; Mendeley Data, DOI 10.17632/3hbcscwz44.1; CC BY 4.0).

Lee los archivos ``Preprocessed/HUPA00NNP.csv`` (una persona por archivo; 25 personas con DT1) y arma un
:class:`~t1dsim.data.schema.DayData` por día, igual que el adaptador de la plataforma
(:mod:`t1dsim.data.platform`). Los datos se leen del disco local (``datos_locales/``, fuera de git): al
repositorio llegan solo resultados agregados.

Formato (separador ``;``, una fila cada 5 min, hora local sin zona)::

    time;glucose;calories;heart_rate;steps;basal_rate;bolus_volume_delivered;carb_input

Supuestos (se revisan con ``scripts/datos/hupa_personas.py``, que compara a HUPA-0027 con la plataforma):

* **glucose** [mg/dL] viene en una grilla de 5 min; el FreeStyle Libre 2 informa cada 15 min, así que dos de cada
  tres valores son interpolados. Se usa una lectura cada ``sensor_min`` = 15 min y se descartan los tramos rectos
  largos (interpolación sobre un hueco del sensor).
* **basal_rate**: unidades de insulina basal en esa fila de 5 min (HUPA-0027: 0,066 × 288 = 19 U/día, su basal).
  Se pasa al modelo minuto a minuto, así que sirve para lápiz (tasa constante) y para bomba (tasa variable).
* **bolus_volume_delivered** [U]. **carb_input** no tiene la misma unidad en todas las personas: la mayoría anota
  raciones de 10 g (HUPA-0027: 1 = 10 g, comprobado con la plataforma), algunas anotan gramos (medianas de 55 a
  100) y otras solo marcan que comieron (siempre 1). La unidad se deduce por persona (:func:`carb_units`); las que
  solo marcan no sirven para ajustar el gemelo.
* Si un día no trae basal, se usa la mediana de los 14 días previos con basal (como el adaptador de la plataforma).
* **heart_rate** [lpm]: promedio de 5 min del Fitbit. Con ``exercise=True`` se detectan sesiones (FC de reserva
  ≥ 50 % por ≥ 20 min). Es experimental: con 30 % y 15 min marcaba 2 a 8 horas de «ejercicio» al día.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from ..exercise_hr import HRProfile, hr_reserve_fraction, hr_to_ac
from ..inputs import MICRO
from .platform import DayRules, slot_coverage
from .schema import DEFAULT_WEIGHT_KG, DayData

ATTRIBUTION = ("Hidalgo, J. I., Alvarado, J., Botella, M., Aramendi, A., Velasco, J. M., & Garnica, O. (2024). "
               "HUPA-UCM Diabetes Dataset (V1). Mendeley Data. https://doi.org/10.17632/3hbcscwz44.1 (CC BY 4.0)")
COLUMNS = ("time", "glucose", "calories", "heart_rate", "steps", "basal_rate", "bolus_volume_delivered", "carb_input")
DEFAULT_DIR = Path("datos_locales") / "HUPA-UCM Diabetes Dataset" / "Preprocessed"


@dataclass(frozen=True)
class HupaOptions:
    sensor_min: int = 15                # una lectura cada tantos minutos (el Libre 2 informa cada 15)
    max_straight_min: int = 60          # tramo recto más largo que se acepta como medido
    carb_grams_per_unit: float | None = None   # None: se deduce por persona (raciones de 10 g o gramos)
    carbs_as_grams_from: float = 10.0   # mediana de carb_input desde la cual se entiende que ya viene en gramos
    basal_lookback_days: int = 14       # día sin basal: se usa la mediana de los días previos (como la plataforma)
    exercise: bool = False              # detectar sesiones con la frecuencia cardíaca (experimental)
    hrr_min: float = 0.5                # FC de reserva mínima de una sesión
    min_session_min: int = 20
    hr_max_floor: float = 170.0         # lpm: piso de la FC máxima (el máximo de promedios de 5 min la subestima)
    pump_distinct_rates: int = 3        # tasas basales distintas en un día para considerarlo de bomba


def list_codes(folder=DEFAULT_DIR):
    """Códigos disponibles («HUPA-0027») según los archivos de la carpeta."""
    out = []
    for p in sorted(Path(folder).glob("HUPA*P.csv")):
        out.append(f"HUPA-{p.stem[4:8]}")
    return out


def file_of(code, folder=DEFAULT_DIR):
    return Path(folder) / f"HUPA{code.split('-')[1]}P.csv"


def read_table(code, folder=DEFAULT_DIR):
    """La tabla de una persona, con la hora como fecha y los números como float."""
    df = pd.read_csv(file_of(code, folder), sep=";", encoding="utf-8")
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"{code}: faltan columnas {missing}; hay {list(df.columns)}")
    df["time"] = pd.to_datetime(df["time"])
    for c in COLUMNS[1:]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df.sort_values("time").drop_duplicates("time").reset_index(drop=True)


def straight_runs(values, step_min, max_straight_min):
    """Máscara de los puntos que están dentro de un tramo recto (o plano) más largo que ``max_straight_min``."""
    v = np.asarray(values, dtype=float)
    n = len(v)
    bad = np.zeros(n, dtype=bool)
    if n < 3:
        return bad
    flat = np.r_[False, np.abs(np.diff(v, 2)) < 1e-9, False]     # punto interior sin curvatura
    need = int(max_straight_min // step_min)
    i = 0
    while i < n:
        if flat[i]:
            j = i
            while j < n and flat[j]:
                j += 1
            if j - i >= need:
                bad[i:j] = True
            i = j
        else:
            i += 1
    return bad


def carb_units(df, options=HupaOptions()):
    """(gramos por unidad de carb_input, descripción). Las personas anotan en raciones de 10 g o en gramos; algunas
    solo marcan que comieron (siempre el mismo valor): esas no tienen cantidades y el factor es None."""
    if options.carb_grams_per_unit is not None:
        return options.carb_grams_per_unit, "fijado"
    c = df["carb_input"].fillna(0).to_numpy(dtype=float)
    c = c[c > 0]
    if c.size == 0:
        return None, "sin comidas"
    if c.size >= 5 and np.all(c == c[0]):
        return None, "solo marcas (sin cantidades)"
    if np.median(c) >= options.carbs_as_grams_from:
        return 1.0, "gramos"
    return 10.0, "raciones de 10 g"


def glucose_grid(df):
    """Fracción de puntos interiores sin curvatura: ≈ 2/3 si la glucosa se interpoló desde lecturas cada 15 min,
    ≈ 0 si el sensor informa cada 5 min."""
    g = df["glucose"].to_numpy(dtype=float)
    d2 = np.abs(np.diff(g, 2))
    d2 = d2[np.isfinite(d2)]
    return float(np.mean(d2 < 1e-9)) if d2.size else float("nan")


def hr_profile_of(df, options=HupaOptions()):
    hr = df["heart_rate"].to_numpy(dtype=float)
    hr = hr[np.isfinite(hr) & (hr > 30)]
    if hr.size < 288:
        return None
    return HRProfile(hr_rest=float(np.percentile(hr, 5)), hr_max=float(max(hr.max(), options.hr_max_floor)),
                     source=f"FC reposo: percentil 5; FC máx: máximo de los promedios de 5 min (piso {options.hr_max_floor:g})")


def _sessions(hr_minute, profile, options):
    """[(inicio, fin)] en minutos del día: tramos con FC de reserva ≥ hrr_min de al menos min_session_min."""
    active = np.nan_to_num(hr_reserve_fraction(np.nan_to_num(hr_minute, nan=0.0), profile), nan=0.0) >= options.hrr_min
    active &= np.isfinite(hr_minute)
    out, start = [], None
    for k, on in enumerate(np.r_[active, False]):
        if on and start is None:
            start = k
        elif not on and start is not None:
            if k - start >= options.min_session_min:
                out.append((start, k))
            start = None
    return out


def build_days(code, folder=DEFAULT_DIR, options=HupaOptions(), rules=DayRules(), weight=None, table=None):
    """Un DayData por día calendario de la persona, en orden, con ``valid`` y el motivo cuando no lo es."""
    df = read_table(code, folder) if table is None else table
    profile = hr_profile_of(df, options) if options.exercise else None
    grams_per_unit, carb_note = carb_units(df, options)
    recent_basal = []
    day0, day1 = df["time"].iloc[0].normalize(), df["time"].iloc[-1].normalize()
    days = []
    for day in pd.date_range(day0, day1, freq="D"):
        d = df[(df["time"] >= day) & (df["time"] < day + pd.Timedelta(days=1))]
        minute = ((d["time"] - day).dt.total_seconds() // 60).to_numpy(dtype=int)
        n = 1440

        # glucosa: una lectura cada sensor_min, sin los tramos rectos largos (huecos interpolados)
        g = d["glucose"].to_numpy(dtype=float)
        ok = np.isfinite(g) & ~straight_runs(g, 5, options.max_straight_min) & (minute % options.sensor_min == 0)
        cgm_t, cgm = minute[ok], g[ok]

        # insulina y comidas
        bol = d["bolus_volume_delivered"].fillna(0).to_numpy(dtype=float)
        boluses = [(int(m), float(u)) for m, u in zip(minute, bol) if u > 0]
        carbs = d["carb_input"].fillna(0).to_numpy(dtype=float) * (grams_per_unit or 0.0)
        meals = [(int(m), float(c)) for m, c in zip(minute, carbs) if c > 0]
        rate = d["basal_rate"].to_numpy(dtype=float)                      # U por fila de 5 min
        ub = np.zeros(n)
        seen = np.zeros(n, dtype=bool)
        for m, r in zip(minute, rate):
            if np.isfinite(r):
                ub[m:m + 5] = r / 5.0 * MICRO                             # μU/min
                seen[m:m + 5] = True
        basal_day = float(np.nansum(rate)) * (n / max(1, seen.sum())) if seen.any() else 0.0
        if seen.any() and not seen.all():
            ub[~seen] = ub[seen].mean()
        distinct = len(np.unique(np.round(rate[np.isfinite(rate)], 4)))
        basal_today = basal_day > 0
        if basal_today:
            recent_basal = (recent_basal + [basal_day])[-options.basal_lookback_days:]
        elif recent_basal:                       # día sin basal anotada: la mediana de los días previos
            basal_day = float(np.median(recent_basal))
            ub[:] = basal_day * MICRO / n

        # ejercicio desde la frecuencia cardíaca
        ac, sessions = np.zeros(n), []
        if profile is not None:
            hr_minute = np.full(n, np.nan)
            for m, h in zip(minute, d["heart_rate"].to_numpy(dtype=float)):
                if np.isfinite(h) and h > 30:
                    hr_minute[m:m + 5] = h
            for a, b in _sessions(hr_minute, profile, options):
                ac[a:b] = np.nan_to_num(hr_to_ac(hr_minute[a:b], profile), nan=0.0)
                sessions.append((a, b, "aerobic"))

        reasons = []
        coverage = slot_coverage(cgm_t, n, options.sensor_min) if len(cgm_t) else 0.0
        edges = np.r_[0, np.sort(cgm_t), n] if len(cgm_t) else np.array([0, n])
        max_gap = float(np.max(np.diff(edges)))
        if coverage < rules.min_coverage:
            reasons.append(f"cobertura {coverage:.0%} < {rules.min_coverage:.0%}")
        if max_gap > rules.max_gap_min:
            reasons.append(f"hueco de {max_gap:.0f} min")
        if grams_per_unit is None:
            reasons.append("comidas sin cantidades")
        elif len(meals) < rules.min_meals:
            reasons.append(f"{len(meals)} comidas con gramos")
        if len(boluses) < rules.min_boluses:
            reasons.append(f"{len(boluses)} bolos")
        if basal_day <= 0:
            reasons.append("sin basal")
        days.append(DayData(
            name=f"{code} {day.date().isoformat()}", n_minutes=n, cgm_t=cgm_t, cgm=cgm, boluses=boluses, meals=meals,
            ub=ub, ac=ac, weight=float(weight or DEFAULT_WEIGHT_KG), sessions=sessions, tod0=0.0, Ib=None,
            valid=not reasons,
            info={"codigo": code, "dia": day.date().isoformat(), "zona": "Europe/Madrid", "motivo": "; ".join(reasons),
                  "cobertura": coverage, "max_hueco_min": max_gap, "intervalo_sensor_min": float(options.sensor_min),
                  "basal_u_dia": basal_day, "basal_registrada_hoy": basal_today, "tasas_basales": distinct,
                  "unidad_carbohidratos": carb_note,
                  "bomba": distinct >= options.pump_distinct_rates, "weight_assumed": weight is None,
                  "hr_profile": profile, "atribucion": ATTRIBUTION}))
    return days


def person_summary(code, folder=DEFAULT_DIR, options=HupaOptions()):
    """Resumen agregado de una persona (sin datos por fila): para decidir a quién se le puede ajustar el gemelo."""
    df = read_table(code, folder)
    days = build_days(code, folder, options, table=df)
    valid = [d for d in days if d.valid]
    run = best = 0
    for d in days:
        run = run + 1 if d.valid else 0
        best = max(best, run)
    carbs = df["carb_input"].fillna(0).to_numpy()
    bol = df["bolus_volume_delivered"].fillna(0).to_numpy()
    g = df["glucose"].to_numpy(dtype=float)
    hr = df["heart_rate"].to_numpy(dtype=float)
    basal = [d.info["basal_u_dia"] for d in days if d.info["basal_u_dia"] > 0]
    n = max(1, len(days))
    reasons = {}
    for d in days:
        for r in filter(None, d.info["motivo"].split("; ")):
            key = "cobertura" if r.startswith("cobertura") else "hueco" if r.startswith("hueco") else \
                  "sin cantidades" if "sin cantidades" in r else "comidas" if "comidas" in r else \
                  "bolos" if "bolos" in r else r
            reasons[key] = reasons.get(key, 0) + 1
    return {"codigo": code, "unidad_carbohidratos": carb_units(df, options)[1],
            "glucosa_sin_curvatura_pct": round(100 * glucose_grid(df), 0),
            "glucosa_tramos_rectos_pct": round(100 * float(np.mean(straight_runs(df["glucose"].to_numpy(dtype=float), 5,
                                                                              options.max_straight_min))), 0),
            "glucosa_valor_mas_repetido_pct": round(100 * float(df["glucose"].round(0).value_counts(normalize=True).iloc[0]), 0),
            "dias_sin_basal": sum(not d.info["basal_registrada_hoy"] for d in days),
            "desde": days[0].info["dia"], "hasta": days[-1].info["dia"], "dias": len(days),
            "validos": len(valid), "racha_valida": best,
            "glucosa_media": round(float(np.nanmean(g)), 1), "glucosa_faltante_pct": round(100 * float(np.mean(~np.isfinite(g))), 1),
            "tir_pct": round(100 * float(np.nanmean((g >= 70) & (g <= 180))), 1),
            "tbr70_pct": round(100 * float(np.nanmean(g < 70)), 1),
            "basal_u_dia": round(float(np.median(basal)), 1) if basal else 0.0,
            "dias_bomba_pct": round(100 * float(np.mean([d.info["bomba"] for d in days])), 0),
            "tasas_basales_mediana": float(np.median([d.info["tasas_basales"] for d in days])),
            "bolos_dia": round(float(np.sum(bol > 0)) / n, 1),
            "bolo_mediana_u": round(float(np.median(bol[bol > 0])), 2) if np.any(bol > 0) else 0.0,
            "bolo_u_dia": round(float(bol.sum()) / n, 1),
            "comidas_dia": round(float(np.sum(carbs > 0)) / n, 1),
            "carb_input_mediana": round(float(np.median(carbs[carbs > 0])), 2) if np.any(carbs > 0) else 0.0,
            "carb_input_min": round(float(carbs[carbs > 0].min()), 2) if np.any(carbs > 0) else 0.0,
            "carb_input_max": round(float(carbs.max()), 2),
            "carb_input_dia": round(float(carbs.sum()) / n, 1),
            "fc_cobertura_pct": round(100 * float(np.mean(np.isfinite(hr) & (hr > 30))), 0),
            "fc_p5": round(float(np.nanpercentile(hr, 5)), 0) if np.isfinite(hr).any() else 0.0,
            "fc_max": round(float(np.nanmax(hr)), 0) if np.isfinite(hr).any() else 0.0,
            "sesiones_semana": round(7 * sum(len(d.sessions) for d in days) / n, 1),
            "min_ejercicio_dia": round(sum(b - a for d in days for a, b, _ in d.sessions) / n, 0),
            "motivos": "; ".join(f"{k}: {v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))}
