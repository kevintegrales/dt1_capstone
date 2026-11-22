"""Estrategias intercambiables para el lazo cerrado: el MPC y la calculadora (línea base).

Ambas reciben lo mismo (lecturas de CGM, intensidad del ejercicio medida por el reloj,
sesiones planificadas y comidas anunciadas) y responden a los mismos eventos con una
:class:`~mpc.controller.Decision`. Ambas pasan por el mismo escudo de seguridad.

* :class:`CalculatorStrategy`: calculadora estándar con reducciones de Riddell (Informe 5.4).
* :class:`MPCStrategy`: gemelo con estimación de estado (UKF) + MPC por escenarios. Si el tipo
  de sesión tiene la marca de respaldo (el gemelo falla ahí), recomienda con la calculadora.
"""

import time
from dataclasses import replace

import numpy as np

from t1dsim.config import VANILLA
from t1dsim.inputs import ub_from_daily_basal
from t1dsim.layout import U
from t1dsim.validation import AC_80

from .actions import Action, dose_grid
from .calculator import CalculatorPolicy
from .config import EstimatorSettings, MPCConfig, SafetyConfig
from .controller import Decision, MPCController
from .estimation import StateEstimator
from .events import is_night, horizon_for
from .record import PatientRecord
from .scenarios import ExpectedMeal, PlanningProblem
from .rollout import BasePlan
from .shield import apply_shield, closest_allowed, iob_cap, snack_room

CARB_KIND = {"alarm": "rescue", "pre_exercise": "pre_exercise", "bedtime": "snack", "review": "snack",
             "meal": "snack"}


def session_stratum(session):
    """Estrato de validación (t1dsim.validation.STRATA) de una sesión planificada."""
    if session is None:
        return "no_exercise"
    if session.kind in ("intervals", "strength"):
        return session.kind
    return "aerobic_high" if session.mean_ac >= AC_80 else "aerobic_low"


class BaseStrategy:
    name = "base"

    def __init__(self, patient, safety=None):
        self.patient = patient
        self.safety = safety or SafetyConfig()
        self.calc = patient.calc
        self.calc_policy = CalculatorPolicy(self.calc)
        self.record = None

    def start(self, tod0, sessions=()):
        """Nuevo episodio: el registro empieza vacío, con las sesiones planificadas del día."""
        self.record = PatientRecord(params=self.patient.params, basal_u_per_day=self.patient.basal_u_per_day,
                                    tod0=tod0)
        for s in sessions:
            self.record.add_session(s)

    def observe(self, t, cgm, ac=None):
        self.record.add_cgm(t, cgm)

    def announce_session(self, t, session):
        """La persona anuncia en ``t`` una sesión de ejercicio que aún no empieza."""
        self.record.add_session(session)

    def wants_alarm(self, t):
        g = self.record.cgm_now(t)
        last = [tc for tc, _, kind in self.record.carbs if kind == "rescue" and tc <= t]
        recent = last and t - max(last) < self.calc.rescue_every
        c = self.calc
        low = np.isfinite(g) and g < c.rescue_threshold
        if low and c.rescue_confirm > 1:   # M32: confirmar con varias lecturas (el ruido del sensor no basta)
            low = g < c.rescue_urgent or self.record.low_streak(t, c.rescue_threshold, c.rescue_confirm)
        if low and c.rescue_skip_rising and g >= c.rescue_urgent and self.record.cgm_slope(t, 10) > 0:
            low = False                    # M32: las 3 últimas lecturas muestran que ya sube
        return bool(low and not recent and not self.rescue_working(t))

    def rescue_working(self, t):
        """Regla de los 15 inteligente (M30): tras un rescate, no repetir mientras el CGM ya esté subiendo."""
        c = self.calc
        if not c.rescue_smart:
            return False
        last = [tc for tc, _, kind in self.record.carbs if kind == "rescue" and tc <= t]
        return bool(last and t - max(last) < c.rescue_episode_wait
                    and self.record.cgm_slope(t, c.rescue_every) > c.rescue_rising_slope)

    def missing_record_alarm(self, t):
        return False

    def report_late(self, t, meal):
        """La persona registra tarde una comida (y el bolo que se puso por su cuenta, si lo hubo)."""
        self.announce_meal(t, meal.grams_announced, t_meal=meal.t)
        if meal.own_bolus > 0:
            self.record.add_bolus(meal.t, meal.own_bolus)

    def announce_meal(self, t, grams, t_meal=None, f=None, tau=None):
        """Comida anunciada en ``t`` que se come en ``t_meal`` (por defecto, al anunciarla).

        ``f`` y ``tau``: absorción de la comida, solo si se conoce (experimento del oráculo).
        """
        self.record.add_carbs(t if t_meal is None else t_meal, grams, "meal")

    def applied(self, event, action):
        """El paciente siguió la recomendación: se registra lo que se hizo."""
        t = event.t
        if action.dose > 0:
            self.record.add_bolus(t + action.delay, action.dose)
        if action.carbs > 0:
            self.record.add_carbs(t, action.carbs, CARB_KIND[event.kind])

    def calculator_decision(self, event, fallback=False):
        """Recomendación de la calculadora, ajustada a lo que permite el escudo."""
        t0 = time.perf_counter()
        glucose = self.record.cgm_now(event.t)
        action, why = self.calc_policy.decide(event, self.record, glucose)
        cands = [Action(float(d), c, action.delay) for d in dose_grid(action.dose, self.calc.step)
                 for c in sorted({0.0, action.carbs})]
        shield = apply_shield(cands, event, self.record, self.safety, self.calc)
        chosen = closest_allowed(action, shield) if shield.allowed else Action()
        notes = list(shield.notes) + ([f"escudo: {set(shield.blocked.values())}"] if chosen != action else [])
        text = f"{event.label.capitalize()}: {chosen.describe()} ({why})."
        if fallback:
            text += " Se usa la calculadora porque el gemelo no está validado para este tipo de sesión."
        return Decision(event=event, action=chosen, certified=False, p_hypo_upper=float("nan"), J=float("nan"),
                        risk=float("nan"), horizon=0, notes=notes, blocked=shield.reasons(), fallback=fallback,
                        elapsed_s=time.perf_counter() - t0, text=text)


class CalculatorStrategy(BaseStrategy):
    name = "calculadora"

    def decide(self, event):
        return self.calculator_decision(event)


class MPCStrategy(BaseStrategy):
    name = "MPC"

    def __init__(self, patient, cfg=None, safety=None, estimator=None, fallback=None, anaerobic=None, fit=None,
                 model_config=None, meal_slots=(), cap_calc=None):
        """``model_config``: módulos del modelo con que planifica el gemelo (por defecto, el del
        artículo, ``VANILLA``); el oráculo usa los del mundo de prueba."""
        super().__init__(patient, safety)
        self.cfg = cfg or MPCConfig()
        self.est_settings = estimator or EstimatorSettings()
        self.fallback = dict(fallback or {})
        self.anaerobic = anaerobic
        self.fit = fit
        self.model_config = model_config or VANILLA
        self.meal_slots = list(meal_slots)   # MealSlot del historial (comidas anticipadas)
        self.controller = MPCController(self.cfg, self.safety, self.calc, config=self.model_config)
        self.controller.cap_calc = cap_calc   # tope de dosis contra la receta titulada (pruebas finales, B1)
        self.base_cfg = self.cfg
        self.estimator = None
        self.alarm_streak = 0
        self.missing_streak = 0
        self.last_missing = -np.inf

    def start(self, tod0, sessions=(), G0=None):
        super().start(tod0, sessions)
        ub = ub_from_daily_basal(self.patient.basal_u_per_day)
        self.estimator = StateEstimator(self.patient.params, ub, self.est_settings, tod0=tod0, G0=G0,
                                        meal_f=self.patient.meal_f, meal_tau=self.patient.meal_tau,
                                        config=self.model_config)
        for s in sessions:
            self.estimator.add_session(s)

    def announce_session(self, t, session):
        super().announce_session(t, session)
        self.estimator.add_session(session)

    def observe(self, t, cgm, ac=None):
        super().observe(t, cgm, ac)
        if ac is not None and t > 0:
            self.estimator.set_ac(t - len(ac), t, ac)
        self.estimator.update(t, cgm)

    def wants_alarm(self, t):
        if super().wants_alarm(t):
            return True
        last = [tc for tc, _, kind in self.record.carbs if tc <= t]
        if last and t - max(last) < self.calc.rescue_every:
            return False
        if self.rescue_working(t):
            return False
        cfg = self.cfg
        cgm_max = cfg.alarm_cgm_max
        if cfg.alarm_cgm_max_night is not None and is_night(self.record.tod(t), cfg):
            cgm_max = cfg.alarm_cgm_max_night   # de noche, un umbral más bajo (pruebas finales, «MPC noche»)
        if cgm_max is not None:  # alarma predictiva menos sensible (M30): CGM bajo el tope y bajando
            g = self.record.cgm_now(t)
            if not (np.isfinite(g) and g < cgm_max and self.record.cgm_slope(t, 15) < 0):
                self.alarm_streak = 0
                return False
        G, _ = self.estimator.forecast(cfg.alarm_lookahead, cfg.tau_d)
        self.alarm_streak = self.alarm_streak + 1 if np.min(G) < self.calc.rescue_threshold else 0
        return self.alarm_streak >= cfg.alarm_confirm

    def missing_record_alarm(self, t):
        """Alarma de registro faltante: la perturbación d del filtro se mantiene alta sin una comida que la explique."""
        cfg = self.cfg
        if cfg.missing_d_min is None:
            return False
        self.missing_streak = self.missing_streak + 1 if self.estimator.d >= cfg.missing_d_min else 0
        if self.missing_streak < cfg.missing_confirm or t - self.last_missing < cfg.missing_refractory:
            return False
        if any(kind == "meal" and abs(t - tm) < cfg.missing_after_meal for tm, _, kind in self.record.carbs):
            return False
        g = self.record.cgm_now(t)
        if not (np.isfinite(g) and g >= cfg.missing_cgm_min):
            return False
        self.last_missing, self.missing_streak = t, 0
        return True

    def report_late(self, t, meal):
        super().report_late(t, meal)
        if meal.own_bolus > 0:
            self.estimator.add_bolus(meal.t, meal.own_bolus)
        self.estimator.resync()

    def announce_meal(self, t, grams, t_meal=None, f=None, tau=None):
        super().announce_meal(t, grams, t_meal)
        self.estimator.add_meal(t if t_meal is None else t_meal, grams, tau=tau, f=f)

    def applied(self, event, action):
        super().applied(event, action)
        if action.dose > 0:
            self.estimator.add_bolus(event.t + action.delay, action.dose)
        if action.carbs > 0:
            tau = self.calc.rescue_tau if event.kind == "alarm" else self.cfg.extra_carbs_tau
            self.estimator.add_meal(event.t, action.carbs, tau=tau, f=1.0, kind=CARB_KIND[event.kind])

    def _flagged(self, event):
        window = self.cfg.horizon_meal
        sessions = (self.record.upcoming_sessions(event.t, window)
                    + self.record.recent_sessions(event.t, self.safety.anaerobic_window))
        strata = {session_stratum(s) for s in sessions} or {"no_exercise"}
        return any(self.fallback.get(s, False) for s in strata)

    def problem(self, event):
        est, rec, t = self.estimator, self.record, event.t
        sessions = [s for s in rec.sessions if s.t_end > t]
        H = horizon_for(event, self.cfg, rec.tod(t), sessions)
        sim = est.sim
        sim._ensure(t + H)
        base = sim.timeline[0, t:t + H].copy()
        base[:, U["d"]] = 0.0
        memory = self.cfg.scenarios.meal_memory
        meals = [m for m in est.meals if t - memory <= m[0] < t + H]
        return PlanningProblem(t0=t, horizon=H, x0=est.x.copy(), cov=est.covariance(),
                               d0=est.d if self.est_settings.mode == "ukf" else 0.0, s0=est.s, params=est.params,
                               base_inputs=base, meals=meals,
                               sessions=[s for s in sessions if s.t_start < t + H], boluses=list(rec.boluses),
                               fit=self.fit, anaerobic=self.anaerobic, tau_d=self.cfg.tau_d,
                               base_plan=self.base_plan(event, H), expected_meals=self.expected_meals(t, H))

    def expected_meals(self, t, H):
        """Comidas habituales que aún no se anuncian y caen en el horizonte (``MPCConfig.anticipate_meals``)."""
        if not (self.cfg.anticipate_meals and self.meal_slots):
            return []
        rec, out = self.record, []
        now = rec.tod(t)
        for s in self.meal_slots:
            if any(kind == "meal" and t - 600 <= tm and s.contains(rec.tod(tm)) for tm, _, kind in rec.carbs):
                continue                                   # la comida de esta ventana ya se anunció
            width = max(s.tod_hi - s.tod_lo, 30.0)
            delta, left = (s.tod_median - now) % 1440, (s.tod_hi - now) % 1440
            if s.contains(now) and delta > 720:            # dentro de la ventana y pasada la hora típica
                mid, sd, prob = left / 2, left / 4, s.prob * min(1.0, left / width)
            elif delta < H:
                mid, sd, prob = delta, width / 2.56, s.prob
            else:
                continue
            out.append(ExpectedMeal(t=float(mid), t_sd=float(sd), t_max=float(left if left >= mid else mid + width / 2),
                                    grams=s.grams, grams_log_sd=s.grams_log_sd, prob=float(prob),
                                    f=self.patient.meal_f, tau=self.patient.meal_tau))
        return out

    def base_plan(self, event, H):
        """Cuándo vuelve a decidir la política base (la calculadora) dentro del horizonte."""
        cfg, rec, t = self.cfg, self.record, event.t
        tod = rec.tod(t)
        first = int((-tod) % cfg.review_every) or cfg.review_every
        reviews = list(range(first, H, cfg.review_every))
        pre = [s.t_start - cfg.pre_exercise_lead - t for s in rec.sessions
               if 0 < s.t_start - cfg.pre_exercise_lead - t < H]
        bedtime = None
        grams = 0.0
        if event.kind != "bedtime":
            rel = int((cfg.bedtime_tod - tod) % 1440)
            if 0 < rel < H:
                bedtime = rel
                afternoon = any(rec.tod(s.t_start) >= self.calc.afternoon_tod and s.t_start <= t + rel
                                and rec.day_of(s.t_start) == rec.day_of(t + rel) for s in rec.sessions)
                grams = self.calc.bedtime_grams_after_exercise if afternoon else self.calc.bedtime_grams
        snacks = self.safety.max_snacks_per_day
        if snacks is not None:  # la política base no cuenta con ingestas que el stock bloquearía (M29)
            left = snack_room(rec, self.safety, t)
            reserved = self.safety.bedtime_snack_reserved   # la colación de dormir no gasta el tope
            planned = sorted([(p, "pre") for p in pre] + ([(bedtime, "bed")] if bedtime is not None and not reserved
                                                           else []))
            kept = planned[:max(int(left), 0)]
            pre = [p for p, kind in kept if kind == "pre"]
            if not reserved and not any(kind == "bed" for _, kind in kept):
                bedtime, grams = None, 0.0
        last = max((tb for tb, _ in rec.boluses), default=None)
        return BasePlan(reviews=reviews, pre_exercise=pre, bedtime=bedtime, bedtime_grams=grams,
                        last_bolus=-np.inf if last is None else float(last - t),
                        iob_cap=iob_cap(rec, self.safety))

    def tbr_limit(self, t):
        """Tope del tiempo bajo 70 para este horizonte, desde el presupuesto diario restante (M29)."""
        cfg = self.base_cfg
        day = 1440
        elapsed = t % day                  # el día empieza al inicio del episodio
        below = self.record.below_minutes(t, cfg.hypo, window=elapsed + 1)
        remaining_budget = max(cfg.tbr_daily_target * day - below, 0.0)
        frac = cfg.tbr_budget_gain * remaining_budget / max(day - elapsed, 60)
        return float(np.clip(frac, *cfg.tbr_budget_bounds))

    def rescue_limit(self, t, H):
        """Rescates esperados que se aceptan en el horizonte, desde el presupuesto diario restante (M30)."""
        cfg = self.base_cfg
        start = self.safety.stock_day_start_tod
        day = self.record.day_of(t, start)
        used = sum(1 for tm, _, kind in self.record.carbs if kind == "rescue" and self.record.day_of(tm, start) == day)
        left_min = 1440 - (self.record.tod(t) - start) % 1440
        frac = cfg.rescue_budget_gain * max(cfg.rescue_budget - used, 0.0) * H / max(left_min, 60)
        return float(np.clip(frac, *cfg.rescue_budget_bounds))

    def decide(self, event):
        if self._flagged(event):
            return self.calculator_decision(event, fallback=True)
        cfg = self.base_cfg
        problem = self.problem(event)
        changes = {}
        if cfg.constraint == "tbr" and cfg.tbr_daily_budget:
            changes["tbr70_max"] = self.tbr_limit(event.t)
        if cfg.rescue_budget is not None:
            changes["rescue_limit"] = self.rescue_limit(event.t, problem.horizon)
        bedtime = event.kind == "bedtime"
        if bedtime and cfg.rescue_limit_night is not None:   # un rescate de noche despierta a la persona
            current = changes.get("rescue_limit", cfg.rescue_limit)
            changes["rescue_limit"] = min(cfg.rescue_limit_night, current if current is not None else np.inf)
        self.controller.cfg = replace(cfg, **changes) if changes else cfg
        # la hora de dormir es la última decisión hasta la mañana: su escudo puede ser otro
        self.controller.safety = (replace(self.safety, **dict(cfg.bedtime_safety)) if bedtime and cfg.bedtime_safety
                                  else self.safety)
        return self.controller.decide(event, problem, self.record)
