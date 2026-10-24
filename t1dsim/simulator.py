"""Clase ``Simulator``: la interfaz que usan el gemelo digital, el MPC y el RL (Fase 8).

Un ``Simulator`` maneja ``N`` filas (pacientes o escenarios) que avanzan juntas en el tiempo.
Guarda una «línea de tiempo» de entradas por minuto, donde se escriben los eventos (bolos,
comidas, ejercicio, basal), y el estado actual de cada fila. Operaciones:

* ``reset``: volver al equilibrio basal (o a un estado dado).
* ``add_bolus``, ``add_meal``, ``add_exercise``, ``set_basal``, ``add_perturbation``,
  ``add_anaerobic``, o ``schedule`` con objetos de :mod:`t1dsim.inputs`.
* ``advance(minutos)``: avanza con RK4 (paso de 1 min). Permite pausar para decidir.
* ``get_state`` / ``set_state``: copiar y restaurar todo (rollouts del MPC).
* ``replicate(S)``: copiar cada fila en S escenarios.
* ``observe()``: solo lo que vería el paciente (CGM, IOB, CH activos, hora, ejercicio).
* ``truth()``: lo que el agente no ve (glucosa en sangre, estados internos); solo para evaluar.

Los tiempos son minutos desde el inicio de la simulación (``t = 0`` en ``reset``).
"""

import copy
from dataclasses import dataclass, field

import numpy as np

from .config import VANILLA
from .inputs import MICRO, Bolus, ExerciseSession, Meal, empty_inputs, meal_ra
from .insulin_carbs import cob_from_meals, iob_from_boluses
from .integrate import simulate
from .layout import GLUCOSE_STATES, OPEN_LOOP_STATES, S, STATE_NAMES, U
from .params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, P, from_row, to_matrix
from .sensor import SensorModel, SensorNoise
from .steady_state import initial_states, ub_from_Ib


@dataclass
class EventLog:
    """Eventos de una fila: lo que realmente pasó (``true``) y lo que el paciente registró (``informed``)."""

    boluses: list = field(default_factory=list)          # (t, U)
    meals: list = field(default_factory=list)            # (t, g, f, tau_m, kind)
    sessions: list = field(default_factory=list)         # (t_start, t_end, kind)
    informed_boluses: list = field(default_factory=list)  # (t, U)
    informed_meals: list = field(default_factory=list)    # (t, g, kind)


@dataclass
class SimState:
    """Copia completa del simulador (para ``get_state`` / ``set_state``)."""

    t: int
    x: np.ndarray
    timeline: np.ndarray
    G_hist: np.ndarray
    Gcgm_hist: np.ndarray
    logs: list
    basal: np.ndarray
    noise: list


class Simulator:
    """N pacientes o escenarios que avanzan juntos en el tiempo."""

    GLUCOSE_STATES = GLUCOSE_STATES      # los que corregiría el filtro de Kalman del MPC
    OPEN_LOOP_STATES = OPEN_LOOP_STATES  # insulina y ejercicio: dependen solo de lo registrado

    def __init__(self, params, config=VANILLA, horizon=1440, tod0=0.0, h=1.0, sensor=None, seed=None,
                 fallback=None, method="rk4"):
        self.P = to_matrix(params)
        self.N = self.P.shape[0]
        self.config = config
        self.h = h
        self.method = method  # "rk4" (rápido) u "odeint" (referencia, lento)
        self.tod0 = float(tod0)
        self.sensor = sensor if sensor is not None else SensorModel()
        self.seed = seed
        self.fallback = dict(fallback or {})  # marcas de respaldo por tipo de sesión (Fase 6)
        self._initial_horizon = int(horizon)
        self.reset()

    # ------------------------------------------------------------------ estado
    def reset(self, x0=None, G0=None, ub=None, horizon=None):
        """Vuelve a t = 0 en equilibrio basal (o en el estado ``x0``)."""
        horizon = int(horizon or self._initial_horizon)
        if ub is None:
            ub = ub_from_Ib(self.P[:, P["Ib"]], {k: self.P[:, i] for k, i in P.items()})
        self.basal = np.broadcast_to(np.asarray(ub, dtype=float), (self.N,)).copy()
        self.t = 0
        self.timeline = np.repeat(empty_inputs(horizon, self.tod0)[None], self.N, axis=0)
        self.timeline[:, :, U["ub"]] = self.basal[:, None]
        self.x = (np.atleast_2d(np.asarray(x0, dtype=float)).copy() if x0 is not None
                  else initial_states(self.P, ub=self.basal, G0=G0))
        if self.x.shape[0] == 1 and self.N > 1:
            self.x = np.repeat(self.x, self.N, axis=0)
        self.G_hist = np.full((self.N, horizon + 1), np.nan)
        self.Gcgm_hist = np.full((self.N, horizon + 1), np.nan)
        self.G_hist[:, 0] = self.x[:, S["Q1"]] / self.P[:, P["Vg"]]
        self.Gcgm_hist[:, 0] = self.x[:, S["Gcgm"]]
        self.logs = [EventLog() for _ in range(self.N)]
        seeds = (np.random.SeedSequence(self.seed).spawn(self.N))
        self.noise = [SensorNoise(self.sensor, np.random.default_rng(s)) for s in seeds]
        return self

    @property
    def horizon(self):
        return self.timeline.shape[1]

    def _ensure(self, t_end):
        """Alarga la línea de tiempo si un evento o un avance va más allá del horizonte."""
        if t_end <= self.horizon:
            return
        old = self.horizon
        new = max(t_end, 2 * old)
        extra = np.repeat(empty_inputs(new - old, self.tod0 + old)[None], self.N, axis=0)
        extra[:, :, U["ub"]] = self.timeline[:, -1:, U["ub"]]
        for i, log in enumerate(self.logs):  # las comidas siguen apareciendo en el tramo nuevo
            if log.meals:
                t, g, f, tau, _ = zip(*log.meals)
                extra[i, :, U["Ra"]] = meal_ra(new - old, t, np.array(g) * 1e3, np.array(f), np.array(tau),
                                               start=old)
        self.timeline = np.concatenate([self.timeline, extra], axis=1)
        pad = np.full((self.N, new - old), np.nan)
        self.G_hist = np.concatenate([self.G_hist, pad], axis=1)
        self.Gcgm_hist = np.concatenate([self.Gcgm_hist, pad.copy()], axis=1)

    def _rows(self, rows):
        if rows is None:
            return np.arange(self.N)
        return np.atleast_1d(np.asarray(rows, dtype=int))

    # ------------------------------------------------------------------ eventos
    def add_bolus(self, t, units, rows=None, informed_units=None):
        """Bolo de ``units`` U en el minuto ``t`` (pulso de 1 minuto en x1)."""
        t = int(t)
        self._ensure(t + 1)
        rows = self._rows(rows)
        units = np.broadcast_to(np.asarray(units, dtype=float), rows.shape)
        informed = units if informed_units is None else np.broadcast_to(np.asarray(informed_units, float), rows.shape)
        for r, dose, inf in zip(rows, units, informed):
            self.timeline[r, t, U["u"]] += dose * MICRO
            self.logs[r].boluses.append((t, float(dose)))
            if inf > 0:
                self.logs[r].informed_boluses.append((t, float(inf)))

    def add_meal(self, t, grams, f=DEFAULT_MEAL_F, tau_m=DEFAULT_MEAL_TAU, rows=None, informed_grams=None,
                 kind="meal"):
        """Comida (o rescate) de ``grams`` g de carbohidratos en el minuto ``t``."""
        t = int(t)
        self._ensure(t + 1)
        rows = self._rows(rows)
        grams = np.broadcast_to(np.asarray(grams, dtype=float), rows.shape)
        f = np.broadcast_to(np.asarray(f, dtype=float), rows.shape)
        tau_m = np.broadcast_to(np.asarray(tau_m, dtype=float), rows.shape)
        informed = grams if informed_grams is None else np.broadcast_to(np.asarray(informed_grams, float), rows.shape)
        n = self.horizon - t
        for r, g, fr, tau, inf in zip(rows, grams, f, tau_m, informed):
            self.timeline[r, t:, U["Ra"]] += meal_ra(n, [t], [g * 1e3], [fr], [tau], start=t)
            self.logs[r].meals.append((t, float(g), float(fr), float(tau), kind))
            if inf > 0:
                self.logs[r].informed_meals.append((t, float(inf), kind))

    def add_exercise(self, t_start, t_end, ac, rows=None, kind="aerobic"):
        """Sesión de ejercicio entre ``t_start`` y ``t_end`` con intensidad ``ac`` [counts/min] (número o perfil)."""
        a, b = int(t_start), int(t_end)
        self._ensure(b)
        rows = self._rows(rows)
        profile = np.broadcast_to(np.asarray(ac, dtype=float), (b - a,))
        for r in rows:
            self.timeline[r, a:b, U["AC"]] += profile
            self.logs[r].sessions.append((a, b, kind))

    def set_basal(self, ub, t_from=None, rows=None):
        """Cambia la basal [μU/min] desde ``t_from`` (por defecto, desde ahora)."""
        t_from = self.t if t_from is None else int(t_from)
        rows = self._rows(rows)
        ub = np.broadcast_to(np.asarray(ub, dtype=float), rows.shape)
        for r, value in zip(rows, ub):
            self.timeline[r, t_from:, U["ub"]] = value

    def add_perturbation(self, t_start, t_end, d, rows=None):
        """Perturbación aditiva ``d`` [mg/kg/min] en dQ1/dt (la usa el filtro de Kalman del MPC)."""
        a, b = int(t_start), int(t_end)
        self._ensure(b)
        rows = self._rows(rows)
        self.timeline[rows, a:b, U["d"]] += np.asarray(d, dtype=float)

    def add_anaerobic(self, t_start, t_end, A, T, rows=None, tail_hours=8.0):
        """Residuo anaeróbico (Fase 7): escalón ``A`` [mg/dL] en la sesión que decae con escala ``T`` [min]."""
        from .anaerobic import residual_shape

        a, b = int(t_start), int(t_end)
        stop = b + int(tail_hours * 60)
        self._ensure(stop)
        rows = self._rows(rows)
        minutes = np.arange(a, stop)
        A = np.broadcast_to(np.asarray(A, dtype=float), rows.shape)
        T = np.broadcast_to(np.asarray(T, dtype=float), rows.shape)
        for r, amp, scale in zip(rows, A, T):
            self.timeline[r, a:stop, U["ran"]] += residual_shape(minutes, a, b, amp, scale)

    def schedule(self, events, rows=None):
        """Agrega una lista de eventos (:class:`Bolus`, :class:`Meal`, :class:`ExerciseSession`)."""
        for ev in events:
            if isinstance(ev, Bolus):
                self.add_bolus(ev.t, ev.units, rows=rows)
            elif isinstance(ev, Meal):
                self.add_meal(ev.t, ev.grams, f=ev.f, tau_m=ev.tau_m, rows=rows, kind=ev.kind)
            elif isinstance(ev, ExerciseSession):
                self.add_exercise(ev.t_start, ev.t_end, ev.ac, rows=rows, kind=ev.kind)
            else:
                raise TypeError(f"Evento no reconocido: {ev!r}")

    # ------------------------------------------------------------------ avanzar
    def advance(self, minutes):
        """Avanza ``minutes`` minutos con RK4. Devuelve el :class:`~t1dsim.integrate.SimResult` del tramo."""
        minutes = int(minutes)
        if minutes <= 0:
            return None
        t0, t1 = self.t, self.t + minutes
        self._ensure(t1)
        res = simulate(self.x, self.P, self.timeline[:, t0:t1], self.config, method=self.method, h=self.h,
                       save_every=minutes)
        self.x = res.final.copy()
        self.G_hist[:, t0 + 1:t1 + 1] = res.G[:, 1:]
        self.Gcgm_hist[:, t0 + 1:t1 + 1] = res.Gcgm[:, 1:]
        self.t = t1
        return res

    def advance_to(self, t):
        """Avanza hasta el minuto ``t``."""
        return self.advance(int(t) - self.t)

    # ------------------------------------------------------------------ copiar
    def get_state(self):
        """Copia completa (estado, entradas futuras, historia, registros y ruido del sensor)."""
        return SimState(t=self.t, x=self.x.copy(), timeline=self.timeline.copy(), G_hist=self.G_hist.copy(),
                        Gcgm_hist=self.Gcgm_hist.copy(), logs=copy.deepcopy(self.logs), basal=self.basal.copy(),
                        noise=copy.deepcopy(self.noise))

    def set_state(self, state):
        """Restaura una copia hecha con :meth:`get_state`."""
        self.t = state.t
        self.x = state.x.copy()
        self.timeline = state.timeline.copy()
        self.G_hist = state.G_hist.copy()
        self.Gcgm_hist = state.Gcgm_hist.copy()
        self.logs = copy.deepcopy(state.logs)
        self.basal = state.basal.copy()
        self.noise = copy.deepcopy(state.noise)

    def select(self, rows):
        """Nuevo simulador con solo algunas filas (copias independientes)."""
        rows = self._rows(rows)
        new = copy.copy(self)
        new.P = self.P[rows].copy()
        new.N = len(rows)
        new.x = self.x[rows].copy()
        new.timeline = self.timeline[rows].copy()
        new.G_hist = self.G_hist[rows].copy()
        new.Gcgm_hist = self.Gcgm_hist[rows].copy()
        new.basal = self.basal[rows].copy()
        new.logs = [copy.deepcopy(self.logs[r]) for r in rows]
        new.noise = [copy.deepcopy(self.noise[r]) for r in rows]
        new.fallback = dict(self.fallback)
        return new

    def replicate(self, n_scenarios):
        """Copia cada fila ``n_scenarios`` veces: la fila i pasa a ser las filas i·S … i·S + S - 1."""
        return self.select(np.repeat(np.arange(self.N), int(n_scenarios)))

    def set_params(self, params, rows=None):
        """Reemplaza los parámetros de algunas filas (p. ej. escenarios con parámetros muestreados)."""
        rows = self._rows(rows)
        self.P[rows] = to_matrix(params, n=len(rows))

    # ------------------------------------------------------------------ mirar
    @property
    def G(self):
        """Glucosa en sangre actual [mg/dL] de cada fila."""
        return self.x[:, S["Q1"]] / self.P[:, P["Vg"]]

    def params(self, row=0):
        return from_row(self.P[row])

    def cgm_history(self, minutes=180, rows=None):
        """Lecturas de CGM (con retardo y ruido) de los últimos ``minutes`` minutos.

        Devuelve ``(tiempos, lecturas)``: lecturas tiene forma (filas, n_lecturas), NaN si faltan.
        """
        rows = self._rows(rows)
        dt = self.sensor.sample_min
        t_last = (self.t // dt) * dt
        times = np.arange(max(0, t_last - minutes + dt), t_last + 1, dt)
        base = self.Gcgm_hist if self.sensor.delay else self.G_hist
        values = np.vstack([self.noise[r].read(base[r], times) for r in rows])
        return times, values

    def observe(self, cgm_minutes=180, rows=None):
        """Lo que vería el paciente (y por lo tanto el agente o el MPC) en el minuto actual."""
        rows = self._rows(rows)
        times, cgm = self.cgm_history(cgm_minutes, rows)
        obs = {
            "t": self.t,
            "time_of_day": (self.tod0 + self.t) % 1440.0,
            "cgm_times": times,
            "cgm": cgm,
            "iob": np.empty(len(rows)),
            "cob": np.empty(len(rows)),
            "last_bolus_min_ago": np.full(len(rows), np.inf),
            "recent_sessions": [],
            "planned_sessions": [],
        }
        for j, r in enumerate(rows):
            log = self.logs[r]
            p = self.params(r)
            past_boluses = [(t, u) for t, u in log.informed_boluses if t <= self.t]
            obs["iob"][j] = iob_from_boluses(self.t, past_boluses, p)
            obs["cob"][j] = cob_from_meals(self.t, [(t, g) for t, g, _ in log.informed_meals if t <= self.t])
            if past_boluses:
                obs["last_bolus_min_ago"][j] = self.t - max(t for t, _ in past_boluses)
            obs["recent_sessions"].append([s for s in log.sessions if s[0] <= self.t and s[1] >= self.t - 1440])
            obs["planned_sessions"].append([s for s in log.sessions if s[0] > self.t])
        return obs

    def truth(self, rows=None):
        """Variables ocultas (solo para evaluar, nunca para el agente)."""
        rows = self._rows(rows)
        state = {name: self.x[rows, i].copy() for i, name in enumerate(STATE_NAMES)}
        return {"t": self.t, "G": self.G[rows], "G_hist": self.G_hist[rows, :self.t + 1],
                "Gcgm_hist": self.Gcgm_hist[rows, :self.t + 1], "state": state}

    def fallback_active(self, session_type):
        """¿Hay que usar la regla conservadora para este tipo de sesión? (marcas de la Fase 6)."""
        return bool(self.fallback.get(session_type, False))

    # ------------------------------------------------------------------ reconstruir
    @classmethod
    def from_history(cls, params, day, until=None, meal_f=DEFAULT_MEAL_F, meal_tau=DEFAULT_MEAL_TAU,
                     config=VANILLA, horizon_after=600, sensor=None, seed=None, G0=None):
        """Reconstrucción por simulación: el estado «de ahora» a partir de lo registrado.

        Parte del equilibrio basal al inicio de ``day`` (con G0 = primera lectura de CGM) y
        simula con las entradas registradas hasta el minuto ``until`` (por defecto, el final).
        El simulador queda en ``t = until`` con los efectos que siguen activos (insulina,
        ejercicio, comidas que aún se absorben) ya cargados hacia adelante. Se recomienda una
        historia de 24 a 48 h: lo que pasó antes se disipa (prueba API de convergencia).
        """
        until = day.n_minutes if until is None else int(until)
        sim = cls(params, config=config, horizon=until + horizon_after, tod0=day.tod0, sensor=sensor, seed=seed)
        ub = day.ub_series
        sim.reset(ub=ub[0], G0=day.G0 if G0 is None else G0)
        sim.timeline[:, :day.n_minutes, U["ub"]] = ub
        sim.timeline[:, day.n_minutes:, U["ub"]] = ub[-1]
        sim.timeline[:, :day.n_minutes, U["AC"]] += day.ac
        f = np.broadcast_to(np.asarray(meal_f, float), (len(day.meals),))
        tau = np.broadcast_to(np.asarray(meal_tau, float), (len(day.meals),))
        for (t, g), fj, tj in zip(day.meals, f, tau):
            if t < until:
                sim.add_meal(t, g, f=fj, tau_m=tj)
        for t, units in day.boluses:
            if t < until:
                sim.add_bolus(t, units)
        for start, end, kind in day.sessions:
            for log in sim.logs:
                log.sessions.append((int(start), int(end), kind))
        sim.advance_to(until)
        return sim
