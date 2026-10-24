"""Interruptores del modelo.

Con todos apagados (valor por defecto) el simulador es exactamente el modelo del artículo.
Los tres módulos de esta configuración son los del «mundo de prueba» (Fase 9): efectos que
el planificador (MPC) y la política (RL) no conocen y que solo se usan para evaluar.

Las demás modificaciones del Informe de Avance no cambian las ecuaciones y por eso no
necesitan interruptor aquí:

* sensor CGM (Fase 4): se elige con :class:`t1dsim.sensor.SensorModel`;
* ejercicio desde la FC (Fase 5): solo cambia cómo se calcula la entrada ``AC``;
* basal constante (Fase 3): solo cambia cómo se calcula la entrada ``ub``;
* residuo anaeróbico (Fase 7): se suma a la glucosa que ve el sensor (entrada ``ran``).
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ModelConfig:
    """Qué módulos extra están activos."""

    glucagon: bool = False              # contrarregulación por glucagón
    circadian: bool = False             # sensibilidad a la insulina variable en el día
    exercise_absorption: bool = False   # el ejercicio acelera la absorción de insulina

    def as_array(self):
        """Forma que entiende el núcleo compilado (0.0 = apagado, 1.0 = activo)."""
        return np.array([float(self.glucagon), float(self.circadian), float(self.exercise_absorption)])

    @classmethod
    def test_world(cls):
        """Todos los módulos del mundo de prueba activos."""
        return cls(glucagon=True, circadian=True, exercise_absorption=True)


VANILLA = ModelConfig()
