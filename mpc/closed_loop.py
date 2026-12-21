"""Un día en lazo cerrado: el paciente del mundo de prueba sigue las recomendaciones de una estrategia.

Cada 5 minutos el paciente «real» (:class:`~t1dsim.simulator.Simulator` con los efectos del
mundo de prueba y su sensor) avanza, se lee su CGM y la estrategia lo recibe junto con la
intensidad del ejercicio medida por el reloj. Si hay un evento, la estrategia decide y el
paciente cumple: se inyecta en t + δ y come los carbohidratos indicados.

Eventos, por prioridad: comida anunciada, alarma, pre-ejercicio (45 min antes), hora de dormir
y revisión cada 30 min. Por defecto la comida se anuncia al comerla (con la foto); con
``announce_lead`` se anuncia antes y el bolo puede ser un pre-bolo (decisión M25). El día va de 6:00 a 6:00 (incluye la noche). La misma semilla genera
el mismo día (comidas, error de la foto, ejercicio real, ruido del sensor) para todas las
estrategias (Informe 5.4: «en los mismos escenarios»).

Con ``oracle_info=True`` (experimento del gemelo oráculo) la estrategia recibe lo que de verdad
pasa: los gramos reales y la absorción de cada comida, y la sesión de ejercicio real.
"""

from dataclasses import dataclass, field, replace

import numpy as np

from t1dsim.config import ModelConfig
from t1dsim.exercise_hr import vo2pct_to_ac
from t1dsim.inputs import ub_from_daily_basal
from t1dsim.layout import U
from t1dsim.metrics import glycemic_metrics
from t1dsim.simulator import Simulator
from t1dsim.test_world import TEST_SENSOR

from .actions import Action
from .events import Event, PlannedSession

SESSION_TYPES = ("none", "aerobic_low", "aerobic_high", "intervals", "strength")
SESSION_LABELS = {"none": "sin ejercicio", "aerobic_low": "aeróbico < 80 %", "aerobic_high": "aeróbico ≥ 80 %",
                  "intervals": "intervalos", "strength": "fuerza"}
DAY_START_TOD = 360.0      # 6:00
BEDTIME_TOD = 22.5 * 60    # 22:30
TICK = 5                   # min entre lecturas de CGM
PRE_EXERCISE_LEAD = 45     # min antes de la sesión
MISSING_RECALL = 180       # min: la persona recuerda una comida sin registrar hasta este tiempo después
SNACK_TAU = 30.0           # min: absorción real de colaciones y carbohidratos pre-ejercicio
# Comidas: (hora mínima, hora máxima, fracción de los carbohidratos del día)
MEAL_SLOTS = ((7.0, 8.0, 0.25), (13.0, 14.0, 0.40), (19.5, 20.5, 0.35))


@dataclass
class MealPlan:
    t: int
    grams_true: float
    grams_announced: float
    f: float
    tau: float
    own_bolus: float = 0.0        # U que la persona se pone por su cuenta (solo comidas sin registrar)


@dataclass
class DayPlan:
    session_type: str
    meals: list
    planned: list                 # PlannedSession que conoce la estrategia
    actual: list                  # PlannedSession que hace el paciente
    anaerobic: list               # (A, T) por sesión real (0 si no aplica)
    seed: int
    hidden_snacks: list = field(default_factory=list)   # (minuto, g): colaciones sin anunciar ni bolo
    unlogged: list = field(default_factory=list)        # MealPlan que se comen y no se registran (fase 4)
    n_minutes: int = 1440
    tod0: float = DAY_START_TOD
    bedtime: int = int(BEDTIME_TOD - DAY_START_TOD)


def _t(hour):
    return int(round((hour * 60 - DAY_START_TOD) / TICK) * TICK)


def make_day_plan(rng, patient, session_type, seed=0, photo_sd=0.25, intensity_sd=0.15, duration_sd=0.15):
    """Un día aleatorio: 3 comidas y, según ``session_type``, una sesión después de una comida."""
    meals = []
    for lo, hi, frac in MEAL_SLOTS:
        grams = patient.daily_carbs * frac * float(np.exp(rng.normal(0.0, 0.2)))
        announced = 5.0 * round(grams * float(np.exp(rng.normal(0.0, photo_sd))) / 5.0)
        meals.append(MealPlan(t=_t(rng.uniform(lo, hi)), grams_true=round(grams, 1), grams_announced=max(announced, 5.0),
                              f=float(rng.uniform(0.8, 1.0)), tau=float(np.clip(40 * np.exp(rng.normal(0, 0.25)), 20, 90))))
    planned, actual, anaerobic = [], [], []
    if session_type != "none":
        after = meals[int(rng.integers(0, 3))]
        start = int(after.t + TICK * round(rng.uniform(60, 120) / TICK))
        if session_type == "aerobic_low":
            pct, dur, kind = rng.uniform(45, 65), rng.uniform(40, 60), "aerobic"
        elif session_type == "aerobic_high":
            pct, dur, kind = rng.uniform(80, 90), rng.uniform(30, 45), "aerobic"
        elif session_type == "intervals":
            pct, dur, kind = None, rng.uniform(30, 40), "intervals"
        else:
            pct, dur, kind = 35.0, rng.uniform(45, 60), "strength"
        dur = int(dur)
        if pct is None:  # 2 min al 90 % y 2 min al 40 %
            prof = np.where((np.arange(dur) // 2) % 2 == 0, vo2pct_to_ac(90.0), vo2pct_to_ac(40.0))
        else:
            prof = np.full(dur, float(vo2pct_to_ac(pct)))
        planned.append(PlannedSession(start, start + dur, prof, kind))
        real_dur = max(10, int(round(dur * np.exp(rng.normal(0, duration_sd)))))
        real = np.interp(np.linspace(0, dur - 1, real_dur), np.arange(dur), prof) * float(np.exp(rng.normal(0, intensity_sd)))
        actual.append(PlannedSession(start, start + real_dur, real, kind))
        if kind == "intervals":
            anaerobic.append((float(rng.uniform(20, 60)), float(rng.uniform(30, 120))))
        elif kind == "strength":
            anaerobic.append((float(rng.uniform(10, 40)), float(rng.uniform(30, 120))))
        else:
            anaerobic.append((0.0, 60.0))
    return DayPlan(session_type=session_type, meals=meals, planned=planned, actual=actual, anaerobic=anaerobic,
                   seed=seed)


# Sesión típica de cada tipo (punto medio de los rangos de make_day_plan): (%VO2máx o None = intervalos, minutos)
TYPICAL_SESSION = {"aerobic_low": (55.0, 50), "aerobic_high": (85.0, 37), "intervals": (None, 35),
                   "strength": (35.0, 52), "aerobic": (70.0, 44)}


def _profile(pct, dur):
    if pct is None:  # 2 min al 90 % y 2 min al 40 %
        return np.where((np.arange(dur) // 2) % 2 == 0, vo2pct_to_ac(90.0), vo2pct_to_ac(40.0))
    return np.full(dur, float(vo2pct_to_ac(pct)))


def announced_session(session, session_type, info):
    """Lo que la persona anuncia de la sesión. ``info``: None (todo: hora, duración, tipo e intensidad),
    ``"hora_tipo"`` (hora y tipo; la duración y la intensidad son las típicas del tipo) o ``"hora_tipo3"`` (hora y
    solo aeróbico/intervalos/fuerza: del aeróbico no se sabe si es suave o intenso)."""
    if info is None or session_type == "none":
        return session
    key = "aerobic" if info == "hora_tipo3" and session.kind == "aerobic" else session_type
    pct, dur = TYPICAL_SESSION[key]
    return PlannedSession(session.t_start, session.t_start + dur, _profile(pct, dur), session.kind)


def deviate_session(plan, kind, rng):
    """El mismo día, pero la sesión real no sigue lo anunciado: ``"no_ocurre"``, ``"se_atrasa"`` (60–120 min) o
    ``"se_adelanta"`` (45–75 min). Lo que conoce la estrategia (``plan.planned``) no cambia."""
    if kind is None or not plan.actual:
        return plan
    if kind == "no_ocurre":
        actual, anaerobic = [], []
    else:
        shift = TICK * round(rng.uniform(60, 120) / TICK) if kind == "se_atrasa" else -TICK * round(rng.uniform(45, 75) / TICK)
        actual = [PlannedSession(int(max(TICK, s.t_start + shift)), int(max(TICK, s.t_start + shift)) + s.duration, s.ac, s.kind)
                  for s in plan.actual]
        anaerobic = plan.anaerobic
    return DayPlan(session_type=plan.session_type, meals=plan.meals, planned=plan.planned, actual=actual,
                   anaerobic=anaerobic, seed=plan.seed, hidden_snacks=plan.hidden_snacks, unlogged=plan.unlogged,
                   n_minutes=plan.n_minutes, tod0=plan.tod0, bedtime=plan.bedtime)


WAKE_BELOW = 54.0      # mg/dL: hipoglucemia de nivel 2…
WAKE_MINUTES = 20      # …durante 20 min despierta a la persona (pruebas finales; METAS.md, sección 3)


def shift_bedtime(plan, bedtime_tod):
    """El mismo día con otra hora de dormir (minutos desde medianoche, p. ej. 23:30 = 1410)."""
    return replace(plan, bedtime=int(TICK * round((bedtime_tod - plan.tod0) / TICK)))


def add_afternoon_meal(plan, rng, frac=0.12):
    """El mismo día con una cuarta comida registrada a media tarde (16:30–17:30): se lleva ``frac`` de los
    carbohidratos del día y las otras tres se achican en la misma proporción (personalización, T12)."""
    total = sum(m.grams_true for m in plan.meals)
    if not plan.meals or total <= 0:
        return plan
    meals = [replace(m, grams_true=round(m.grams_true * (1 - frac), 1),
                     grams_announced=max(5.0, 5.0 * round(m.grams_announced * (1 - frac) / 5.0))) for m in plan.meals]
    grams = frac * total
    t = _t(rng.uniform(16.5, 17.5))
    while any(m.t == t for m in meals):
        t += TICK
    meals.append(MealPlan(t=t, grams_true=round(grams, 1), grams_announced=max(5.0, 5.0 * round(grams / 5.0)),
                          f=float(rng.uniform(0.8, 1.0)), tau=float(np.clip(40 * np.exp(rng.normal(0, 0.25)), 20, 90))))
    return replace(plan, meals=sorted(meals, key=lambda m: m.t))


def irregular_meals(plan, rng, skip=0.12, shift_sd=40.0, max_shift=120.0):
    """El mismo día con comidas menos regulares: cada una se corre (normal, ``shift_sd`` min) y puede no ocurrir.

    Los días del mundo de prueba tienen 3 comidas siempre y a horas casi fijas; en los datos reales la comida cae
    en su ventana habitual (de 2 a 3 h de ancho) solo el 65–80 % de los días (``resultados/gemelo_datos_reales/resultados_ventanas.md``).
    El ejercicio no se mueve.
    """
    meals = []
    for m in plan.meals:
        shift = float(np.clip(rng.normal(0.0, shift_sd), -max_shift, max_shift)) if shift_sd > 0 else 0.0
        gone = rng.random() < skip
        if not gone:
            t = int(np.clip(TICK * round((m.t + shift) / TICK), TICK, plan.n_minutes - 120))
            meals.append(MealPlan(t=t, grams_true=m.grams_true, grams_announced=m.grams_announced, f=m.f, tau=m.tau))
    taken = set()
    for m in sorted(meals, key=lambda m: m.t):   # dos comidas no se anuncian en el mismo minuto
        while m.t in taken:
            m.t += TICK
        taken.add(m.t)
    return DayPlan(session_type=plan.session_type, meals=sorted(meals, key=lambda m: m.t), planned=plan.planned,
                   actual=plan.actual, anaerobic=plan.anaerobic, seed=plan.seed, hidden_snacks=plan.hidden_snacks,
                   n_minutes=plan.n_minutes, tod0=plan.tod0, bedtime=plan.bedtime)


@dataclass
class DayOutcome:
    strategy: str
    session_type: str
    metrics: dict
    G: np.ndarray                  # glucosa en sangre + residuo, por minuto
    cgm_t: np.ndarray
    cgm: np.ndarray
    decisions: list = field(default_factory=list)   # dict por decisión
    insulin_bolus: float = 0.0
    carbs_extra: float = 0.0
    injections: int = 0
    intakes: int = 0               # ingestas extra (colaciones, pre-ejercicio y rescates)
    events: object = None          # EventLog del paciente: lo que de verdad comió e inyectó
    missing_alarms: list = field(default_factory=list)   # (minuto, ¿había algo sin registrar?) de la alarma de registro
    ac: np.ndarray | None = None   # counts/min por minuto (lo que mide el reloj)
    planned: list = field(default_factory=list)   # (inicio, fin) de las sesiones anunciadas
    bedtime: int = int(BEDTIME_TOD - DAY_START_TOD)  # minuto de la hora de dormir del día


class SimWorld:
    """El paciente «real» del mundo de prueba: el modelo de Deichmann con los efectos que el gemelo no conoce.

    :func:`run_day` solo usa esta interfaz (leer el CGM, la actividad del reloj, inyectar, dar
    carbohidratos y cerrar el día), así que el paciente puede ser otro modelo
    (:class:`mpc.uva_padova.UVAPadovaWorld`).
    """

    def __init__(self, patient, real_params, plan, config=None, sensor=TEST_SENSOR):
        config = config or ModelConfig.test_world()
        self.sim = Simulator(real_params, config=config, horizon=plan.n_minutes + 60, tod0=plan.tod0, sensor=sensor,
                             seed=plan.seed)
        self.sim.reset(ub=ub_from_daily_basal(patient.basal_u_per_day))
        for m in plan.meals:
            self.sim.add_meal(m.t, m.grams_true, f=m.f, tau_m=m.tau)
        for m in getattr(plan, "unlogged", ()):
            self.sim.add_meal(m.t, m.grams_true, f=m.f, tau_m=m.tau, kind="unlogged")
            if m.own_bolus > 0:
                self.sim.add_bolus(m.t, m.own_bolus)
        for t_snack, grams in plan.hidden_snacks:
            self.sim.add_meal(t_snack, grams, f=1.0, tau_m=SNACK_TAU, kind="hidden_snack")
        for s, (A, T) in zip(plan.actual, plan.anaerobic):
            self.sim.add_exercise(s.t_start, s.t_end, s.profile(), kind=s.kind)
            if A:
                self.sim.add_anaerobic(s.t_start, s.t_end, A, T)

    def read(self, t):
        """Avanza hasta ``t`` y devuelve la lectura del CGM."""
        self.sim.advance_to(t)
        return float(self.sim.noise[0].read(self.sim.Gcgm_hist[0], [t])[0])

    def ac(self, t0, t1):
        """Intensidad medida por el reloj entre ``t0`` y ``t1`` [counts/min]."""
        return self.sim.timeline[0, t0:t1, U["AC"]].copy()

    def add_bolus(self, t, units):
        self.sim.add_bolus(t, units)

    def add_carbs(self, t, grams, tau, kind):
        self.sim.add_meal(t, grams, f=1.0, tau_m=tau, kind=kind)

    def blood(self, t):
        """Glucosa en sangre (más el residuo anaeróbico) en el minuto ``t``, ya simulado [mg/dL]."""
        t = int(t)
        return float(self.sim.G_hist[0, t] + (self.sim.timeline[0, t - 1, U["ran"]] if t > 0 else 0.0))

    def finish(self, n):
        """(glucosa en sangre por minuto, registro de eventos, actividad por minuto) del día."""
        self.sim.advance_to(n)
        G = self.sim.G_hist[0, :n + 1].copy()
        ran = self.sim.timeline[0, :n, U["ran"]]
        G[1:] += ran
        G[0] += ran[0]
        return G, self.sim.logs[0], self.sim.timeline[0, :n, U["AC"]].copy()


def run_day(patient, real_params, strategy, plan, config=None, sensor=TEST_SENSOR, keep_decisions=False,
            announce_lead=0, world=None, oracle_info=False, quiet_night=False, session_lead=None, session_info=None,
            night_alarms=True, spontaneous_wake=False):
    """Simula un día con ``strategy`` sobre el paciente con parámetros ``real_params``.

    ``announce_lead`` [min]: cuánto antes de comer se anuncia cada comida (0 = al comer).
    ``world``: otro paciente «real» con la interfaz de :class:`SimWorld` (si se da, ``real_params``,
    ``config`` y ``sensor`` no se usan).
    ``oracle_info``: la estrategia conoce las comidas reales (gramos, f, τm) y la sesión real.
    ``quiet_night``: después de la hora de dormir no hay revisiones (la persona duerme); solo la despierta una alarma.
    ``session_lead`` [min]: cuándo se anuncia la sesión de ejercicio. ``None``: al empezar el día (planificada);
    un número: tantos minutos antes de empezar (el evento «antes del ejercicio» ocurre solo si la sesión ya se
    anunció 45 min antes); ``"nunca"``: no se anuncia y la estrategia solo ve la actividad que mide el reloj.
    ``night_alarms``: con ``False``, después de la hora de dormir no hay alarmas (nadie despierta a la persona).
    ``spontaneous_wake``: de noche, si la glucosa en sangre lleva ``WAKE_MINUTES`` bajo ``WAKE_BELOW`` mg/dL, la
    persona despierta sola y come el rescate de su regla, con o sin alarma (pruebas finales). Cuenta como alarma.
    """
    world = world or SimWorld(patient, real_params, plan, config, sensor)
    lead = int(TICK * round(announce_lead / TICK))
    meals_at = {max(0, m.t - lead): m for m in plan.meals}   # minuto del anuncio -> comida
    known = plan.actual if oracle_info else [announced_session(s, plan.session_type, session_info) for s in plan.planned]
    if session_lead is None:
        at_start, later = known, {}
    elif session_lead == "nunca":
        at_start, later = [], {}
    else:
        at_start = []
        later = {max(0, int(TICK * round((s.t_start - float(session_lead)) / TICK))): s for s in known}
    pre_at = {}
    for s in known:
        tp = int(TICK * round((s.t_start - PRE_EXERCISE_LEAD) / TICK))
        if any(sv is s for sv in at_start) or any(sv is s and ta <= tp for ta, sv in later.items()):
            pre_at[tp] = s

    first = world.read(0)
    if hasattr(strategy, "estimator"):
        strategy.start(plan.tod0, at_start, G0=first)
    else:
        strategy.start(plan.tod0, at_start)

    decisions, cgm_t, cgm = [], [], []
    missing, unlogged = [], list(getattr(plan, "unlogged", ()))
    insulin = carbs = 0.0
    injections = intakes = 0
    low_minutes, last_wake = 0, -10 ** 6
    for t in range(0, plan.n_minutes + 1, TICK):
        y = world.read(t)
        cgm_t.append(t)
        cgm.append(y)
        ac = world.ac(t - TICK, t) if t > 0 else None
        strategy.observe(t, y, ac)
        if t >= plan.n_minutes:
            break
        if spontaneous_wake and t > plan.bedtime:
            low_minutes = low_minutes + TICK if world.blood(t) < WAKE_BELOW else 0
            if low_minutes >= WAKE_MINUTES and t - last_wake >= WAKE_MINUTES:
                grams = float(strategy.calc.rescue_grams)
                a = Action(0.0, grams, 0)
                world.add_carbs(t, grams, strategy.calc.rescue_tau, "rescue")
                strategy.applied(Event("alarm", t), a)
                carbs += grams
                intakes += 1
                low_minutes, last_wake = 0, t
                decisions.append({"t": t, "evento": "alarm", "dosis": 0.0, "carbohidratos": grams, "instante": 0,
                                  "certificada": None, "respaldo": False, "cota_hipo": None, "segundos": 0.0,
                                  "espontaneo": True})
                continue
        if t in later:
            strategy.announce_session(t, later[t])
        event = None
        if t in meals_at:
            meal = meals_at[t]
            if oracle_info:
                strategy.announce_meal(t, meal.grams_true, t_meal=meal.t, f=meal.f, tau=meal.tau)
            else:
                strategy.announce_meal(t, meal.grams_announced, t_meal=meal.t)
            grams = meal.grams_true if oracle_info else meal.grams_announced
            event = Event("meal", t, meal_grams=grams, info={"t_meal": meal.t})
        elif (night_alarms or t <= plan.bedtime) and strategy.wants_alarm(t):
            event = Event("alarm", t)
        elif strategy.missing_record_alarm(t):   # «¿comiste algo que no registraste?» (fase 4)
            late = [m for m in unlogged if 0 <= t - m.t <= MISSING_RECALL]
            missing.append((t, bool(late)))
            if late:                              # la persona lo confirma y lo registra con su hora (y su bolo)
                meal = late[0]
                unlogged.remove(meal)
                strategy.report_late(t, meal)
                event = Event("meal", t, meal_grams=meal.grams_announced, info={"t_meal": meal.t, "tardia": True})
        elif t in pre_at:
            event = Event("pre_exercise", t, session=pre_at[t])
        elif t == plan.bedtime:
            event = Event("bedtime", t)
        elif t % 30 == 0 and t > 0:
            event = Event("review", t)
        if event is None and t % 30 == 0 and t > 0 and t != plan.bedtime and t not in meals_at and t not in pre_at:
            event = Event("review", t)      # una alarma de registro sin confirmar no quita la revisión
        if quiet_night and event is not None and event.kind == "review" and t > plan.bedtime:
            event = None                    # la persona duerme: nadie le pide corregir ni comer
        if event is None:
            continue
        dec = strategy.decide(event)
        a = dec.action
        if a.dose > 0:
            world.add_bolus(t + a.delay, a.dose)
            insulin += a.dose
            injections += 1
        if a.carbs > 0:
            tau = strategy.calc.rescue_tau if event.kind == "alarm" else SNACK_TAU
            world.add_carbs(t, a.carbs, tau, "rescue" if event.kind == "alarm" else "snack")
            carbs += a.carbs
            intakes += 1
        strategy.applied(event, a)
        decisions.append({"t": t, "evento": event.kind, "dosis": a.dose, "carbohidratos": a.carbs,
                          "instante": a.delay, "certificada": dec.certified, "respaldo": dec.fallback,
                          "cota_hipo": dec.p_hypo_upper, "segundos": dec.elapsed_s,
                          **({"decision": dec} if keep_decisions else {})})
    G, events, ac_day = world.finish(plan.n_minutes)
    return DayOutcome(strategy=strategy.name, session_type=plan.session_type, metrics=glycemic_metrics(G), G=G,
                      cgm_t=np.array(cgm_t), cgm=np.array(cgm), decisions=decisions, insulin_bolus=insulin,
                      carbs_extra=carbs, injections=injections, intakes=intakes, events=events, ac=ac_day,
                      missing_alarms=missing, planned=[(s.t_start, s.t_end) for s in plan.planned],
                      bedtime=plan.bedtime)
