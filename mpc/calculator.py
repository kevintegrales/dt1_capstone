"""Calculadora de bolo con las reglas de ejercicio de Riddell et al. (2017).

Es la **línea base** de la evaluación (Informe 5.4) y la **política base** del rollout del MPC
(Propuesta secc. 7). Todas las funciones aceptan números o arreglos (una fila por escenario).

* Bolo: ``CH/ICR + (G − objetivo)/CF − IOB``, sin negativos y redondeado al lápiz.
* Reducción del bolo si hay ejercicio en las próximas 3 h (Riddell et al., 2017, tabla tomada de
  Rabasa-Lhoret et al., 2001), según la intensidad y la duración:

  ================  ========  ========
  intensidad         30 min    60 min
  ================  ========  ========
  ~25 % VO2máx       −25 %     −50 %
  ~50 % VO2máx       −50 %     −75 %
  ~75 % VO2máx       −75 %     −75 %
  ≥ 80 %, intervalos
  o fuerza           0 %       0 %
  ================  ========  ========

  (Las sesiones anaeróbicas o de muy alta intensidad tienden a subir la glucosa; Riddell no
  recomienda reducir el bolo en ese caso.)
* Carbohidratos antes del ejercicio: 15 g si G < 90; 10 g si 90 ≤ G < 125; 0 si no.
* Rescate (regla de los 15): 15 g si G < 70, revisando cada 15 min.
* Colación al dormir: si el CGM está bajo 120 mg/dL (más gramos si hubo ejercicio de tarde).
"""

import numpy as np

from .actions import Action

# (límite superior de %VO2máx del rango, reducción ≤ 45 min, reducción > 45 min)
RIDDELL_TABLE = ((37.5, 0.25, 0.50), (62.5, 0.50, 0.75), (80.0, 0.75, 0.75))
ANAEROBIC_KINDS = ("intervals", "strength")


def riddell_reduction(vo2pct, duration, kind="aerobic"):
    """Fracción en que se reduce el bolo de la comida antes de una sesión (0 = sin reducción)."""
    if kind in ANAEROBIC_KINDS or vo2pct >= 80.0:
        return 0.0
    for upper, short, long in RIDDELL_TABLE:
        if vo2pct < upper:
            return short if duration <= 45 else long
    return 0.0


def meal_reduction(record, t, settings):
    """Reducción por la primera sesión que empieza dentro de la ventana; devuelve (fracción, sesión)."""
    if not settings.riddell:
        return 0.0, None
    upcoming = record.upcoming_sessions(t, settings.exercise_window)
    if not upcoming:
        return 0.0, None
    s = min(upcoming, key=lambda x: x.t_start)
    return riddell_reduction(s.vo2pct, s.duration, s.kind), s


def round_dose(units, step):
    return np.maximum(np.round(np.asarray(units, dtype=float) / step) * step, 0.0)


def bolus_units(carbs, glucose, iob, settings, reduction=0.0):
    """Bolo [U] de la calculadora (acepta arreglos). Sin lectura de glucosa, no corrige."""
    glucose = np.asarray(glucose, dtype=float)
    correction = np.where(np.isfinite(glucose), (glucose - settings.target) / settings.cf, 0.0)
    total = np.asarray(carbs, dtype=float) / settings.icr + correction - np.asarray(iob, dtype=float)
    return round_dose(np.maximum(total, 0.0) * (1.0 - np.asarray(reduction, dtype=float)), settings.step)


def carb_part(carbs, settings):
    """Parte del bolo que cubre solo los carbohidratos (sin corrección), redondeada al lápiz."""
    return float(round_dose(carbs / settings.icr, settings.step))


def correction_units(glucose, iob, settings):
    """Corrección [U] sin carbohidratos."""
    return bolus_units(0.0, glucose, iob, settings)


def pre_exercise_carbs(glucose):
    """Carbohidratos antes de una sesión según la glucosa de partida (Riddell et al., 2017)."""
    if not np.isfinite(glucose):
        return 10.0
    if glucose < 90:
        return 15.0
    if glucose < 125:
        return 10.0
    return 0.0


def bedtime_snack(glucose, exercised_afternoon, settings):
    if np.isfinite(glucose) and glucose < settings.bedtime_threshold:
        return settings.bedtime_grams_after_exercise if exercised_afternoon else settings.bedtime_grams
    return 0.0


class CalculatorPolicy:
    """Qué recomienda la calculadora estándar con reglas de Riddell en cada evento (línea base)."""

    def __init__(self, settings):
        self.settings = settings

    def decide(self, event, record, glucose):
        """Acción de la calculadora y una frase que la explica."""
        st = self.settings
        t = event.t
        iob = record.iob(t)
        if event.kind == "meal":
            reduction, session = meal_reduction(record, t, st)
            dose = float(bolus_units(event.meal_grams, glucose, iob, st, reduction))
            why = f"bolo de calculadora para {event.meal_grams:g} g (IOB {iob:.1f} U)"
            if reduction > 0:
                why += f", reducido {100 * reduction:.0f} % por ejercicio a las {record.tod(session.t_start) / 60:.1f} h"
            return Action(dose, 0.0, 0), why
        if event.kind == "pre_exercise":
            grams = pre_exercise_carbs(glucose) if st.pre_exercise_snack else 0.0
            return Action(0.0, grams, 0), f"carbohidratos antes del ejercicio con CGM {glucose:.0f} mg/dL"
        if event.kind == "alarm":
            grams = st.rescue_grams if np.isfinite(glucose) and glucose < st.rescue_threshold else 0.0
            return Action(0.0, grams, 0), "regla de los 15"
        if event.kind == "bedtime":
            grams = bedtime_snack(glucose, record.exercised_since_tod(t, st.afternoon_tod), st)
            return Action(0.0, grams, 0), "colación al dormir según el CGM"
        # revisión: corrige solo si está alto y pasó suficiente tiempo desde el último bolo
        if (np.isfinite(glucose) and glucose > st.correction_threshold
                and record.minutes_since_bolus(t) >= st.correction_min_gap):
            dose = float(correction_units(glucose, iob, st))
            return Action(dose, 0.0, 0), f"corrección con CGM {glucose:.0f} mg/dL (IOB {iob:.1f} U)"
        return Action(), "sin corrección"
