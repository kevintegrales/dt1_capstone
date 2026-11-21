"""Biblioteca de presets (Propuesta secc. 5): una política RL por tipo de paciente.

Los tipos se definen solo con **p1** (efectividad de la glucosa) y **p3** (sensibilidad a la insulina), los
parámetros que se re-estiman con el CGM (Propuesta: «presets por parámetros identificables»). Así a un paciente real
se le asigna su preset con su gemelo ajustado. Los cortes salen **solo de la población de entrenamiento**
(``rl/population.py``, split ``train``):

* p1 < 0,005 (la glucosa casi no vuelve sola a Gb; como los niños del artículo): 2 tipos, cortados en la mediana
  de p3 de ese grupo;
* p1 ≥ 0,005: 3 tipos, cortados en los terciles de p3 de ese grupo.
"""

P1_CUT = 0.005
P3_CUT_LOW_P1 = 1.95e-5            # mediana de p3 con p1 < 0,005 (población de entrenamiento)
P3_CUTS_HIGH_P1 = (6.9e-6, 1.36e-5)  # terciles de p3 con p1 ≥ 0,005

NAMES = ("p1 bajo · p3 baja", "p1 bajo · p3 alta", "p1 alto · p3 baja", "p1 alto · p3 media", "p1 alto · p3 alta")


def preset_of(params):
    """Tipo de paciente (0–4) según su p1 y su p3 (los del gemelo, en la práctica)."""
    p1, p3 = params["p1"], params["p3"]
    if p1 < P1_CUT:
        return 0 if p3 < P3_CUT_LOW_P1 else 1
    lo, hi = P3_CUTS_HIGH_P1
    return 2 if p3 < lo else (3 if p3 < hi else 4)


def model_path(k):
    return f"modelos_rl/preset{k}/final"


def training_patients(k, n_train=100):
    """Pacientes de entrenamiento del tipo ``k``: los de la cohorte del MPC y de la población de entrenamiento."""
    from mpc.virtual_patients import cohort

    from .env import SMART3, cohort_calcs
    from .population import population
    pats = [p.with_calc(c) for p, c in zip(cohort(), cohort_calcs())]
    pats += population("train", n_train, calc_over=SMART3)
    return [p for p in pats if preset_of(p.params) == k]
