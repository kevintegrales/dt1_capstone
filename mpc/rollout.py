"""Rollout por lotes: cada acción candidata en cada escenario, con la política base (Propuesta secc. 7).

Las filas del lote son acciones × escenarios: la fila ``a·S + s`` es la acción ``a`` en el
escenario ``s``. Todas las acciones ven los mismos escenarios (números aleatorios comunes).

Después de la acción, las decisiones futuras dentro del horizonte las toma la **política
base**: la calculadora con reglas de Riddell más la regla de rescate (Propuesta secc. 7;
decisión M15), aplicada fila por fila y de forma vectorizada con la glucosa que vería el
sensor en esa fila:

* **rescate** (regla de los 15) cada 15 min si G < 70;
* **corrección** en las revisiones (cada 30 min de reloj) si G > 200 y pasaron 3 h desde el
  último bolo, sin pasar el tope de insulina activa (opcional, ``MPCConfig.base_corrections``;
  apagada por defecto: el MPC vuelve a decidir cada 30 min y las correcciones de la
  calculadora agregaban su propio riesgo de hipoglicemia a todas las acciones, decisión M15);
* **carbohidratos antes del ejercicio** 45 min antes de cada sesión, según la glucosa;
* **colación al dormir** si la glucosa está baja a esa hora;
* **bolo de la calculadora** en las comidas futuras ya anunciadas.

Así el planificador sabe que podrá rescatar o corregir después y no se vuelve
sobreconservador; y el rollout hereda su propiedad de mejora: en el modelo, nunca es peor que
la política base. La glucosa que se evalúa es la de la sangre más el residuo anaeróbico
(decisión M4).

Al final del horizonte se calcula además la **glucosa proyectada** de cada fila (decisión M29):
G(H) + CF·(COB(H)/ICR − IOB(H)), con el ICR y el CF de la calculadora. Es lo que aún haría la
insulina y la comida que quedan; con horizontes cortos, la cola proyectada
(``MPCConfig.terminal_minutes``) deja ver una hipoglicemia que llegaría después del horizonte.
"""

from dataclasses import dataclass, field

import numpy as np

from t1dsim.config import VANILLA
from t1dsim.inputs import MICRO
from t1dsim.insulin_carbs import carbs_remaining_fraction, insulin_remaining_fraction
from t1dsim.integrate import simulate
from t1dsim.layout import U
from t1dsim.metrics import kovatchev_risk
from t1dsim.params import P

from .calculator import bolus_units, correction_units
from .scenarios import gamma_ra


@dataclass
class BasePlan:
    """Momentos (minutos desde ahora) en que la política base vuelve a decidir dentro del horizonte."""

    reviews: list = field(default_factory=list)
    pre_exercise: list = field(default_factory=list)
    bedtime: int | None = None
    bedtime_grams: float = 0.0
    meals: list = field(default_factory=list)   # (minuto, gramos anunciados, reducción de Riddell)
    last_bolus: float = -np.inf                 # minuto (relativo) del último bolo registrado
    iob_cap: float = np.inf


@dataclass
class RolloutResult:
    actions: list
    G: np.ndarray            # (A, S, H + 1) glucosa en sangre + residuo [mg/dL], por minuto
    insulin: np.ndarray      # (A, S) insulina total en el horizonte [U] (acción + política base)
    carbs: np.ndarray        # (A, S) carbohidratos extra totales [g] (acción + política base)
    rescues: np.ndarray      # (A, S) rescates de la política base
    G_proj: np.ndarray | None = None   # (A, S) glucosa proyectada al final: G(H) + CF·(COB/ICR − IOB)

    @property
    def n_scenarios(self):
        return self.G.shape[1]

    def stats(self, hypo=70.0, severe=54.0, hyper=180.0, min_duration=15, objective="time", tail=0, window=None):
        """Resumen por acción: costo J [min > 180], violaciones, tiempo bajo 70 y 54, mínimo nominal y riesgo.

        Un escenario viola la restricción si tiene un evento de hipoglicemia: al menos
        ``min_duration`` minutos seguidos bajo ``hypo`` (definición de evento del consenso
        internacional de CGM; con 1 minuto se cuenta cualquier cruce).

        ``objective``: ``"time"`` (minutos sobre ``hyper``) o ``"excess"`` (∫ max(0, G − hyper) dt / 50:
        mg/dL·min, en la escala de minutos a 230 mg/dL). ``tail``: minutos de cola proyectada que se
        agregan a la trayectoria con la glucosa ``G_proj`` (decisión M29). ``window``: J solo en los
        primeros ``window`` minutos (la restricción, en todo el horizonte).
        """
        G = self.G[:, :, 1:]
        if tail > 0 and self.G_proj is not None:
            proj = np.clip(self.G_proj, 20.0, 600.0)[:, :, None]
            G = np.concatenate([G, np.broadcast_to(proj, G.shape[:2] + (int(tail),))], axis=2)
        risk, _ = kovatchev_risk(G)
        below70 = (G < hypo).mean(axis=2)     # fracción del horizonte bajo 70, por escenario
        below54 = (G < severe).mean(axis=2)
        GJ = G if window is None else G[:, :, :int(window)]
        if objective == "excess":
            J = (np.maximum(GJ - hyper, 0.0).sum(axis=2) / 50.0).mean(axis=1)
        else:
            J = (GJ > hyper).sum(axis=2).mean(axis=1).astype(float)
        return {
            "J": J.astype(float),
            "rescues_mean": self.rescues.mean(axis=1),
            "rescues_sd": self.rescues.std(axis=1, ddof=1) if self.rescues.shape[1] > 1 else np.zeros(len(self.actions)),
            "violations": hypo_events(G, hypo, min_duration).sum(axis=1),
            "tbr70_mean": below70.mean(axis=1),
            "tbr70_sd": below70.std(axis=1, ddof=1) if G.shape[1] > 1 else np.zeros(len(self.actions)),
            "tbr54_mean": below54.mean(axis=1),
            "tbr54_sd": below54.std(axis=1, ddof=1) if G.shape[1] > 1 else np.zeros(len(self.actions)),
            "severe": (G < severe).any(axis=2).sum(axis=1),
            "nominal_min": self.G[:, 0].min(axis=1),
            "risk": risk.mean(axis=(1, 2)),
            "n": np.full(len(self.actions), self.n_scenarios),
        }


def hypo_events(G, threshold=70.0, min_duration=15):
    """¿Hay al menos ``min_duration`` minutos seguidos bajo ``threshold``? (sobre el último eje)."""
    below = (G < threshold).astype(np.int32)
    L = int(max(1, min_duration))
    if L == 1:
        return below.any(axis=-1)
    if below.shape[-1] < L:
        return np.zeros(below.shape[:-1], dtype=bool)
    c = np.concatenate([np.zeros(below.shape[:-1] + (1,), np.int32), np.cumsum(below, axis=-1)], axis=-1)
    return ((c[..., L:] - c[..., :-L]) == L).any(axis=-1)


def _pre_exercise_carbs(glucose):
    return np.select([glucose < 90, glucose < 125], [15.0, 10.0], 0.0)


def rollout(actions, scen, problem, calc, cfg, config=VANILLA, carbs_tau=None, base_policy=True, rescue_now=False):
    """Simula ``actions`` en los escenarios ``scen`` (:class:`~mpc.scenarios.ScenarioArrays`).

    ``rescue_now``: los carbohidratos de la acción cuentan como rescate (evento de alarma).
    """
    A, Sn, H = len(actions), scen.n, problem.horizon
    R = A * Sn
    plan = problem.base_plan if (base_policy and problem.base_plan is not None) else BasePlan()
    x = np.tile(scen.x0, (A, 1))
    Pm = np.tile(scen.params, (A, 1))
    inputs = np.tile(scen.inputs, (A, 1, 1))

    dose = np.repeat([a.dose for a in actions], Sn).astype(float)
    delay = np.repeat([a.delay for a in actions], Sn).astype(int)
    carbs = np.repeat([a.carbs for a in actions], Sn).astype(float)
    rows = np.arange(R)
    ok = (dose > 0) & (delay < H)
    inputs[rows[ok], delay[ok], U["u"]] += dose[ok] * MICRO
    extra_shape = gamma_ra(np.arange(H), 1e3, 1.0, cfg.extra_carbs_tau)
    action_shape = extra_shape if carbs_tau is None else gamma_ra(np.arange(H), 1e3, 1.0, carbs_tau)
    if np.any(carbs > 0):
        inputs[:, :, U["Ra"]] += carbs[:, None] * action_shape[None]

    k1, k2, k3 = (Pm[0, P[n]] for n in ("k1", "k2", "k3"))
    insulin = dose.copy()
    extra = carbs.copy()
    rescues = np.zeros(R)
    last_bolus = np.where(dose > 0, np.maximum(plan.last_bolus, delay), plan.last_bolus).astype(float)
    last_rescue = np.where(rescue_now & (carbs > 0), 0.0, -np.inf)
    bolus_log = [(tb - problem.t0, np.full(R, u)) for tb, u in problem.boluses]
    bolus_log.append((delay, dose))
    # carbohidratos que aún se absorben (para la glucosa proyectada): (minuto relativo, g por fila, f, τ)
    carb_log = [(tm - problem.t0, np.full(R, g), f, tau) for tm, g, f, tau in problem.meals]
    carb_log.append((0, carbs.copy(), 1.0, cfg.extra_carbs_tau if carbs_tau is None else carbs_tau))

    def iob(t_rel):
        total = np.zeros(R)
        for tb, units in bolus_log:
            s = t_rel - np.asarray(tb, dtype=float)
            total += units * np.where(s >= 0, insulin_remaining_fraction(np.maximum(s, 0), k1, k2, k3), 0.0)
        return total

    def give_bolus(t, units):
        units = np.asarray(units, dtype=float)
        if not np.any(units > 0):
            return
        inputs[:, t, U["u"]] += units * MICRO
        bolus_log.append((t, units))
        last_bolus[units > 0] = t
        nonlocal insulin
        insulin = insulin + units

    def give_carbs(t, grams, shape):
        grams = np.asarray(grams, dtype=float)
        if not np.any(grams > 0):
            return
        inputs[:, t:, U["Ra"]] += grams[:, None] * shape[None, :H - t]
        extra[:] += grams
        carb_log.append((t, grams.copy(), 1.0, cfg.extra_carbs_tau))

    meals = {int(t): (g, red) for t, g, red in plan.meals if 0 < t < H}
    expected = {}   # comidas habituales aún no anunciadas: minuto -> gramos anunciados por fila (0 = no es su hora)
    if base_policy:
        for t_m, grams in getattr(scen, "expected", ()):
            for tt in np.unique(t_m[(t_m > 0) & (t_m < H)]):
                expected[int(tt)] = expected.get(int(tt), 0.0) + np.tile(np.where(t_m == tt, grams, 0.0), A)
    reviews = {int(t) for t in plan.reviews if 0 < t < H} if (base_policy and cfg.base_corrections) else set()
    pre = {int(t) for t in plan.pre_exercise if 0 < t < H} if base_policy else set()
    bedtime = plan.bedtime if (base_policy and plan.bedtime is not None and 0 < plan.bedtime < H) else None
    checkpoints = set(range(cfg.chunk, H, cfg.chunk)) | reviews | pre | set(meals) | set(expected) if base_policy else set()
    if bedtime is not None:
        checkpoints.add(bedtime)
    rescue_shape = gamma_ra(np.arange(H), calc.rescue_grams * 1e3, 1.0, calc.rescue_tau)

    G = np.empty((R, H + 1))
    t = 0
    prev_sensor, prev_t = np.full(R, np.inf), 0
    for cp in sorted(checkpoints) + [H]:
        if cp <= t:
            continue
        res = simulate(x, Pm, inputs[:, t:cp], config, save_every=cp - t)
        G[:, t:cp + 1] = res.G
        x = res.final
        sensor = res.Gcgm[:, -1]
        t = cp
        if t >= H:
            break
        need = (sensor < calc.rescue_threshold) & (t - last_rescue >= calc.rescue_every)
        if calc.rescue_confirm > 1:  # M32: dos lecturas seguidas bajo el umbral (o una muy baja)
            need &= (prev_sensor < calc.rescue_threshold) | (sensor < calc.rescue_urgent)
        if calc.rescue_smart:  # regla de los 15 inteligente (M30): no repetir si ya sube
            rising = (sensor - prev_sensor) / max(t - prev_t, 1) > calc.rescue_rising_slope
            need &= ~(rising & (t - last_rescue < calc.rescue_episode_wait))
        prev_sensor, prev_t = sensor, t
        if need.any():
            inputs[need, t:, U["Ra"]] += rescue_shape[None, :H - t]
            carb_log.append((t, np.where(need, calc.rescue_grams, 0.0), 1.0, calc.rescue_tau))
            last_rescue[need] = t
            rescues[need] += 1
            extra[need] += calc.rescue_grams
        if t in meals:
            grams, reduction = meals[t]
            give_bolus(t, bolus_units(grams, sensor, iob(t), calc, reduction))
        if t in expected:   # al llegar la comida esperada, la política base pone el bolo de la calculadora
            grams = expected[t]
            give_bolus(t, np.where(grams > 0, bolus_units(grams, sensor, iob(t), calc), 0.0))
        if t in reviews:
            now_iob = iob(t)
            want = (sensor > calc.correction_threshold) & (t - last_bolus >= calc.correction_min_gap)
            if want.any():
                units = np.minimum(correction_units(sensor, now_iob, calc), np.maximum(plan.iob_cap - now_iob, 0))
                units = np.floor(units / calc.step) * calc.step
                give_bolus(t, np.where(want, units, 0.0))
        if t in pre:
            give_carbs(t, _pre_exercise_carbs(sensor), extra_shape)
        if t == bedtime:
            give_carbs(t, np.where(sensor < calc.bedtime_threshold, plan.bedtime_grams, 0.0), extra_shape)

    ran = inputs[:, :, U["ran"]]
    G[:, 1:] += ran
    G[:, 0] += ran[:, 0]
    cob = np.zeros(R)
    for tm, grams, f, tau in carb_log:
        cob += f * grams * carbs_remaining_fraction(H - tm, tau)
    G_proj = G[:, H] + calc.cf * (cob / calc.icr - iob(H))
    return RolloutResult(actions=list(actions), G=G.reshape(A, Sn, H + 1), insulin=insulin.reshape(A, Sn),
                         carbs=extra.reshape(A, Sn), rescues=rescues.reshape(A, Sn), G_proj=G_proj.reshape(A, Sn))
