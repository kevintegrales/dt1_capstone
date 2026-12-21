"""Mundo de prueba (Fase 9; Informe, secc. 5.4 y Anexo A.1).

Evaluar una estrategia en el mismo modelo con que decide infla los resultados. El mundo de
prueba es una versión del simulador con efectos que el planificador (MPC) y la política (RL)
**no** conocen. Nunca se usa para planificar ni para entrenar; solo para evaluar.

Diferencias con el modelo con que se decide:

1. **Contrarregulación por glucagón** (inspirada en Dalla Man et al., 2014): bajo un umbral
   de glucosa aparece una producción extra H que crece con la distancia al umbral:
   dH/dt = (k·max(0, Gth − G) − H)/τ, y dQ1/dt += H. Forma simplificada (supuesto del
   equipo); en DT1 esta respuesta suele estar reducida, por eso se muestrea en rangos amplios.
2. **Sensibilidad intradiaria** (inspirada en Visentin et al., 2018):
   p3(t) = p3·(1 + A·cos(2π(t − φ)/1440)), con promedio diario igual a p3; mínima sensibilidad
   12 h después de φ (por defecto, máxima a las 18:00 y mínima a las 6:00: fenómeno del alba).
3. **Ejercicio y absorción de insulina** (inspirada en Frank et al., 2018): k1 y k2 se
   multiplican por 1 + κ·fY·Y/Yref (Yref = 60 % VO2máx).
4. **Paciente distinto del estimado**: parámetros muestreados del intervalo de confianza del
   ajuste (MPC) o fuera del rango de entrenamiento (RL), y otro ruido de sensor.
"""

from dataclasses import dataclass, field

import numpy as np

from .config import ModelConfig
from .params import update
from .sensor import SensorModel
from .simulator import Simulator

# Rangos de muestreo de los módulos (supuestos del equipo, documentados en el plan, Fase 9)
GLUCAGON_RANGES = {"glu_Gth": (70.0, 90.0), "glu_k": (0.0, 0.05), "glu_tau": (5.0, 20.0)}
CIRCADIAN_RANGES = {"circ_A": (0.0, 0.3), "circ_phi": (960.0, 1200.0)}
ABSORPTION_RANGES = {"abs_kappa": (0.2, 1.0)}
# Otro sensor, más ruidoso que el del planificador (σ ≈ 18 contra 12 mg/dL; MARD del ruido ≈ 9 %, del orden
# del FreeStyle Libre 2). Antes era noise_scale=1.5 y pacf=0.8 (σ ≈ 29 mg/dL, MARD ≈ 14 %), más ruidoso que
# cualquier sensor actual; se corrigió al construir el MPC (archivo/planes_y_bitacoras/plan_mpc.md, decisión M14).
TEST_SENSOR = SensorModel(noise_scale=1.25, pacf=0.75)


def sample_module_params(params, rng):
    """Muestra los parámetros de los tres módulos en sus rangos."""
    values = {}
    for ranges in (GLUCAGON_RANGES, CIRCADIAN_RANGES, ABSORPTION_RANGES):
        for name, (lo, hi) in ranges.items():
            values[name] = float(rng.uniform(lo, hi))
    return update(params, **values)


def perturb_params(params, rng, rel=0.3, names=("p1", "p3", "b", "q1", "q2")):
    """Paciente fuera del rango de entrenamiento: factores log-normales de ±``rel`` (aprox.)."""
    values = {name: params[name] * float(np.exp(rng.normal(0.0, rel))) for name in names}
    return update(params, **values)


@dataclass
class TestWorld:
    """Pacientes «reales» para evaluar, con su configuración y su sensor."""

    __test__ = False  # no es una prueba de pytest (el nombre empieza con «Test»)

    params: list
    config: ModelConfig = field(default_factory=ModelConfig.test_world)
    sensor: SensorModel = TEST_SENSOR

    def simulator(self, **kwargs):
        return Simulator(self.params, config=self.config, sensor=self.sensor, **kwargs)


def make_test_world(base, n=1, seed=0, fit=None, rel=0.3, config=None, sensor=TEST_SENSOR):
    """Crea ``n`` pacientes para el mundo de prueba.

    * Con ``fit`` (un :class:`~t1dsim.fit.FitResult`), p1, p3 y Gb se muestrean de su
      intervalo de confianza: así el paciente simulado no es la estimación puntual que usa el
      MPC (Informe, secc. 5.4).
    * Sin ``fit``, los parámetros se perturban un ±``rel`` (fuera del rango de entrenamiento del RL).
    """
    rng = np.random.default_rng(seed)
    bases = fit.sample_params(rng, n) if fit is not None else [perturb_params(base, rng, rel) for _ in range(n)]
    patients = [sample_module_params(p, rng) for p in bases]
    return TestWorld(params=patients, config=config or ModelConfig.test_world(), sensor=sensor)
