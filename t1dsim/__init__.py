"""t1dsim: simulador glucosa-insulina con ejercicio (Deichmann et al., 2023).

Gemelo digital del asesor de dosificación: lo usan el MPC (para probar acciones), el RL
(como entorno de entrenamiento) y, con efectos extra, el mundo de prueba (para evaluar).
Ver ``docs/simulador_explicado.md``.
"""

from .config import VANILLA, ModelConfig
from .integrate import SimResult, simulate
from .layout import INPUT_NAMES, N_INPUTS, N_STATES, STATE_NAMES, S, U
from .params import PARAM_NAMES, default_params, load_original, to_matrix, update
from .steady_state import Ib_from_ub, initial_state, initial_states, ub_from_Ib

__all__ = [
    "ModelConfig", "VANILLA", "simulate", "SimResult",
    "STATE_NAMES", "INPUT_NAMES", "PARAM_NAMES", "N_STATES", "N_INPUTS", "S", "U",
    "default_params", "load_original", "to_matrix", "update",
    "initial_state", "initial_states", "ub_from_Ib", "Ib_from_ub",
]
__version__ = "0.1.0"
