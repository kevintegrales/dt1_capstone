"""Formato común para días de datos reales (decisión D3).

Cualquier fuente (plataforma propia, HUPA-UCM, datos del artículo) se convierte a
:class:`DayData` con un adaptador. Así, la personalización y la validación no dependen de
dónde vienen los datos. Los tiempos son minutos desde el inicio de la ventana.
"""

from dataclasses import dataclass, field

import numpy as np

from ..inputs import MICRO, build_inputs, meal_ra
from ..params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU

# Peso por defecto si un paciente no lo informa (paciente estándar; decisión D6). El adaptador
# que lo use debe anotarlo en ``info["weight_assumed"] = True``.
DEFAULT_WEIGHT_KG = 70.0


@dataclass
class DayData:
    """Una ventana de datos de un paciente (normalmente 24 h)."""

    name: str
    n_minutes: int
    cgm_t: np.ndarray                 # minutos con lectura real (sin interpolar)
    cgm: np.ndarray                   # mg/dL
    boluses: list                     # [(minuto, U)] insulina rápida registrada
    meals: list                       # [(minuto, gramos)] comidas y rescates registrados
    ub: float | np.ndarray            # basal [μU/min]: constante o una por minuto
    ac: np.ndarray                    # counts/min por minuto (0 fuera de las sesiones)
    weight: float                     # kg
    sessions: list = field(default_factory=list)  # [(inicio, fin, tipo)]
    tod0: float = 0.0                 # hora del día del minuto 0 [min]
    Ib: float | None = None           # insulina basal [μU/mL]; si falta, se calcula desde ub
    valid: bool = True                # marca de calidad de la plataforma (día válido)
    info: dict = field(default_factory=dict)

    @property
    def ub_series(self):
        return np.broadcast_to(np.asarray(self.ub, dtype=float), (self.n_minutes,)).copy()

    @property
    def G0(self):
        """Primera lectura de CGM (glucosa inicial si no hay día previo)."""
        return float(self.cgm[0])

    def meal_arrays(self):
        if not self.meals:
            return np.zeros(0), np.zeros(0)
        t, g = np.array(self.meals, dtype=float).T
        return t, g

    def inputs(self, meal_f=DEFAULT_MEAL_F, meal_tau=DEFAULT_MEAL_TAU):
        """Entradas por minuto del día con los parámetros de comida dados (uno compartido o uno por comida)."""
        t, g = self.meal_arrays()
        f = np.broadcast_to(np.asarray(meal_f, dtype=float), t.shape)
        tau = np.broadcast_to(np.asarray(meal_tau, dtype=float), t.shape)
        ra = meal_ra(self.n_minutes, t, g * 1e3, f, tau) if t.size else None
        u = np.zeros(self.n_minutes)
        for tb, units in self.boluses:
            if 0 <= tb < self.n_minutes:
                u[int(tb)] += units * MICRO
        return build_inputs(self.n_minutes, u=u, ub=self.ub_series, ac=self.ac, ra=ra, tod0=self.tod0)
