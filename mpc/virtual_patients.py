"""Cohorte de evaluación (Informe 5.4: al menos cinco pacientes) y su paciente «real».

* **Gemelo** (:class:`VirtualPatient`): la estimación puntual con que planifica el MPC y con
  que se calibra la calculadora.
* **Paciente real** (:func:`real_patient`): sus parámetros se muestrean del intervalo de
  confianza (o con desviaciones relativas, si no hay ajuste) y tiene los efectos del mundo de
  prueba que el gemelo no conoce (glucagón, sensibilidad intradiaria, absorción acelerada por
  ejercicio) y otro sensor (Informe 5.4; :mod:`t1dsim.test_world`).

Pacientes (decisión M12):

* los **5 niños del artículo**, con sus p1, p3, Ib y peso personalizados. Su Gb cambió mucho
  entre días en el artículo (de 30 a 177 mg/dL); se usa el promedio de los dos días acotado a
  [100, 140] mg/dL, es decir, una basal bien titulada (el asesor es de bolos y carbohidratos);
* **HUPA-0027**, con la mediana de p1, p3 y Gb de sus ajustes de 3 días
  (`resultados/gemelo_datos_reales/resultados_plataforma.md`), 70 kg (supuesto) y su basal típica de 19 U/día. Es el
  p3 del ajuste con comidas libres, no el de D11: D11 lo achica por atenuación y sirve para
  pronosticar, no para dosificar (decisión M12b).
"""

from dataclasses import dataclass, field, replace

import numpy as np

from t1dsim import datasets as ds
from t1dsim.inputs import ub_from_daily_basal
from t1dsim.params import default_params, load_original, update
from t1dsim.steady_state import Ib_from_ub, ub_from_Ib
from t1dsim.test_world import sample_module_params

from .config import CalculatorSettings, ScenarioSettings


@dataclass
class VirtualPatient:
    name: str
    params: dict                     # gemelo (estimación puntual)
    basal_u_per_day: float
    daily_carbs: float               # g/día típicos (para generar los días)
    calc: CalculatorSettings = field(default_factory=CalculatorSettings)
    meal_f: float = 1.0              # referencia de absorción de las comidas
    meal_tau: float = 40.0
    info: dict = field(default_factory=dict)

    @property
    def weight(self):
        return self.params["BW"]

    def with_calc(self, calc):
        return replace(self, calc=calc)


def _consistent(params, basal_u_per_day):
    """Ib coherente con la basal inyectada (la basal es un dato; Ib es su equilibrio)."""
    return update(params, Ib=float(Ib_from_ub(ub_from_daily_basal(basal_u_per_day), params)))


def child(i):
    days = [ds.patient_day_raw(i, d) for d in (1, 2)]
    info = days[0][2]
    Gb = float(np.clip(np.mean([d[2]["Gb"] for d in days]), 100.0, 140.0))
    params = load_original(f"patient{i}", Gb=Gb, Ib=float(info["Ib"]), BW=float(info["w"]))
    basal = float(ub_from_Ib(info["Ib"], params) * 1440 / 1e6)
    carbs = float(np.mean([d[1]["meal"].sum() / 1e3 for d in days]))
    return VirtualPatient(name=f"niño {i}", params=_consistent(params, basal), basal_u_per_day=basal,
                          daily_carbs=carbs, info={"fuente": "Deichmann et al. (2023), datos de niños",
                                                   "Gb_dias": [float(d[2]["Gb"]) for d in days]})


# Medianas de los ajustes con ventana de 3 días (resultados/gemelo_datos_reales/resultados_plataforma.md, secc. 5).
HUPA_0027 = {"p1": 1.88e-3, "p3": 5.09e-6, "Gb": 119.0, "BW": 70.0, "basal": 19.0, "daily_carbs": 120.0}


def hupa_0027():
    h = HUPA_0027
    params = default_params(p1=h["p1"], p3=h["p3"], Gb=h["Gb"], BW=h["BW"])
    return VirtualPatient(name="HUPA-0027", params=_consistent(params, h["basal"]), basal_u_per_day=h["basal"],
                          daily_carbs=h["daily_carbs"],
                          info={"fuente": "HUPA-UCM (CC BY 4.0), parámetros agregados", "weight_assumed": True})


def cohort():
    return [child(i) for i in range(1, 6)] + [hupa_0027()]


def sampled_patient(base, i, seed=9000):
    """Paciente virtual ``i`` de la cohorte grande: ``base`` con otra sensibilidad, peso, basal, Gb y carbohidratos."""
    rng = np.random.default_rng([seed, i])
    scale = {k: float(np.exp(rng.normal(0.0, sd))) for k, sd in (("p1", 0.3), ("p3", 0.3), ("BW", 0.15),
                                                                  ("basal", 0.15), ("carbs", 0.2))}
    params = update(base.params, p1=base.params["p1"] * scale["p1"], p3=base.params["p3"] * scale["p3"],
                    BW=base.params["BW"] * scale["BW"],
                    Gb=float(np.clip(base.params["Gb"] + rng.normal(0.0, 8.0), 95.0, 145.0)))
    basal = base.basal_u_per_day * scale["BW"] * scale["basal"]
    return VirtualPatient(name=f"v{i:04d}", params=_consistent(params, basal), basal_u_per_day=basal,
                          daily_carbs=base.daily_carbs * scale["BW"] * scale["carbs"],
                          info={"fuente": f"sorteado alrededor de {base.name}", "base": base.name})


def real_patient(patient, rng, settings=None, fit=None, modules=True):
    """Parámetros del paciente «real»: incertidumbre del ajuste + efectos del mundo de prueba."""
    settings = settings or ScenarioSettings()
    base = patient.params
    if fit is not None:
        draw = fit.sample_params(rng, 1)[0]
        values = {k: draw[k] for k in ("p1", "p3", "Gb")}
    else:
        values = {name: base[name] * float(np.exp(rng.normal(0.0, sd))) for name, sd in settings.param_log_sd}
        values["Gb"] = max(60.0, base["Gb"] + float(rng.normal(0.0, settings.Gb_sd)))
    params = update(base, **values)
    return sample_module_params(params, rng) if modules else params
