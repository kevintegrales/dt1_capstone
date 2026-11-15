"""Patrón de comidas de una persona: a qué horas suele comer y cuánto (habilidad «comidas anticipadas»).

Del historial se toman las comidas principales de cada día (las ``n_meals`` de más gramos) y se agrupan por hora del
día en ``n_meals`` grupos (k-medias en una dimensión, con el día contado desde ``day_start``). De cada grupo queda:

* la **ventana** horaria (percentiles 10 y 90 de la hora, con un ancho mínimo),
* los **gramos** típicos (mediana y dispersión logarítmica) y
* la **probabilidad** de que ese día haya una comida en la ventana.

Con eso el MPC puede contar con que «entre las 13:00 y las 14:30 probablemente almuerza ~60 g» sin que la persona
lo anuncie. La probabilidad importa: si la comida no llega, el MPC no debe haber apostado todo a ella.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class MealSlot:
    tod_lo: float          # min desde las 00:00 (puede pasar de 1440 si la ventana cruza la medianoche)
    tod_hi: float
    tod_median: float
    grams: float           # mediana
    grams_log_sd: float
    prob: float            # fracción de días con una comida en la ventana

    def contains(self, tod):
        return self.tod_lo <= tod <= self.tod_hi or self.tod_lo <= tod + 1440 <= self.tod_hi


def _kmeans_1d(x, k, iters=50):
    centers = np.percentile(x, np.linspace(0, 100, 2 * k + 1)[1::2])
    for _ in range(iters):
        label = np.argmin(np.abs(x[:, None] - centers[None]), axis=1)
        new = np.array([x[label == j].mean() if np.any(label == j) else centers[j] for j in range(k)])
        if np.allclose(new, centers):
            break
        centers = new
    return centers, label


def learn_meal_pattern(days_meals, n_meals=3, min_grams=10.0, day_start=240.0, min_halfwidth=30.0, min_days=7):
    """``days_meals``: por día, lista de (hora del día [min], gramos). Devuelve los ``MealSlot`` ordenados por hora.

    Devuelve [] si hay menos de ``min_days`` días con comidas (no hay patrón que aprender).
    """
    main = []
    for meals in days_meals:
        big = sorted([(g, (t - day_start) % 1440) for t, g in meals if g >= min_grams], reverse=True)[:n_meals]
        main.append([(t, g) for g, t in big])
    with_meals = [m for m in main if m]
    if len(with_meals) < min_days:
        return []
    t = np.array([t for m in main for t, _ in m])
    g = np.array([g for m in main for _, g in m])
    k = min(n_meals, len(np.unique(t)))
    centers, label = _kmeans_1d(t, k)
    slots = []
    for j in np.argsort(centers):
        tj, gj = t[label == j], g[label == j]
        if len(tj) < 3:
            continue
        lo, hi, med = np.percentile(tj, [10, 90, 50])
        lo, hi = min(lo, med - min_halfwidth), max(hi, med + min_halfwidth)
        hits = sum(1 for m in main if any(lo <= tm <= hi for tm, _ in m))
        slots.append(MealSlot(tod_lo=float(lo + day_start), tod_hi=float(hi + day_start), tod_median=float(med + day_start),
                              grams=float(np.median(gj)), grams_log_sd=float(np.std(np.log(gj))),
                              prob=hits / len(main)))
    return slots


def pattern_score(slots, days_meals, min_grams=10.0):
    """Qué tan bien anticipa el patrón días que no vio: por ventana, fracción de días con comida dentro
    (``acierto``); y fracción de las comidas ≥ ``min_grams`` que caen en alguna ventana (``cobertura``)."""
    if not slots or not days_meals:
        return None
    hit = np.zeros(len(slots))
    inside = total = 0
    err = []
    for meals in days_meals:
        big = [(t, g) for t, g in meals if g >= min_grams]
        for i, s in enumerate(slots):
            in_slot = [g for t, g in big if s.contains(t)]
            if in_slot:
                hit[i] += 1
                err.append(abs(np.log(max(in_slot) / s.grams)))
        total += len(big)
        inside += sum(1 for t, _ in big if any(s.contains(t) for s in slots))
    return {"acierto": (hit / len(days_meals)).tolist(), "cobertura": inside / max(1, total),
            "error_gramos_log": float(np.median(err)) if err else float("nan")}
