"""El MPC: en cada evento, elegir la acción segura que deja menos tiempo sobre 180 mg/dL.

Problema (Propuesta secc. 7; Informe ec. 5.1):

    min J(a) = (1/S)·Σ_s ∫ 1{G_s(t) > 180} dt
    s.a.  cota superior de Clopper–Pearson al 95 % de P(G < 70) < ε = 5 %
          G_nominal(t) ≥ 54 mg/dL en todo el horizonte

Se resuelve por enumeración, en dos etapas:

1. **Etapa 1** (20 escenarios, todas las acciones permitidas por el escudo): se descartan las
   que bajan de 54 en el escenario nominal; pasan primero las que tienen a lo más 1 de 20
   escenarios bajo 70 (decisión M5) y se ordenan de forma lexicográfica: J, riesgo de
   Kovatchev esperado, dosis, carbohidratos e instante.
2. **Etapa 2** (200 escenarios nuevos): las 5 primeras. Se acepta una acción si su cota de
   Clopper–Pearson queda bajo 5 %. Si ninguna pasa, se prueban las siguientes en rondas que
   crecen (10, 20 y 40 candidatas; decisión M21) y, al final, las 5 más seguras. Si aun así
   nada certifica, se recomienda la más segura y se avisa (decisión M6).

Con cero violaciones en n escenarios, la cota es ≈ 3/n: con 200 queda en 1.5 %.

Variante (``MPCConfig.constraint = "tbr"``, decisión M26): en vez de la probabilidad de un
evento, se restringe el **tiempo esperado** bajo 70 (≤ 4 %) y bajo 54 (≤ 1 %) en el horizonte,
las metas del consenso, con una cota t de Student al 95 % sobre los 200 escenarios.

Precio sombra del stock (decisión M29; ``MPCConfig.injection_price`` y ``snack_price``): una
corrección o una ingesta extra suma a J un precio que crece a medida que se gasta el stock del
día, como el control por precio sombra (*bid-price*) de la gestión de ingresos. Así la acción solo
se elige si baja el tiempo sobre 180 más que lo que «cuesta» gastar una inyección o una ingesta.
"""

import time
from dataclasses import dataclass, field, replace

import numpy as np
from scipy.stats import beta, t as student_t

from .actions import enumerate_actions
from .calculator import bolus_units, correction_units, meal_reduction
from .events import is_night
from .rollout import rollout
from .scenarios import sample_scenarios
from .shield import apply_shield, snack_room


def mean_upper(mean, sd, n, confidence=0.95):
    """Cota superior unilateral de una media con n escenarios (t de Student)."""
    return np.asarray(mean) + student_t.ppf(confidence, max(n - 1, 1)) * np.asarray(sd) / np.sqrt(n)


def clopper_pearson_upper(k, n, confidence=0.95):
    """Cota superior unilateral de una proporción con k éxitos en n ensayos."""
    k = np.asarray(k)
    upper = beta.ppf(confidence, k + 1, np.maximum(n - k, 1e-12))
    return np.where(k >= n, 1.0, upper)


@dataclass
class Decision:
    event: object
    action: object
    certified: bool
    p_hypo_upper: float          # cota de lo restringido: P(evento) o tiempo esperado bajo 70 (modo "tbr")
    J: float                     # minutos esperados sobre 180 en el horizonte
    risk: float                  # riesgo de Kovatchev medio
    horizon: int
    t_rel: np.ndarray = None     # minutos desde ahora
    G_nominal: np.ndarray = None
    G_low: np.ndarray = None     # percentil 10 de los escenarios
    G_high: np.ndarray = None    # percentil 90
    candidates: list = field(default_factory=list)   # tabla de las candidatas de la etapa 2
    blocked: dict = field(default_factory=dict)      # motivo -> cuántas acciones descartó
    notes: list = field(default_factory=list)
    fallback: bool = False       # se usó la calculadora (regla de respaldo)
    n_simulations: int = 0
    elapsed_s: float = 0.0
    text: str = ""


class MPCController:
    """Decide sobre el gemelo; no guarda estado entre decisiones (eso lo hace la estrategia)."""

    def __init__(self, cfg, safety, calc, config=None):
        from t1dsim.config import VANILLA

        self.cfg = cfg
        self.safety = safety
        self.calc = calc
        self.config = config or VANILLA
        self.cap_calc = None   # receta contra la que se mide el tope de dosis (None: la política base)

    def _rng(self, t, stage):
        return np.random.default_rng([self.cfg.seed, int(t), stage])

    def candidate_actions(self, event, record):
        max_dose = self.cfg.max_dose
        cap = self.cfg.dose_cap_factor
        ref = self.cap_calc or self.calc
        if event.kind == "meal":
            reduction, _ = meal_reduction(record, event.t, self.calc)
            calc_dose = float(bolus_units(event.meal_grams, record.cgm_now(event.t), record.iob(event.t), self.calc,
                                          reduction))
            max_dose = max(max_dose, calc_dose + self.cfg.meal_dose_margin)
            if cap is not None:   # B1: no pasar de lo que daría la receta de la persona
                ref_red, _ = meal_reduction(record, event.t, ref)
                ref_dose = float(bolus_units(event.meal_grams, record.cgm_now(event.t), record.iob(event.t), ref, ref_red))
                max_dose = self.cfg.dose_step * np.ceil(cap * ref_dose / self.cfg.dose_step - 1e-9)
        elif cap is not None and event.kind != "alarm":
            corr = float(correction_units(record.cgm_now(event.t), record.iob(event.t), ref))
            max_dose = self.cfg.dose_step * np.floor(max(cap * corr, 0.0) / self.cfg.dose_step + 1e-9)
        cfg = self.cfg
        if event.kind == "alarm" and cfg.alarm_fixed_rescue:
            cfg = replace(cfg, carb_options=(0.0, float(self.calc.rescue_grams)))
        return enumerate_actions(event.kind, cfg, max_dose)

    def prices(self, actions, event, record):
        """Precio sombra [min de J] de cada acción por gastar stock (decisión M29)."""
        cfg, safety, t = self.cfg, self.safety, event.t
        start = safety.stock_day_start_tod
        out = np.zeros(len(actions))
        if cfg.injection_price > 0 and event.kind not in ("meal", "alarm"):
            if safety.stock:
                pending = record.pending_meals(t, safety.typical_meal_tods, safety.meal_reserve_window, start)
                free = safety.max_injections_stock - record.injections_today(t, start) - 1 - pending
            else:
                free = safety.max_injections_per_day - record.injections_today(t) - 1
            out += np.array([a.dose > 0 for a in actions]) * cfg.injection_price / (max(free, 0) + 1)
        if cfg.snack_price > 0:  # también en la alarma: «esperar» compite con comer si el riesgo lo permite
            if safety.max_snacks_per_day is not None:
                free = snack_room(record, safety, t) - 1
                price = cfg.snack_price / (max(free, 0) + 1)
            else:
                price = cfg.snack_price
            out += np.array([a.carbs > 0 for a in actions]) * price
        return out

    def decide(self, event, problem, record):
        t_start = time.perf_counter()
        cfg = self.cfg
        shield = apply_shield(self.candidate_actions(event, record), event, record, self.safety, self.calc)
        actions = shield.allowed
        price = self.prices(actions, event, record)
        carbs_tau = self.calc.rescue_tau if event.kind == "alarm" else None
        n_sims = 0

        # ---- etapa 1
        scen1 = sample_scenarios(problem, cfg.n_scenarios, self._rng(event.t, 1), cfg.scenarios)
        res1 = rollout(actions, scen1, problem, self.calc, cfg, self.config, carbs_tau, rescue_now=event.kind == "alarm")
        n_sims += len(actions) * cfg.n_scenarios
        window = self.objective_window(event, record)
        st1 = res1.stats(cfg.hypo, cfg.severe, cfg.hyper, cfg.hypo_min_duration, cfg.objective, cfg.terminal_minutes,
                         window)
        st1["J"] = st1["J"] + price
        hard_ok = st1["nominal_min"] >= cfg.severe
        screen_ok = hard_ok & self._screen(st1)
        order = sorted(range(len(actions)), key=lambda i: (not screen_ok[i], not hard_ok[i], st1["J"][i],
                                                          st1["risk"][i], actions[i].dose, actions[i].carbs,
                                                          actions[i].delay))

        # ---- etapa 2
        scen2 = sample_scenarios(problem, cfg.n_certify, self._rng(event.t, 2), cfg.scenarios)
        evaluated = {}   # índice -> estadísticas con 200 escenarios
        chosen = None
        queue = [i for i in order if hard_ok[i]]
        rounds = 0
        while queue and rounds < cfg.max_rounds and chosen is None:
            size = cfg.top_k * cfg.round_growth ** rounds
            batch, queue = queue[:size], queue[size:]
            n_sims += self._certify(batch, actions, scen2, problem, carbs_tau, evaluated, event, price, window)
            ok = [i for i in batch if evaluated[i]["certified"]]
            if ok:
                chosen = min(ok, key=lambda i: self._key(evaluated[i], actions[i]))
            rounds += 1
        if chosen is None:  # las más seguras de la etapa 1
            danger = st1["tbr70_mean"] if cfg.constraint == "tbr" else st1["violations"]
            safest = sorted(range(len(actions)), key=lambda i: (danger[i], -st1["nominal_min"][i],
                                                               st1["J"][i], actions[i].dose))
            batch = [i for i in safest if i not in evaluated][:cfg.top_k]
            n_sims += self._certify(batch, actions, scen2, problem, carbs_tau, evaluated, event, price, window)
            ok = [i for i in evaluated if evaluated[i]["certified"] and evaluated[i]["nominal_min"] >= cfg.severe]
            if ok:
                chosen = min(ok, key=lambda i: self._key(evaluated[i], actions[i]))
            else:
                chosen = min(evaluated, key=lambda i: (evaluated[i]["upper"], evaluated[i]["J"], actions[i].dose))

        best = evaluated[chosen]
        G = best["G"]
        dec = Decision(
            event=event, action=actions[chosen], certified=bool(best["certified"]), p_hypo_upper=float(best["upper"]),
            J=float(best["J"]), risk=float(best["risk"]), horizon=problem.horizon,
            t_rel=np.arange(G.shape[1]), G_nominal=G[0], G_low=np.percentile(G, 10, axis=0),
            G_high=np.percentile(G, 90, axis=0),
            candidates=[self._row(actions[i], evaluated[i]) for i in sorted(evaluated, key=lambda i: self._key(
                evaluated[i], actions[i]))],
            blocked=shield.reasons(), notes=list(shield.notes), n_simulations=n_sims,
            elapsed_s=time.perf_counter() - t_start)
        dec.text = explain(dec, cfg)
        return dec

    def objective_window(self, event, record):
        """Minutos del horizonte en que se mide J (decisión M29); None = todo el horizonte."""
        night = event.kind == "bedtime" or (event.kind == "review" and is_night(record.tod(event.t), self.cfg))
        return self.cfg.objective_minutes_night if night else self.cfg.objective_minutes

    def _certify(self, batch, actions, scen2, problem, carbs_tau, evaluated, event, price=None, window=None):
        if not batch:
            return 0
        cfg = self.cfg
        res = rollout([actions[i] for i in batch], scen2, problem, self.calc, cfg, self.config, carbs_tau,
                      rescue_now=event.kind == "alarm")
        st = res.stats(cfg.hypo, cfg.severe, cfg.hyper, cfg.hypo_min_duration, cfg.objective, cfg.terminal_minutes,
                       window)
        if price is not None:
            st["J"] = st["J"] + price[batch]
        upper, safe = self._certificate(st, cfg.n_certify)
        for j, i in enumerate(batch):
            evaluated[i] = {"J": st["J"][j], "risk": st["risk"][j], "violations": int(st["violations"][j]),
                            "severe": int(st["severe"][j]), "nominal_min": float(st["nominal_min"][j]),
                            "upper": float(upper[j]), "tbr70": float(st["tbr70_mean"][j]),
                            "certified": bool(safe[j] and st["nominal_min"][j] >= cfg.severe),
                            "insulin": float(res.insulin[j].mean()), "carbs": float(res.carbs[j].mean()),
                            "G": res.G[j]}
        return len(batch) * cfg.n_certify

    def _screen(self, st):
        """Etapa 1 (20 escenarios): ¿la acción parece cumplir la restricción?"""
        cfg = self.cfg
        ok = st["rescues_mean"] <= cfg.rescue_limit if cfg.rescue_limit is not None else True
        if cfg.constraint == "tbr":
            return (st["tbr70_mean"] <= cfg.tbr70_max) & (st["tbr54_mean"] <= cfg.tbr54_max) & ok
        screen_max = (cfg.screen_max_violations if cfg.screen_max_violations is not None
                      else max(1, int(cfg.epsilon * cfg.n_scenarios)))
        return (st["violations"] <= screen_max) & ok

    def _certificate(self, st, n):
        """Etapa 2: cota superior al 95 % de lo que se restringe, y si cumple.

        * ``"event"``: probabilidad de un evento de hipoglicemia (Clopper–Pearson) < ε.
        * ``"tbr"``: fracción esperada del horizonte bajo 70 y bajo 54 (t de Student) bajo sus metas
          (decisión M26). Se devuelve la cota del tiempo bajo 70.
        """
        cfg = self.cfg
        ok = True
        if cfg.rescue_limit is not None:  # rescates esperados en el horizonte bajo su tope (M30)
            ok = mean_upper(st["rescues_mean"], st["rescues_sd"], n, cfg.confidence) <= cfg.rescue_limit
        if cfg.constraint == "tbr":
            up70 = mean_upper(st["tbr70_mean"], st["tbr70_sd"], n, cfg.confidence)
            up54 = mean_upper(st["tbr54_mean"], st["tbr54_sd"], n, cfg.confidence)
            return up70, (up70 < cfg.tbr70_max) & (up54 < cfg.tbr54_max) & ok
        upper = clopper_pearson_upper(st["violations"], n, cfg.confidence)
        return upper, (upper < cfg.epsilon) & ok

    @staticmethod
    def _key(ev, action):
        return (ev["J"], ev["risk"], action.dose, action.carbs, action.delay)

    @staticmethod
    def _row(action, ev):
        return {"acción": action.describe(), "dosis": action.dose, "carbohidratos": action.carbs,
                "instante": action.delay, "J_min": round(ev["J"], 1), "riesgo": round(ev["risk"], 2),
                "violaciones": ev["violations"], "cota_hipo": round(ev["upper"], 4), "certificada": ev["certified"],
                "min_nominal": round(ev["nominal_min"], 1)}


def explain(dec, cfg):
    """Texto en español para la aplicación."""
    a = dec.action
    hours = dec.horizon / 60
    lo, hi = float(np.min(dec.G_low)), float(np.max(dec.G_high))
    head = f"{dec.event.label.capitalize()}: {a.describe()}."
    body = (f" Con esta acción, la glucosa prevista se mantiene entre {lo:.0f} y {hi:.0f} mg/dL en las próximas "
            f"{hours:.1f} h (80 % de los escenarios); tiempo esperado sobre {cfg.hyper:.0f}: {dec.J:.0f} min.")
    if cfg.constraint == "tbr":
        what = f"tiempo esperado bajo {cfg.hypo:.0f} mg/dL en las próximas {hours:.1f} h"
        if dec.certified:
            risk = f" {what.capitalize()}: menor que {100 * dec.p_hypo_upper:.1f} % (cota al {100 * cfg.confidence:.0f} %)."
        else:
            risk = (f" Atención: ninguna opción cumple la meta de seguridad; esta es la más segura ({what}: hasta "
                    f"{100 * dec.p_hypo_upper:.0f} %). Revise la glucosa pronto.")
    else:
        event = f"una hipoglicemia ({cfg.hypo_min_duration} min o más bajo {cfg.hypo:.0f} mg/dL)"
        if dec.certified:
            risk = (f" Probabilidad de {event}: menor que {100 * dec.p_hypo_upper:.1f} % "
                    f"(cota al {100 * cfg.confidence:.0f} %).")
        else:
            risk = (f" Atención: ninguna opción cumple la meta de seguridad; esta es la más segura (cota de "
                    f"{100 * dec.p_hypo_upper:.0f} % de {event}). Revise la glucosa pronto.")
    extra = ""
    if dec.notes:
        extra = " Reglas activas: " + "; ".join(dec.notes) + "."
    return head + body + risk + extra
