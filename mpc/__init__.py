"""mpc: control predictivo por escenarios sobre el gemelo digital ``t1dsim``.

En cada evento (comida, antes del ejercicio, revisión cada 30 min, alarma de glucosa baja y
hora de dormir) estima el estado del paciente con un filtro de Kalman, simula todas las
acciones seguras en escenarios inciertos y recomienda la que deja menos tiempo sobre 180 mg/dL
con probabilidad de hipoglicemia certificada bajo 5 %. Ver ``archivo/planes_y_bitacoras/plan_mpc.md`` y
``docs/mpc_explicado.md``.
"""

from .actions import Action, enumerate_actions
from .config import (CURRENT_CALC, CURRENT_MPC, CURRENT_SAFETY, CalculatorSettings, EstimatorSettings, MPCConfig,
                     SafetyConfig, ScenarioSettings)
from .controller import Decision, MPCController, clopper_pearson_upper
from .estimation import StateEstimator, observability
from .events import Event, PlannedSession
from .strategies import CalculatorStrategy, MPCStrategy

__all__ = [
    "Action", "enumerate_actions", "CURRENT_CALC", "CURRENT_MPC", "CURRENT_SAFETY", "CalculatorSettings", "EstimatorSettings", "MPCConfig", "SafetyConfig",
    "ScenarioSettings", "Decision", "MPCController", "clopper_pearson_upper", "StateEstimator", "observability",
    "Event", "PlannedSession", "CalculatorStrategy", "MPCStrategy",
]
