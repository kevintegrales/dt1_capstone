"""La estrategia RL: qué ve la política, qué puede hacer y qué le permite el escudo.

**Acción** (Propuesta secc. 4, decisión R1 de ``docs/rl_explicado.md``): una acción discreta que codifica

* la dosis como **ajuste residual** sobre la calculadora calibrada: ``dosis = base + Δ`` con Δ ∈ {−3, …, +3} U
  (base = lo que inyectaría la calculadora: su bolo en las comidas, su corrección en las revisiones y 0 en los
  demás eventos; con Δ = 0 la política reproduce la calculadora);
* los carbohidratos extra ∈ {0, 10, 15, 20, 30, 45} g;
* en las comidas, el instante del bolo δ ∈ {0, 15, 30} min.

Son 7 × 6 × 3 = 126 acciones. La **máscara** deja solo las que tienen sentido en el evento (sin δ fuera de las
comidas, sin dosis en la alarma, dosis entre 0 y el tope) y las que permite el escudo de seguridad del MPC
(:func:`mpc.shield.apply_shield`), así la política aprende dentro de lo permitido (Propuesta secc. 4).

**Observación** (solo lo registrado, nunca el estado del modelo): CGM de las últimas 3 h, pendiente, IOB y COB
expresados en mg/dL equivalentes (con el CF y el ICR del paciente), tipo de evento, comida anunciada y bolo de la
calculadora, ejercicio planificado y reciente, hora del día, tiempo desde el último bolo, lo usado del stock del
día y los parámetros de la calculadora.
"""

import time

import numpy as np

from mpc.actions import Action
from mpc.controller import Decision
from mpc.shield import apply_shield, closest_allowed, snack_room
from mpc.strategies import BaseStrategy
from t1dsim.metrics import kovatchev_risk

DELTAS = (-3, -2, -1, 0, 1, 2, 3)
CARBS = (0.0, 10.0, 15.0, 20.0, 30.0, 45.0)
DELAYS = (0, 15, 30)
ACTIONS = [(d, c, dl) for d in DELTAS for c in CARBS for dl in DELAYS]
N_ACTIONS = len(ACTIONS)
EVENTS = ("meal", "pre_exercise", "review", "alarm", "bedtime")
CGM_WINDOW = 180          # min de historia de CGM
CGM_STEP = 5
N_CGM = CGM_WINDOW // CGM_STEP
MAX_DOSE = 10.0


def _norm_g(g):
    return (np.asarray(g, float) - 120.0) / 50.0


class RLStrategy(BaseStrategy):
    """Estrategia con una política aprendida. ``policy(obs, mask) -> índice de acción``.

    Sin ``policy`` solo arma observaciones y máscaras (lo usa el entorno de entrenamiento).
    """

    name = "RL"

    def __init__(self, patient, safety=None, policy=None):
        super().__init__(patient, safety)
        self.policy = policy
        self.last = None   # (obs, mask, base) de la última decisión

    # ------------------------------------------------------------------ observación
    def calc_action(self, event):
        """Lo que recomendaría la calculadora (antes del escudo)."""
        action, _ = self.calc_policy.decide(event, self.record, self.record.cgm_now(event.t))
        return action

    def base_dose(self, event):
        """Dosis de referencia: la de la calculadora (bolo en comidas, corrección en revisiones; 0 si no corrige).

        Con Δ = 0 y los carbohidratos de la calculadora, la política reproduce exactamente la calculadora."""
        return float(self.calc_action(event).dose)

    def calc_index(self, event, cands, mask, shield):
        """Índice de la acción de la calculadora (la más parecida que permite el escudo); para la imitación inicial."""
        a = self.calc_action(event)
        if shield.allowed:
            a = closest_allowed(a, shield)
        for i, c in enumerate(cands):
            if mask[i] and c == a:
                return i
        allowed = np.flatnonzero(mask)
        return int(min(allowed, key=lambda i: (abs(cands[i].dose - a.dose), abs(cands[i].carbs - a.carbs))))

    def cgm_window(self, t):
        pts = [(tc, v) for tc, v in self.record.cgm if t - CGM_WINDOW < tc <= t]
        grid = t - CGM_STEP * np.arange(N_CGM)[::-1]
        if not pts:
            return np.full(N_CGM, 120.0)
        tt, vv = np.array(pts, float).T
        return np.interp(grid, tt, vv, left=vv[0], right=vv[-1])

    def features(self, event, base):
        rec, t, c = self.record, event.t, self.calc
        cgm = self.cgm_window(t)
        g_now = cgm[-1]
        slope = rec.cgm_slope(t, 15)
        iob, cob = rec.iob(t), rec.cob(t)
        ev = np.zeros(len(EVENTS))
        ev[EVENTS.index(event.kind)] = 1.0
        tod = rec.tod(t)
        upcoming = rec.upcoming_sessions(t, 360)
        nxt = min(upcoming, key=lambda s: s.t_start) if upcoming else None
        recent = [s for s in rec.sessions if s.t_end <= t and t - s.t_end <= 720]
        ongoing = any(s.t_start <= t < s.t_end for s in rec.sessions)
        last_end = max((s.t_end for s in recent), default=None)
        kind = np.zeros(3)
        if nxt is not None:
            kind[("aerobic", "intervals", "strength").index(nxt.kind if nxt.kind in ("intervals", "strength")
                                                            else "aerobic")] = 1.0
        start = self.safety.stock_day_start_tod
        rescues = sum(1 for tm, _, k in rec.carbs if k == "rescue" and rec.day_of(tm, start) == rec.day_of(t, start))
        room = snack_room(rec, self.safety, t)
        since = rec.minutes_since_bolus(t)
        day_min = (tod - start) % 1440
        risk, _ = kovatchev_risk(np.array([max(g_now, 20.0)]))
        f = [
            *_norm_g(cgm),
            np.clip(slope / 2.0, -3, 3),
            iob * c.cf / 50.0,
            cob / c.icr * c.cf / 50.0,
            *ev,
            event.meal_grams / 50.0,
            event.meal_grams / c.icr * c.cf / 50.0,
            base / 5.0,
            float(nxt is not None),
            ((nxt.t_start - t) / 180.0) if nxt is not None else 2.0,
            (nxt.duration / 60.0) if nxt is not None else 0.0,
            (nxt.vo2pct / 100.0) if nxt is not None else 0.0,
            *kind,
            float(ongoing),
            ((t - last_end) / 360.0) if last_end is not None else 2.0,
            np.sin(2 * np.pi * tod / 1440), np.cos(2 * np.pi * tod / 1440),
            day_min / 1440.0,
            min(since, 600) / 240.0,
            rec.injections_today(t, start) / 6.0,
            rescues / 2.0,
            (min(room, 4) if np.isfinite(room) else 4) / 3.0,
            rec.below_minutes(t, 70.0, window=day_min + 1) / 60.0,
            c.cf / 50.0, c.icr / 10.0, self.patient.basal_u_per_day / 20.0,
            float(risk[0]) / 20.0,
        ]
        return np.nan_to_num(np.asarray(f, dtype=np.float32), nan=0.0, posinf=5.0, neginf=-5.0)

    # ------------------------------------------------------------------ acciones
    def candidate(self, i, event, base):
        """La acción concreta del índice ``i`` (o None si no tiene sentido en el evento)."""
        delta, carbs, delay = ACTIONS[i]
        dose = base + delta
        top = max(MAX_DOSE, base + 3.0)
        if dose < 0 or dose > top:
            return None
        if event.kind == "alarm" and dose > 0:
            return None
        if (event.kind != "meal" or dose == 0) and delay != 0:
            return None
        return Action(float(dose), float(carbs), int(delay))

    def mask(self, event, base):
        cands = [self.candidate(i, event, base) for i in range(N_ACTIONS)]
        valid = [a for a in cands if a is not None]
        shield = apply_shield(valid, event, self.record, self.safety, self.calc)
        allowed = set(shield.allowed)
        m = np.array([a is not None and a in allowed for a in cands], dtype=bool)
        return m, cands, shield

    def prepare(self, event):
        """(observación, máscara, acciones candidatas, escudo) para decidir en ``event``."""
        base = self.base_dose(event)
        obs = self.features(event, base)
        m, cands, shield = self.mask(event, base)
        if not m.any():   # nada permitido (raro): la acción de la calculadora que permite el escudo
            calc_action, _ = self.calc_policy.decide(event, self.record, self.record.cgm_now(event.t))
            fb = closest_allowed(calc_action, shield) if shield.allowed else Action()
            for i, a in enumerate(cands):
                if a == fb:
                    m[i] = True
            if not m.any():
                cands = list(cands)
                i0 = ACTIONS.index((0, 0.0, 0))
                cands[i0] = Action()
                m[i0] = True
        self.last = (obs, m, base)
        return obs, m, cands, shield

    def decide(self, event):
        t0 = time.perf_counter()
        obs, m, cands, shield = self.prepare(event)
        i = int(self.policy(obs, m))
        if not m[i]:
            i = int(np.flatnonzero(m)[0])
        a = cands[i]
        return Decision(event=event, action=a, certified=False, p_hypo_upper=float("nan"), J=float("nan"),
                        risk=float("nan"), horizon=0, notes=list(shield.notes), blocked=shield.reasons(),
                        elapsed_s=time.perf_counter() - t0, text=f"{event.label.capitalize()}: {a.describe()} (RL).")


def sb3_policy(model, deterministic=True):
    """Envuelve un modelo MaskablePPO de sb3-contrib como ``policy(obs, mask)``."""
    def policy(obs, mask):
        action, _ = model.predict(obs, action_masks=mask, deterministic=deterministic)
        return int(action)
    return policy
