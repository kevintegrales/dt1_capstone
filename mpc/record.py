"""Lo que el asesor sabe del paciente: solo lo registrado (nunca el estado interno del modelo).

``PatientRecord`` guarda las dosis, los carbohidratos, las sesiones planificadas y las lecturas
de CGM, y calcula lo que necesitan el escudo y la calculadora: IOB y COB (con la cinética del
propio modelo, :mod:`t1dsim.insulin_carbs`), pendiente del CGM, inyecciones y carbohidratos
extra del día, y sesiones recientes o próximas.
"""

from dataclasses import dataclass, field

import numpy as np

from t1dsim.insulin_carbs import cob_from_meals, iob_from_boluses


@dataclass
class PatientRecord:
    params: dict                         # parámetros del gemelo (k1, k2, k3 para la IOB)
    basal_u_per_day: float               # dosis diaria de basal [U]
    tod0: float = 0.0                    # hora del día del minuto 0
    boluses: list = field(default_factory=list)   # (t, U)
    carbs: list = field(default_factory=list)     # (t, g, kind): "meal", "snack", "pre_exercise", "rescue"
    sessions: list = field(default_factory=list)  # PlannedSession
    cgm: list = field(default_factory=list)       # (t, mg/dL)

    # ------------------------------------------------------------- registrar
    def add_bolus(self, t, units):
        if units > 0:
            self.boluses.append((int(t), float(units)))

    def add_carbs(self, t, grams, kind="meal"):
        if grams > 0:
            self.carbs.append((int(t), float(grams), kind))

    def add_session(self, session):
        self.sessions.append(session)

    def add_cgm(self, t, value):
        if np.isfinite(value):
            self.cgm.append((int(t), float(value)))

    # ------------------------------------------------------------- calcular
    def day_of(self, t, start_tod=0.0):
        """Día del minuto ``t``: calendario (desde medianoche) o desde la hora ``start_tod``."""
        return int(np.floor((self.tod0 + t - start_tod) / 1440.0))

    def tod(self, t):
        return (self.tod0 + t) % 1440.0

    def iob(self, t):
        return iob_from_boluses(t, [(tb, u) for tb, u in self.boluses if tb <= t], self.params)

    def cob(self, t):
        return cob_from_meals(t, [(tm, g) for tm, g, _ in self.carbs if tm <= t])

    def last_bolus_time(self, t):
        past = [tb for tb, _ in self.boluses if tb <= t]
        return max(past) if past else None

    def minutes_since_bolus(self, t):
        last = self.last_bolus_time(t)
        return np.inf if last is None else t - last

    def injections_today(self, t, start_tod=0.0):
        day = self.day_of(t, start_tod)
        return sum(1 for tb, _ in self.boluses if self.day_of(tb, start_tod) == day)

    def extra_carbs_today(self, t):
        """Carbohidratos extra del día (colaciones y pre-ejercicio; sin comidas ni rescates)."""
        day = self.day_of(t)
        return sum(g for tm, g, kind in self.carbs if kind in ("snack", "pre_exercise") and self.day_of(tm) == day)

    def intakes_today(self, t, start_tod=0.0):
        """Ingestas extra del día: colaciones, pre-ejercicio y rescates (sin las comidas)."""
        day = self.day_of(t, start_tod)
        return sum(1 for tm, _, kind in self.carbs if kind != "meal" and self.day_of(tm, start_tod) == day)

    def snacks_today(self, t, start_tod=0.0):
        """Colaciones y carbohidratos antes del ejercicio del día (sin comidas ni rescates)."""
        day = self.day_of(t, start_tod)
        return sum(1 for tm, _, kind in self.carbs if kind not in ("meal", "rescue") and self.day_of(tm, start_tod) == day)

    def low_streak(self, t, threshold, n):
        """¿Las últimas ``n`` lecturas (hasta ``t``) están todas bajo ``threshold``?"""
        last = [v for tc, v in self.cgm if tc <= t][-n:]
        return len(last) == n and all(v < threshold for v in last)

    def pending_meals(self, t, typical_tods, window=90, start_tod=0.0):
        """Comidas típicas (historial) que aún no ocurren en el día que empieza a las ``start_tod``: su
        hora + ``window`` no pasó y no hay una comida registrada a menos de ``window`` minutos de esa
        hora (decisión M29)."""
        rel = (self.tod(t) - start_tod) % 1440     # minutos desde el inicio del día
        day = self.day_of(t, start_tod)
        meals_today = [(self.tod(tm) - start_tod) % 1440 for tm, _, kind in self.carbs
                       if kind == "meal" and self.day_of(tm, start_tod) == day]
        n = 0
        for m in typical_tods:
            m = (m - start_tod) % 1440
            if rel >= m + window:
                continue
            if any(abs(mt - m) <= window for mt in meals_today):
                continue
            n += 1
        return n

    def below_minutes(self, t, threshold=70.0, window=1440, step=5):
        """Minutos de CGM bajo ``threshold`` en los últimos ``window`` minutos (lecturas cada ``step``)."""
        return step * sum(1 for tc, v in self.cgm if t - window < tc <= t and v < threshold)

    def cgm_now(self, t, max_age=20):
        """Última lectura de CGM (si tiene a lo más ``max_age`` minutos)."""
        for tc, value in reversed(self.cgm):
            if tc <= t:
                return value if t - tc <= max_age else np.nan
        return np.nan

    def cgm_slope(self, t, window=30):
        """Pendiente [mg/dL/min] de las lecturas de los últimos ``window`` minutos (mínimos cuadrados)."""
        pts = [(tc, v) for tc, v in self.cgm if t - window <= tc <= t]
        if len(pts) < 2:
            return 0.0
        tt, vv = np.array(pts, dtype=float).T
        if np.ptp(tt) == 0:
            return 0.0
        return float(np.polyfit(tt, vv, 1)[0])

    def upcoming_sessions(self, t, within):
        return [s for s in self.sessions if t <= s.t_start < t + within]

    def recent_sessions(self, t, within):
        """Sesiones que terminaron hace a lo más ``within`` minutos (o siguen en curso)."""
        return [s for s in self.sessions if s.t_start <= t and t - s.t_end <= within]

    def exercised_since_tod(self, t, tod_from):
        """¿Hubo ejercicio hoy desde la hora ``tod_from``?"""
        day = self.day_of(t)
        return any(self.day_of(s.t_start) == day and self.tod(s.t_start) >= tod_from and s.t_start <= t
                   for s in self.sessions)
