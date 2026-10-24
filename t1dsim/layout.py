"""Orden fijo de estados, entradas y parámetros.

Todo el simulador trabaja con arreglos de números. Este archivo dice qué significa
cada posición, para no usar índices «a mano» en el resto del código.
"""

# ---------------------------------------------------------------------------
# Estados: los 14 del modelo de Deichmann (mismo orden que el código original)
# más dos extensiones que no afectan al modelo base.
# ---------------------------------------------------------------------------
STATE_SPECS = [
    ("x1", "μU", "insulina subcutánea, compartimento 1"),
    ("x2", "μU", "insulina subcutánea, compartimento 2"),
    ("I", "μU/mL", "insulina plasmática"),
    ("X", "1/min", "acción remota de la insulina"),
    ("Q1", "mg/kg", "glucosa en plasma"),
    ("Q2", "mg/kg", "glucosa en compartimento remoto"),
    ("Y", "counts/min", "intensidad de ejercicio filtrada"),
    ("Z", "-", "aumento de sensibilidad a la insulina por ejercicio"),
    ("rGU", "1/min", "captación de glucosa independiente de insulina"),
    ("rGP", "1/min", "producción de glucosa independiente de insulina"),
    ("tPA", "min", "duración de la sesión en curso"),
    ("PAint", "counts", "AC acumulado en la sesión"),
    ("rdepl", "1/min", "caída de producción por depleción de glucógeno"),
    ("th", "min", "tiempo en alta intensidad"),
    # Extensiones (Fases 4 y 9)
    ("Gcgm", "mg/dL", "glucosa intersticial que ve el sensor (retardo de primer orden)"),
    ("H", "mg/kg/min", "producción extra por contrarregulación (solo mundo de prueba)"),
]
STATE_NAMES = [s[0] for s in STATE_SPECS]
S = {name: i for i, name in enumerate(STATE_NAMES)}
N_STATES = len(STATE_NAMES)
N_BASE_STATES = 14

# Estados que el filtro de Kalman del MPC corregiría (el resto se propaga en lazo abierto).
GLUCOSE_STATES = (S["X"], S["Q1"], S["Q2"])
OPEN_LOOP_STATES = tuple(i for i in range(N_BASE_STATES) if i not in GLUCOSE_STATES)

# ---------------------------------------------------------------------------
# Entradas por minuto (constantes dentro de cada minuto, como el código original)
# ---------------------------------------------------------------------------
INPUT_SPECS = [
    ("u", "μU/min", "insulina rápida (bolos)"),
    ("ub", "μU/min", "insulina basal"),
    ("AC", "counts/min", "intensidad de ejercicio en counts de acelerómetro"),
    ("Ra", "mg/min", "aparición de glucosa desde las comidas"),
    ("d", "mg/kg/min", "perturbación aditiva en dQ1/dt (filtro de Kalman del MPC); 0 = modelo original"),
    ("ran", "mg/dL", "residuo anaeróbico sumado a la glucosa que ve el sensor (Fase 7)"),
    ("I_in", "μU/mL", "insulina plasmática medida usada en vez del modelo de insulina; NaN = no se usa"),
    ("tod", "min", "hora del día en minutos [0, 1440) (solo sensibilidad intradiaria)"),
]
INPUT_NAMES = [s[0] for s in INPUT_SPECS]
U = {name: i for i, name in enumerate(INPUT_NAMES)}
N_INPUTS = len(INPUT_NAMES)
