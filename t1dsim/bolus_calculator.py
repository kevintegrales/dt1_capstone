"""Calculadora de bolo del código original (``functions/bolus_calc.py``).

bolo [U] = carbohidratos/ICR + (glucosa - objetivo)/CF, redondeado a la escala del lápiz y
nunca negativo. Se usa para reproducir la Fig. 4 y es la base del baseline clínico y de la
política base del MPC (a la que se agregarán las reducciones por ejercicio de Riddell et al.).
"""

import numpy as np

# Valores del paciente estándar del código original (fullday_simulations.py)
DEFAULT_TARGET = 120.0  # mg/dL
DEFAULT_ICR = 17.0      # g de carbohidratos por U
DEFAULT_CF = 28.0       # mg/dL que baja 1 U


def bolus_units(carbs_g, glucose, target=DEFAULT_TARGET, icr=DEFAULT_ICR, cf=DEFAULT_CF, step=0.5):
    """Bolo recomendado [U]. Acepta números o arreglos (una recomendación por fila)."""
    bolus = np.asarray(carbs_g, dtype=float) / icr + (np.asarray(glucose, dtype=float) - target) / cf
    bolus = np.round(bolus / step) * step  # np.round: igual que el original (redondeo al par)
    return np.maximum(bolus, 0.0)
