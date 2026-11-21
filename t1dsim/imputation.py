"""Imputación de comidas que no se anotaron (plan para la presentación final, secc. 10.3).

Si una persona se inyecta un bolo de comida y no anota la comida, el gemelo ve insulina sin carbohidratos y espera
una bajada que no ocurre. Aquí se agregan solo las comidas **obvias**:

1. **Candidato**: bolo de ``min_bolus`` U o más sin ninguna comida anotada a ±``window`` min.
2. **Evidencia**: en los ``rise_window`` siguientes la glucosa sube ``min_rise`` mg/dL o más sobre la lectura del
   bolo. Un bolo de corrección de verdad (sin comida) no hace subir la glucosa: esos no se tocan.
3. **Gramos**: lo que cubriría ese bolo según la propia persona, (dosis − corrección) × gramos por unidad, donde los
   gramos por unidad son la mediana de sus comidas completas (con bolo y glucosa cerca del objetivo) y la corrección
   es (G − objetivo)/CF con CF = 1800/dosis diaria total.
4. **Hora**: la del bolo más el pre-bolo típico de la persona (mediana de comida − bolo en sus comidas completas).

Las comidas imputadas quedan marcadas en ``day.info["comidas_imputadas"]`` (índices en ``day.meals``) para no usarlas
al aprender la absorción (``FitSettings.fit_imputed_meals = False``).

La regla es causal a medias: para decidir que una comida faltó hacen falta las lecturas de las 2 h siguientes. Sirve
para limpiar el historial con que se ajusta el gemelo, no para pronosticar la comida antes de que ocurra.
"""

from dataclasses import dataclass, replace

import numpy as np


@dataclass(frozen=True)
class ImputationRules:
    min_bolus: float = 3.0          # U: bolos menores se toman por correcciones
    window: int = 90                # min: «sin comida cerca»
    rise_window: tuple = (30, 120)  # min tras el bolo donde se busca la subida
    min_rise: float = 30.0          # mg/dL sobre la lectura del bolo
    cgm_tolerance: int = 15         # min: lectura más cercana al bolo que se acepta
    min_readings: int = 4           # lecturas mínimas en la ventana de subida
    target: float = 120.0           # mg/dL: objetivo de la corrección
    pair_window: int = 30           # min: bolo y comida «juntos» para aprender los gramos por unidad
    pair_max_glucose: float = 150.0  # mg/dL: solo comidas sin corrección apreciable
    min_grams: float = 5.0
    max_prebolus: float = 30.0      # min


@dataclass
class PersonProfile:
    """Lo que se aprende de las comidas completas de la persona."""

    grams_per_unit: float
    prebolus_min: float
    cf: float                       # mg/dL por U (regla 1800 con su dosis diaria total)
    max_grams: float                # percentil 95 de sus comidas anotadas
    n_pairs: int


class Timeline:
    """Días seguidos como una sola línea de tiempo (un bolo de las 23:30 mira la comida de las 00:15)."""

    def __init__(self, days):
        self.days = days
        self.offsets = np.concatenate([[0], np.cumsum([d.n_minutes for d in days])])[:-1].astype(int)
        cgm = sorted((int(o + t), float(g)) for d, o in zip(days, self.offsets) for t, g in zip(d.cgm_t, d.cgm))
        self.cgm_t = np.array([c[0] for c in cgm], dtype=float)
        self.cgm = np.array([c[1] for c in cgm], dtype=float)
        self.boluses = [(int(o + t), float(u), i) for i, (d, o) in enumerate(zip(days, self.offsets)) for t, u in d.boluses]
        self.meals = [(int(o + t), float(g)) for d, o in zip(days, self.offsets) for t, g in d.meals]
        self.meal_t = np.array([m[0] for m in self.meals], dtype=float)
        self.meal_g = np.array([m[1] for m in self.meals], dtype=float)

    def glucose_at(self, t, tolerance):
        if not len(self.cgm_t):
            return None
        j = int(np.argmin(np.abs(self.cgm_t - t)))
        return float(self.cgm[j]) if abs(self.cgm_t[j] - t) <= tolerance else None

    def rise_after(self, t, g0, rules):
        """Subida máxima sobre ``g0`` en la ventana tras ``t`` (None si faltan lecturas)."""
        lo, hi = rules.rise_window
        w = (self.cgm_t >= t + lo) & (self.cgm_t <= t + hi)
        return float(self.cgm[w].max() - g0) if w.sum() >= rules.min_readings else None

    def meals_near(self, t, window):
        return np.abs(self.meal_t - t) <= window if len(self.meal_t) else np.zeros(0, dtype=bool)


def learn_profile(days, rules=ImputationRules()):
    """Gramos por unidad, pre-bolo y CF de la persona, de sus comidas completas."""
    tl = Timeline(days)
    ratios, offsets = [], []
    for t, u, _ in tl.boluses:
        near = tl.meals_near(t, rules.pair_window)
        g0 = tl.glucose_at(t, rules.cgm_tolerance)
        if u < 1.0 or not near.any() or g0 is None or g0 > rules.pair_max_glucose:
            continue
        ratios.append(tl.meal_g[near].sum() / u)
        offsets.append(float(tl.meal_t[near][np.argmax(tl.meal_g[near])] - t))
    n_days = max(1, len(days))
    basal = float(np.median([d.info.get("basal_u_dia", np.nan) for d in days if d.info.get("basal_u_dia")] or [0.0]))
    tdd = basal + sum(u for _, u, _ in tl.boluses) / n_days
    return PersonProfile(grams_per_unit=float(np.median(ratios)) if ratios else float("nan"),
                         prebolus_min=float(np.clip(np.median(offsets), 0.0, rules.max_prebolus)) if offsets else 0.0,
                         cf=1800.0 / tdd if tdd > 0 else float("nan"),
                         max_grams=float(np.percentile(tl.meal_g, 95)) if len(tl.meal_g) else float("nan"),
                         n_pairs=len(ratios))


def find_missing_meals(days, profile, rules=ImputationRules()):
    """Comidas obvias que faltan: [{dia, minuto, gramos, dosis, glucosa, subida}] y un resumen de los candidatos."""
    tl = Timeline(days)
    found, summary = [], {"bolos": 0, "candidatos": 0, "sin_lecturas": 0, "sin_subida": 0, "sin_gramos": 0, "imputadas": 0}
    for t, u, i in tl.boluses:
        if u < rules.min_bolus:
            continue
        summary["bolos"] += 1
        if tl.meals_near(t, rules.window).any():
            continue
        summary["candidatos"] += 1
        g0 = tl.glucose_at(t, rules.cgm_tolerance)
        rise = tl.rise_after(t, g0, rules) if g0 is not None else None
        if rise is None:
            summary["sin_lecturas"] += 1
            continue
        if rise < rules.min_rise:
            summary["sin_subida"] += 1            # una corrección de verdad: no se toca
            continue
        correction = max(0.0, (g0 - rules.target) / profile.cf)
        grams = min((u - correction) * profile.grams_per_unit, profile.max_grams)
        if not np.isfinite(grams) or grams < rules.min_grams:
            summary["sin_gramos"] += 1            # el bolo se explica entero como corrección
            continue
        day = tl.days[i]
        minute = int(min(day.n_minutes - 1, t - tl.offsets[i] + round(profile.prebolus_min)))
        found.append({"dia": i, "minuto": minute, "gramos": float(round(grams)), "dosis": u, "glucosa": g0,
                      "subida": rise})
        summary["imputadas"] += 1
    return found, summary


def impute_days(days, profile=None, rules=ImputationRules()):
    """Copia de ``days`` con las comidas obvias agregadas y marcadas. Devuelve (días, comidas imputadas, resumen)."""
    profile = profile or learn_profile(days, rules)
    found, summary = find_missing_meals(days, profile, rules)
    by_day = {}
    for m in found:
        by_day.setdefault(m["dia"], []).append((m["minuto"], m["gramos"]))
    out = []
    for i, d in enumerate(days):
        extra = by_day.get(i)
        if not extra:
            out.append(d)
            continue
        merged = sorted([(t, g, False) for t, g in d.meals] + [(t, g, True) for t, g in extra])
        out.append(replace(d, meals=[(t, g) for t, g, _ in merged],
                           info={**d.info, "comidas_imputadas": [j for j, m in enumerate(merged) if m[2]]}))
    return out, found, summary
