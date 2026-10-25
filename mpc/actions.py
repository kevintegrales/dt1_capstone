"""Acciones del MPC (Propuesta secc. 4): dosis × carbohidratos, y en comidas el instante del bolo.

* Dosis de 0 a ``max_dose`` U en pasos del lápiz (1 U por defecto).
* Carbohidratos extra ∈ {0, 10, 15, 20, 30, 45} g, comidos en el minuto del evento.
* En comidas, el bolo se inyecta ahora, en 15 o en 30 min (δ).

Con 11 dosis × 6 porciones hay 66 acciones; en comidas, × 3 instantes = 198. Las acciones con
dosis 0 no dependen de δ, así que se enumeran una sola vez (186 distintas en una comida).
En la alarma solo se eligen carbohidratos (6 acciones).
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True, order=True)
class Action:
    dose: float = 0.0      # U
    carbs: float = 0.0     # g extra
    delay: int = 0         # min hasta el bolo

    @property
    def is_wait(self):
        return self.dose == 0 and self.carbs == 0

    def describe(self):
        parts = []
        if self.dose > 0:
            when = "ahora" if self.delay == 0 else f"en {self.delay} min"
            parts.append(f"inyectar {self.dose:g} U {when}")
        if self.carbs > 0:
            parts.append(f"comer {self.carbs:g} g de carbohidratos")
        return " y ".join(parts) if parts else "esperar (no hacer nada)"


WAIT = Action()


def dose_grid(max_dose, step):
    return np.round(np.arange(0.0, max_dose + 1e-9, step) / step) * step


def enumerate_actions(kind, cfg, max_dose=None):
    """Todas las acciones del evento ``kind`` (antes del escudo)."""
    max_dose = cfg.max_dose if max_dose is None else max_dose
    doses = [0.0] if kind == "alarm" else dose_grid(max_dose, cfg.dose_step)
    carbs = cfg.carb_options
    delays = cfg.delay_options if kind == "meal" else (0,)
    out = []
    for dose in doses:
        for c in carbs:
            for delay in (delays if dose > 0 else (0,)):
                out.append(Action(float(dose), float(c), int(delay)))
    return out
