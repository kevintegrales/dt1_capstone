"""Escudo de seguridad: reglas duras que se aplican antes de simular (Propuesta secc. 4; Informe A.2).

Cada acción descartada queda con su motivo, para explicarlo al paciente. Los valores están en
:class:`~mpc.config.SafetyConfig` y se deben acordar con el médico.

Reglas:

1. En la alarma no se inyecta.
2. Corrección (bolo sin comida): no si el CGM está bajo ``no_bolus_below`` o bajando, ni bajo
   ``min_correction_glucose`` (150 mg/dL; evita microcorrecciones que solo acercan la glucosa a
   112 por el desempate de Kovatchev, decisión M23), ni si pasó menos de ``min_gap_correction``
   desde el último bolo.
3. Bolo de comida con CGM bajo o bajando: solo la parte de los carbohidratos (decisión M7).
4. Tras una sesión de fuerza o intervalos: corrección solo sobre ``anaerobic_threshold`` y como
   máximo ``anaerobic_fraction`` de la corrección de la calculadora.
5. Tope de insulina activa para las correcciones: IOB + dosis ≤ tope (el bolo de una comida
   cubre carbohidratos nuevos y no se limita por la IOB; decisión M8).
6. Máximo de inyecciones al día: limita las correcciones; nunca bloquea el bolo de una comida.
7. Presupuesto diario de carbohidratos extra (los rescates de la alarma nunca se bloquean).
8. Stock (decisión M29, ``SafetyConfig.stock``): a lo más ``max_injections_stock`` bolos al día,
   contando los de comida. Una corrección solo se permite si, después de ella, quedan inyecciones
   para las comidas típicas que faltan hoy (nivel de protección, como en la gestión de ingresos).
   El bolo de una comida nunca se bloquea (M8): la reserva es lo que evita pasarse del stock.
   Con ``max_snacks_per_day``, las ingestas extra (no rescates) se limitan guardando
   ``snack_rescue_reserve`` para un rescate.
"""

from dataclasses import dataclass, field

import numpy as np

from .calculator import carb_part, correction_units


@dataclass
class ShieldResult:
    allowed: list
    blocked: dict = field(default_factory=dict)   # Action -> motivo
    notes: list = field(default_factory=list)

    def reasons(self):
        """Motivos distintos de los bloqueos, con cuántas acciones descartó cada uno."""
        out = {}
        for why in self.blocked.values():
            out[why] = out.get(why, 0) + 1
        return out


def iob_cap(record, safety):
    if safety.max_iob_units is not None:
        return float(safety.max_iob_units)
    return safety.max_iob_fraction_of_basal * record.basal_u_per_day


def snack_room(record, safety, t):
    """Colaciones que aún permite el stock hoy (``inf`` sin stock de ingestas)."""
    if safety.max_snacks_per_day is None:
        return np.inf
    start = safety.stock_day_start_tod
    if safety.snacks_exclude_rescues:   # M32: solo colaciones; los rescates tienen su propio presupuesto
        return safety.max_snacks_per_day - record.snacks_today(t, start)
    return safety.max_snacks_per_day - safety.snack_rescue_reserve - record.intakes_today(t, start)


def apply_shield(actions, event, record, safety, calc_settings):
    t = event.t
    glucose = record.cgm_now(t)
    slope = record.cgm_slope(t, safety.slope_window)
    low = (not np.isfinite(glucose)) or glucose < safety.no_bolus_below
    falling = slope < safety.falling_slope
    iob = record.iob(t)
    cap = iob_cap(record, safety)
    injections = record.injections_today(t)
    extra = record.extra_carbs_today(t)
    since = record.minutes_since_bolus(t)
    anaerobic = [s for s in record.recent_sessions(t, safety.anaerobic_window) if s.kind in safety.anaerobic_kinds]
    start = safety.stock_day_start_tod
    pending = record.pending_meals(t, safety.typical_meal_tods, safety.meal_reserve_window, start) if safety.stock else 0
    stock_used = record.injections_today(t, start) if safety.stock else 0
    room = snack_room(record, safety, t)

    notes = []
    if low or falling:
        notes.append(f"CGM {'bajo' if low else 'bajando'} ({glucose:.0f} mg/dL, {slope:+.1f} mg/dL/min)")
    if anaerobic:
        notes.append("sesión anaeróbica reciente: solo corrección conservadora")

    max_meal = carb_part(event.meal_grams, calc_settings) if event.kind == "meal" else 0.0
    max_anaerobic = (safety.anaerobic_fraction * float(correction_units(glucose, iob, calc_settings))
                     if np.isfinite(glucose) else 0.0)

    allowed, blocked = [], {}
    for a in actions:
        why = None
        if a.dose > 0:
            if event.kind == "alarm":
                why = "alarma: no se inyecta"
            elif event.kind == "meal":
                if (low or falling) and a.dose > max_meal:
                    why = "CGM bajo o bajando: solo el bolo de los carbohidratos"
            else:
                if low or falling:
                    why = "CGM bajo o bajando: sin corrección"
                elif glucose < safety.min_correction_glucose:
                    why = f"CGM bajo {safety.min_correction_glucose:.0f} mg/dL: no hace falta corregir"
                elif since < safety.min_gap_correction:
                    why = f"menos de {safety.min_gap_correction} min desde el último bolo"
                elif anaerobic and (glucose <= safety.anaerobic_threshold or a.dose > max_anaerobic):
                    why = "tras sesión anaeróbica: corrección conservadora"
            if why is None and event.kind != "meal" and iob + a.dose > cap:
                why = f"insulina activa sobre el tope ({cap:.1f} U)"
            if why is None and safety.stock and event.kind != "meal":  # M8: el bolo de una comida nunca se bloquea
                if stock_used + 1 > safety.max_injections_stock:
                    why = f"stock de {safety.max_injections_stock} inyecciones del día agotado"
                elif stock_used + 1 + pending > safety.max_injections_stock:
                    why = f"se reservan {pending} inyecciones para las comidas que faltan"
            elif why is None and event.kind != "meal" and injections + 1 > safety.max_injections_per_day:
                why = f"máximo de {safety.max_injections_per_day} inyecciones al día"
        if why is None and a.carbs > 0 and event.kind != "alarm":
            if extra + a.carbs > safety.extra_carbs_budget_g:
                why = f"presupuesto diario de carbohidratos extra ({safety.extra_carbs_budget_g:g} g)"
            elif room < 1 and not (event.kind == "bedtime" and safety.bedtime_snack_reserved):
                why = f"stock de {safety.max_snacks_per_day} ingestas extra del día"   # la de dormir puede ir aparte
        if why is None:
            allowed.append(a)
        else:
            blocked[a] = why
    return ShieldResult(allowed=allowed, blocked=blocked, notes=notes)


def closest_allowed(action, result):
    """La acción permitida más parecida a ``action`` (misma comida, menos dosis), para la línea base."""
    if action in result.allowed:
        return action
    candidates = [a for a in result.allowed if a.delay == action.delay and a.dose <= action.dose
                  and a.carbs <= action.carbs]
    if not candidates:
        candidates = [a for a in result.allowed if a.dose == 0] or result.allowed
    return max(candidates, key=lambda a: (a.dose, a.carbs))
