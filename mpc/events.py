"""Épocas de decisión del MPC (Propuesta secc. 4; Informe A.2) y su horizonte (Propuesta secc. 7).

| Evento          | Cuándo                                              | Horizonte                         |
|-----------------|-----------------------------------------------------|-----------------------------------|
| ``meal``        | al anunciar una comida (gramos estimados por foto)  | 300 min                           |
| ``pre_exercise``| 30–60 min antes de una sesión planificada           | fin de la sesión + 240 min        |
| ``review``      | cada 30 min («esperar» es una acción)               | 300 min                           |
| ``alarm``       | pronóstico < 70 mg/dL en los próximos 30 min        | 180 min                           |
| ``bedtime``     | a la hora de dormir                                 | hasta la mañana (7:00)            |

Si una sesión de ejercicio empieza dentro del horizonte, el horizonte se alarga hasta el fin
de la sesión + 240 min (para ver la caída posterior), con un máximo de ``horizon_max``.

Con ``MPCConfig.horizon_night`` (decisión M27), la decisión de la hora de dormir y las revisiones
entre la hora de dormir y la de despertar usan ese horizonte en vez del de arriba.
"""

from dataclasses import dataclass, field

import numpy as np

from t1dsim.exercise_hr import ac_to_vo2pct

EVENT_KINDS = ("meal", "pre_exercise", "review", "alarm", "bedtime")
EVENT_LABELS = {"meal": "comida", "pre_exercise": "antes del ejercicio", "review": "revisión",
                "alarm": "alarma de glucosa baja", "bedtime": "hora de dormir"}


@dataclass
class PlannedSession:
    """Sesión de ejercicio planificada (o registrada) con su intensidad en counts/min."""

    t_start: int
    t_end: int
    ac: float | np.ndarray = 0.0
    kind: str = "aerobic"           # "aerobic", "intervals", "strength", "other"

    @property
    def duration(self):
        return int(self.t_end - self.t_start)

    @property
    def mean_ac(self):
        return float(np.mean(np.broadcast_to(np.asarray(self.ac, dtype=float), (max(self.duration, 1),))))

    @property
    def vo2pct(self):
        """Intensidad media en %VO2máx (ec. 12 del artículo)."""
        return float(ac_to_vo2pct(self.mean_ac))

    def profile(self):
        """Intensidad minuto a minuto."""
        return np.broadcast_to(np.asarray(self.ac, dtype=float), (self.duration,)).copy()


@dataclass
class Event:
    """Un evento de decisión."""

    kind: str
    t: int                              # minuto
    meal_grams: float = 0.0             # comida anunciada (estimación por foto)
    session: PlannedSession | None = None
    info: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.kind not in EVENT_KINDS:
            raise ValueError(f"Evento desconocido: {self.kind}")

    @property
    def label(self):
        return EVENT_LABELS[self.kind]


def is_night(tod, cfg):
    """¿La hora del día ``tod`` está entre la hora de dormir y la de despertar?"""
    start, end = cfg.bedtime_tod % 1440, cfg.wake_tod % 1440
    return (start <= tod or tod < end) if start > end else (start <= tod < end)


def horizon_for(event, cfg, tod_now, sessions=()):
    """Horizonte [min] de la decisión."""
    night = getattr(cfg, "horizon_night", None)
    if night is not None and (event.kind == "bedtime" or (event.kind == "review" and is_night(tod_now, cfg))):
        h = night
    elif event.kind == "meal":
        h = cfg.horizon_meal
    elif event.kind == "review":
        h = cfg.horizon_review
    elif event.kind == "alarm":
        h = cfg.horizon_alarm
    elif event.kind == "pre_exercise":
        session = event.session
        h = (session.t_end - event.t + cfg.horizon_after_exercise) if session else cfg.horizon_meal
    else:  # bedtime: hasta la hora de despertar
        h = int((cfg.wake_tod - tod_now) % 1440)
        h = max(h, cfg.horizon_alarm)
    if event.kind != "alarm":
        for s in sessions:  # una sesión dentro del horizonte lo alarga
            if event.t <= s.t_start < event.t + h:
                h = max(h, s.t_end - event.t + cfg.horizon_after_exercise)
    return int(min(h, cfg.horizon_max))
