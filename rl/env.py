"""Entorno Gymnasium por eventos (semi-MDP; Propuesta secc. 4) para entrenar la política RL.

Cada episodio es **un día** (6:00 → 6:00) de un paciente de la cohorte, con el mismo bucle que
:func:`mpc.closed_loop.run_day`: el paciente avanza cada 5 min, se lee el CGM y, si hay un evento
(comida anunciada, alarma, pre-ejercicio, hora de dormir o revisión cada 30 min), la política decide.
Un paso del entorno es una decisión; entre decisiones el simulador avanza solo.

**Aleatorización de dominio** (Propuesta secc. 4, «Episodios»): paciente de la cohorte, tipo de día
(sin ejercicio, aeróbico suave o intenso, intervalos, fuerza), comidas (hora, tamaño, absorción, error de la
foto), ejercicio real distinto del planificado, parámetros del paciente alrededor del gemelo (p1, p3, Gb) con un
ancho que crece con el **currículo** y ruido del sensor.

El paciente de entrenamiento usa el **modelo con que planifica el MPC** (Deichmann sin los módulos del mundo de
prueba): el glucagón, la sensibilidad intradiaria y la absorción acelerada por ejercicio quedan solo para evaluar,
igual que para el MPC.

**Recompensa** (Propuesta secc. 4, en horas):

    r_k = −(h sobre 180) − λ1·(h bajo 70) − λ2·(h bajo 54) − λ3·(rescate) + γΦ(o_{k+1}) − Φ(o_k)

con Φ = −c·riesgo de Kovatchev del CGM (shaping basado en potencial). Los multiplicadores λ los ajusta el
entrenamiento (PPO-Lagrangiano) para cumplir las metas de tiempo bajo 70, bajo 54 y rescates al día.
"""

import json
from dataclasses import replace
from pathlib import Path

import gymnasium as gym
import numpy as np

from mpc.closed_loop import PRE_EXERCISE_LEAD, SESSION_TYPES, SNACK_TAU, TICK, SimWorld, make_day_plan
from mpc.config import CalculatorSettings, SafetyConfig, ScenarioSettings
from mpc.events import Event
from mpc.virtual_patients import cohort, real_patient
from t1dsim.config import VANILLA
from t1dsim.layout import U
from t1dsim.metrics import kovatchev_risk
from t1dsim.sensor import SensorModel

from .agent import N_ACTIONS, RLStrategy

ROOT = Path(__file__).resolve().parent.parent
CALIB = ROOT / "docs" / "experimentos_mpc" / "calibracion.json"
# Igual que el mejor MPC (mpc/presets.py, grilla M33): regla de los 15 con 3 lecturas, topes realistas y ≤ 2 colaciones.
SMART3 = {"rescue_smart": True, "rescue_confirm": 3, "rescue_skip_rising": True}
RL_SAFETY = SafetyConfig(stock=True, max_injections_stock=6, max_snacks_per_day=2, snacks_exclude_rescues=True)
TRAIN_SEED_BASE = 10_000_000   # lejos de las semillas de evaluación (500 000–599 999) y calibración


def cohort_calcs():
    """Calculadora calibrada en el gemelo de cada paciente de la cohorte (la política base del MPC)."""
    calib = json.loads(CALIB.read_text())
    return [CalculatorSettings(**calib[f"nominal|libre|{k}"], **SMART3) for k in range(len(cohort()))]


def scaled_settings(width):
    s = ScenarioSettings()
    return replace(s, param_log_sd=tuple((n, sd * width) for n, sd in s.param_log_sd), Gb_sd=s.Gb_sd * width)


class GlucoseEventEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, seed=0, width=1.0, lambdas=(4.0, 10.0, 0.5), shaping=0.02, gamma=0.99,
                 noise_range=(1.0, 1.4), patients=None, session_types=SESSION_TYPES, reward="binaria", kov_scale=0.1):
        """``reward``: "binaria" (horas fuera de rango con multiplicadores, la de la Propuesta) o "kovatchev"
        (ablación: −kov_scale · riesgo de Kovatchev integrado en horas sobre la glucosa en sangre, sin λ1, λ2 ni
        shaping; se mantiene λ3 de los rescates)."""
        super().__init__()
        self.reward_mode = reward
        self.kov_scale = float(kov_scale)
        self.patients = patients or [p.with_calc(c) for p, c in zip(cohort(), cohort_calcs())]
        self.session_types = tuple(session_types)
        self.width = float(width)
        self.lambdas = list(lambdas)
        self.shaping = float(shaping)
        self.gamma = float(gamma)
        self.noise_range = noise_range
        self.rng = np.random.default_rng([TRAIN_SEED_BASE, seed])
        self.episode = 0
        self.seed_id = seed
        dummy = RLStrategy(self.patients[0], safety=RL_SAFETY)
        dummy.start(360.0)
        n_obs = len(dummy.features(Event("review", 30), 0.0))
        self.observation_space = gym.spaces.Box(-10.0, 10.0, shape=(n_obs,), dtype=np.float32)
        self.action_space = gym.spaces.Discrete(N_ACTIONS)
        self._mask = np.ones(N_ACTIONS, dtype=bool)

    # -------------------------------------------------------------- control externo (currículo y λ)
    def set_lambdas(self, lambdas):
        """``lambdas``: (λ1, λ2, λ3) para todos, o {paciente: (λ1, λ2, λ3)} (metas por paciente)."""
        self.lambdas = dict(lambdas) if isinstance(lambdas, dict) else list(lambdas)

    def _lambdas(self):
        if isinstance(self.lambdas, dict):
            return self.lambdas.get(self.patient.name, next(iter(self.lambdas.values())))
        return self.lambdas

    def set_width(self, width):
        self.width = float(width)

    def action_masks(self):
        return self._mask

    def calc_action(self):
        """Índice de la acción de la calculadora en el evento actual (imitación inicial)."""
        if self.event is None:
            return 0
        return self.strategy.calc_index(self.event, self._cands, self._mask, self._shield)

    # -------------------------------------------------------------- episodio
    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.episode += 1
        rng = self.rng
        p = self.patients[int(rng.integers(len(self.patients)))]
        stype = self.session_types[int(rng.integers(len(self.session_types)))]
        day_seed = int(TRAIN_SEED_BASE + 1_000_000 * (self.seed_id + 1) + self.episode)
        real = real_patient(p, rng, settings=scaled_settings(self.width), modules=False)
        plan = make_day_plan(rng, p, stype, seed=day_seed)
        sensor = SensorModel(noise_scale=float(rng.uniform(*self.noise_range)))
        self.patient, self.plan = p, plan
        self.world = SimWorld(p, real, plan, config=VANILLA, sensor=sensor)
        self.strategy = RLStrategy(p, safety=RL_SAFETY)
        self.meals_at = {m.t: m for m in plan.meals}
        self.pre_at = {int(TICK * round((s.t_start - PRE_EXERCISE_LEAD) / TICK)): s for s in plan.planned}
        self.strategy.start(plan.tod0, plan.planned)
        self.t_reward = 0
        self.stats = {"rescues": 0, "snacks": 0, "injections": 0, "insulin": 0.0}
        self.G_day = []
        self.gen = self._loop()
        event = next(self.gen)
        return self._obs(event), {}

    def _loop(self):
        """Generador: avanza el día y entrega cada evento; recibe la acción elegida."""
        world, strat, plan = self.world, self.strategy, self.plan
        for t in range(0, plan.n_minutes + 1, TICK):
            y = world.read(t)
            ac = world.ac(t - TICK, t) if t > 0 else None
            strat.observe(t, y, ac)
            if t >= plan.n_minutes:
                break
            event = None
            if t in self.meals_at:
                meal = self.meals_at[t]
                strat.announce_meal(t, meal.grams_announced, t_meal=meal.t)
                event = Event("meal", t, meal_grams=meal.grams_announced, info={"t_meal": meal.t})
            elif strat.wants_alarm(t):
                event = Event("alarm", t)
            elif t in self.pre_at:
                event = Event("pre_exercise", t, session=self.pre_at[t])
            elif t == plan.bedtime:
                event = Event("bedtime", t)
            elif t % 30 == 0 and t > 0:
                event = Event("review", t)
            if event is None:
                continue
            a = yield event
            if a.dose > 0:
                world.add_bolus(t + a.delay, a.dose)
                self.stats["injections"] += 1
                self.stats["insulin"] += a.dose
            if a.carbs > 0:
                tau = strat.calc.rescue_tau if event.kind == "alarm" else SNACK_TAU
                world.add_carbs(t, a.carbs, tau, "rescue" if event.kind == "alarm" else "snack")
                self.stats["rescues" if event.kind == "alarm" else "snacks"] += 1
            strat.applied(event, a)
        world.sim.advance_to(plan.n_minutes)

    def _obs(self, event):
        self.event = event
        obs, m, cands, shield = self.strategy.prepare(event)
        self._mask, self._cands, self._shield = m, cands, shield
        self._obs_vec = obs
        return obs

    def _potential(self, t):
        g = self.strategy.record.cgm_now(t)
        if not np.isfinite(g):
            return 0.0
        risk, _ = kovatchev_risk(np.array([max(g, 20.0)]))
        return -self.shaping * float(risk[0])

    def _true_glucose(self, t0, t1):
        sim = self.world.sim
        G = sim.G_hist[0, t0 + 1:t1 + 1].copy()
        G += sim.timeline[0, t0:t1, U["ran"]]
        return G

    def step(self, action):
        action = int(action)
        if not self._mask[action]:
            action = int(np.flatnonzero(self._mask)[0])
        a = self._cands[action]
        event = self.event
        phi0 = self._potential(event.t)
        rescue = event.kind == "alarm" and a.carbs > 0
        try:
            nxt = self.gen.send(a)
            done = False
            t_now = nxt.t
        except StopIteration:
            nxt, done, t_now = None, True, self.plan.n_minutes
        G = self._true_glucose(self.t_reward, t_now)
        self.G_day.append(G)
        self.t_reward = t_now
        l1, l2, l3 = self._lambdas()
        if self.reward_mode == "kovatchev":   # gradiente continuo en todo el rango (riesgo 0 cerca de 112 mg/dL)
            risk, _ = kovatchev_risk(np.maximum(G, 20.0)) if len(G) else (np.zeros(0), None)
            r = -self.kov_scale * float(np.sum(risk)) / 60.0 - l3 * float(rescue)
        else:
            r = -(np.sum(G > 180) + l1 * np.sum(G < 70) + l2 * np.sum(G < 54)) / 60.0 - l3 * float(rescue)
            phi1 = 0.0 if done else self._potential(t_now)
            r += self.gamma * phi1 - phi0
        info = {}
        if done:
            g = np.concatenate(self.G_day) if self.G_day else np.array([120.0])
            info = {"day": {"tir": 100 * np.mean((g >= 70) & (g <= 180)), "tbr70": 100 * np.mean(g < 70),
                            "tbr54": 100 * np.mean(g < 54), "tar180": 100 * np.mean(g > 180), **self.stats,
                            "patient": self.patient.name, "session": self.plan.session_type}}
            obs = self._obs_vec
            self.event = None
            self._mask = np.ones(N_ACTIONS, dtype=bool)
        else:
            obs = self._obs(nxt)
        return obs, float(r), done, False, info
