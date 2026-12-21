"""Configuración del MPC: todos los números con nombre, su valor por defecto y su fuente.

* :class:`MPCConfig`: escenarios, horizontes, acciones y restricción (Propuesta secc. 4 y 7;
  Informe secc. 5.3 y Anexo A.2).
* :class:`SafetyConfig`: reglas del escudo de seguridad. **Valores a acordar con el médico**;
  los de aquí son puntos de partida (plan del MPC, secc. 3.3).
* :class:`CalculatorSettings`: calculadora de bolo de la línea base y de la política base
  del rollout (con las reducciones de Riddell et al., 2017).
* :class:`ScenarioSettings`: cuánta incertidumbre se muestrea en los escenarios.
* :class:`EstimatorSettings`: filtro de Kalman (UKF) sobre los estados de glucosa.
"""

from dataclasses import dataclass, field

CARB_OPTIONS = (0.0, 10.0, 15.0, 20.0, 30.0, 45.0)   # g (Propuesta, secc. 4)
DELAY_OPTIONS = (0, 15, 30)                          # min: instante del bolo en las comidas


@dataclass(frozen=True)
class CalculatorSettings:
    """Calculadora de bolo estándar (ICR, CF, objetivo, IOB) con las reglas de Riddell et al. (2017)."""

    icr: float = 17.0                  # g de carbohidratos por U (paciente estándar del código original)
    cf: float = 28.0                   # mg/dL que baja 1 U
    target: float = 120.0              # mg/dL
    step: float = 1.0                  # escala del lápiz [U]
    riddell: bool = True               # reducir el bolo si hay ejercicio después de la comida
    pre_exercise_snack: bool = True    # carbohidratos antes del ejercicio según el CGM (Riddell)
    exercise_window: int = 180         # min: ejercicio que empieza dentro de esta ventana reduce el bolo
    correction_threshold: float = 200.0  # mg/dL: la línea base corrige sobre este valor…
    correction_min_gap: int = 180        # …si pasaron estos minutos desde el último bolo
    rescue_threshold: float = 70.0     # regla de los 15: 15 g si G < 70, revisar a los 15 min
    rescue_grams: float = 15.0
    rescue_every: int = 15
    rescue_tau: float = 20.0           # min: absorción rápida (tabletas o jugo; decisión M11)
    rescue_smart: bool = False         # regla de los 15 «inteligente» (M30): no repetir el rescate si el CGM
    rescue_rising_slope: float = 0.5   # ya sube más que esto [mg/dL/min] dentro de la ventana del episodio
    rescue_episode_wait: int = 30      # min tras un rescate en que se espera mientras el CGM suba
    rescue_confirm: int = 1            # lecturas seguidas bajo el umbral para rescatar (M32; 1 = como antes)…
    rescue_urgent: float = 55.0        # …salvo que una lectura esté bajo esto: se rescata de inmediato
    rescue_skip_rising: bool = False   # M32: no rescatar (salvo urgencia) si la tendencia de las últimas 3
                                       # lecturas (10 min) es de subida: con el ruido del CGM, 3 lecturas dicen hacia dónde va
    bedtime_threshold: float = 120.0   # colación si el CGM está bajo este valor al dormir
    bedtime_grams: float = 15.0
    bedtime_grams_after_exercise: float = 20.0
    afternoon_tod: float = 840.0       # 14:00: ejercicio desde esta hora cuenta como «de tarde»


@dataclass(frozen=True)
class SafetyConfig:
    """Escudo de seguridad (Propuesta secc. 4; Informe A.2). Valores a acordar con el médico."""

    no_bolus_below: float = 90.0       # mg/dL: sin corrección bajo este CGM
    min_correction_glucose: float = 150.0  # mg/dL: solo se corrige sobre este CGM (decisión M23)
    falling_slope: float = -1.0        # mg/dL/min: «bajando» si la pendiente es menor
    slope_window: int = 30             # min de CGM para estimar la pendiente
    min_gap_correction: int = 120      # min desde el último bolo para poder corregir
    max_iob_fraction_of_basal: float = 0.7   # correcciones: IOB + dosis ≤ esta fracción de la basal diaria…
    max_iob_units: float | None = None       # …o este tope absoluto, si se da
    max_injections_per_day: int = 8    # las correcciones no pueden pasar este total; los bolos de comida no se bloquean
    extra_carbs_budget_g: float = 60.0  # carbohidratos extra al día (los rescates nunca se bloquean)
    anaerobic_kinds: tuple = ("strength", "intervals")
    anaerobic_window: int = 180         # min después de la sesión con corrección conservadora
    anaerobic_threshold: float = 250.0  # mg/dL: solo corregir sobre este valor…
    anaerobic_fraction: float = 0.5     # …y como máximo esta fracción de la corrección de la calculadora
    # Stock de inyecciones e ingestas (decisión M29). Por defecto, apagado (comportamiento anterior).
    stock: bool = False                 # True: el tope de inyecciones cuenta también los bolos de comida
    max_injections_stock: int = 8       # bolos al día (comidas + correcciones; la basal no cuenta)
    max_snacks_per_day: int | None = None  # ingestas extra al día (colaciones, pre-ejercicio, rescates);
                                           # los rescates de la alarma nunca se bloquean, pero cuentan
    snack_rescue_reserve: int = 1       # ingestas del stock que se guardan para un rescate
    snacks_exclude_rescues: bool = False  # M32: el stock cuenta solo colaciones y pre-ejercicio (sin reserva);
                                          # los rescates van por su propio presupuesto
    typical_meal_tods: tuple = (450.0, 810.0, 1200.0)  # horas típicas de las comidas (historial): 7:30, 13:30, 20:00
    meal_reserve_window: int = 90       # min: una comida típica «pendiente» si su hora + esto aún no pasa
    stock_day_start_tod: float = 360.0  # el día del stock empieza a esta hora (6:00), no a medianoche
    bedtime_snack_reserved: bool = False  # una colación al día reservada para la hora de dormir: no cuenta en el
                                          # tope de colaciones (pruebas finales, «MPC noche»)


@dataclass(frozen=True)
class ScenarioSettings:
    """Incertidumbre de los escenarios (Propuesta secc. 7). Desviaciones en escala logarítmica."""

    carb_log_sd: float = 0.25           # error de la estimación de carbohidratos por foto
    meal_f_log_sd: float = 0.2          # fracción absorbida de cada comida
    meal_tau_log_sd: float = 0.25       # tiempo de máxima aparición
    exercise_intensity_log_sd: float = 0.15
    exercise_duration_log_sd: float = 0.15
    param_log_sd: tuple = (("p1", 0.25), ("p3", 0.25))  # si no hay FitResult con su covarianza
    Gb_sd: float = 10.0                 # mg/dL, si no hay FitResult
    sample_state: bool = True           # muestrear el estado actual de la covarianza del UKF
    meal_memory: int = 360              # min: comidas pasadas que aún se absorben


@dataclass(frozen=True)
class EstimatorSettings:
    """UKF sobre z = (X, Q1, Q2, Gcgm, d, s) (Propuesta secc. 7, «filtrar solo lo observable»; s: decisión M22)."""

    mode: str = "ukf"                   # "ukf"; "level" = solo reconstrucción + nivel ajustado al CGM (ablación);
                                        # "open_loop" = solo reconstrucción
    # Valores elegidos con el pronóstico a 30–240 min en la primera mitad de la ventana de HUPA-0027
    # (archivo/planes_y_bitacoras/plan_mpc.md, decisión M3; resultados en resultados/gemelo_datos_reales/resultados_plataforma.md).
    R: float = 10.0 ** 2                # varianza del CGM [(mg/dL)²]
    # Desviaciones del ruido de proceso por minuto (escala del estado):
    q_X_rel: float = 0.01               # X: fracción de la acción basal Xb
    q_Q1: float = 1.0                   # mg/kg
    q_Q2: float = 1.0                   # mg/kg
    q_Gcgm: float = 0.8                 # mg/dL
    q_d: float = 0.15                   # mg/kg/min (caminata aleatoria de la perturbación)
    q_s: float = 0.01                   # sensibilidad relativa s (multiplica a p3): caminata por √min (M22)
    estimate_sensitivity: bool = True   # False = s fija en 1 (UKF de 5 estados de la Propuesta)
    s_bounds: tuple = (0.3, 3.0)
    # Incertidumbre inicial (y tras un reinicio):
    p0_X_rel: float = 0.3
    p0_G: float = 20.0                  # mg/dL (Q1, Q2 y Gcgm)
    p0_d: float = 0.3                   # mg/kg/min
    p0_s: float = 0.25                  # incertidumbre inicial de s (la misma del muestreo de p3)
    d_bounds: tuple = (-3.0, 5.0)       # mg/kg/min
    cgm_range: tuple = (40.0, 400.0)    # lecturas en el tope del sensor son censuradas («al menos 400»)
    nis_threshold: float = 10.83        # χ²(1) al 99.9 %
    nis_strikes: int = 3                # lecturas seguidas fuera de banda → reinicio
    reconstruction_window: int = 1440   # min de historia para reconstruir (24 h)
    alpha: float = 1.0                  # puntos sigma (Merwe): α = 1, β = 2, κ = 0
    beta: float = 2.0
    kappa: float = 0.0


# Para pronosticar con datos reales cada 15 min y los parámetros D11 (HUPA-0027; decisión M19):
# confiar casi del todo en la lectura y dejar que d siga la tendencia, que se apaga en 15 min.
# Elegidos en la primera mitad de la ventana 1; ver resultados/gemelo_datos_reales/resultados_plataforma.md. Con lecturas
# cada 5 min y más ruido (mundo de prueba) el filtro perseguiría el ruido: el MPC usa los valores
# por defecto de EstimatorSettings.
PLATFORM_15MIN = EstimatorSettings(R=4.0 ** 2, q_d=0.8)
PLATFORM_15MIN_TAU_D = 15.0


@dataclass(frozen=True)
class MPCConfig:
    """Parámetros del MPC (Propuesta secc. 7; Informe 5.3)."""

    n_scenarios: int = 20               # etapa 1
    n_certify: int = 200                # etapa 2
    top_k: int = 5                      # candidatas de la primera ronda de la etapa 2
    max_rounds: int = 4                 # rondas de certificación si ninguna pasa (decisión M5)…
    round_growth: int = 2               # …cada una con el doble de candidatas (5, 10, 20, 40; decisión M21)
    constraint: str = "event"           # "event": P(evento de hipoglicemia) < ε (Propuesta);
                                        # "tbr": tiempo esperado bajo 70 y 54 bajo sus metas (decisión M26)
    epsilon: float = 0.05               # cota de P(G < 70) exigida
    tbr70_max: float = 0.04             # modo "tbr": fracción esperada del horizonte bajo 70 (consenso: 4 %)
    tbr54_max: float = 0.01             # modo "tbr": bajo 54 (consenso: 1 %)
    confidence: float = 0.95            # cota unilateral (Clopper–Pearson; en modo "tbr", t de Student)
    hypo: float = 70.0
    hypo_min_duration: int = 15         # evento de hipoglicemia: ≥ 15 min seguidos bajo 70 (consenso CGM)
    severe: float = 54.0                # piso duro del escenario nominal
    hyper: float = 180.0
    screen_max_violations: int | None = None  # etapa 1: violaciones toleradas en 20 escenarios; None = max(1, ⌊ε·20⌋)
    max_dose: float = 10.0              # U (Informe 5.3)
    meal_dose_margin: float = 3.0       # en comidas, el tope sube a dosis de la calculadora + esto (M10)
    dose_step: float = 1.0              # escala del lápiz
    carb_options: tuple = CARB_OPTIONS
    delay_options: tuple = DELAY_OPTIONS
    horizon_meal: int = 300             # min (4–6 h)
    horizon_review: int = 300
    horizon_alarm: int = 180
    horizon_after_exercise: int = 240   # pre-ejercicio: hasta el fin de la sesión + 4 h
    horizon_max: int = 660
    wake_tod: float = 420.0             # 7:00: fin del horizonte de la hora de dormir
    bedtime_tod: float = 1350.0         # 22:30: hora de dormir
    review_every: int = 30              # min de reloj entre revisiones
    pre_exercise_lead: int = 45         # min antes de una sesión
    chunk: int = 15                     # min entre revisiones de la política base
    base_corrections: bool = False      # ¿la política base corrige en las revisiones? (decisión M15: no;
                                        # el MPC vuelve a decidir cada 30 min)
    alarm_lookahead: int = 30           # alarma si el pronóstico baja de 70 en estos minutos
    tau_d: float = 60.0                 # min: decaimiento de la perturbación estimada al predecir
    extra_carbs_tau: float = 30.0       # min: absorción de los carbohidratos extra (no rescate)
    # --- variantes (decisión M29; por defecto, el MPC anterior)
    horizon_night: int | None = None    # min: horizonte de noche (revisiones entre la hora de dormir y
                                        # la de despertar, y la decisión de la hora de dormir); None = como antes
    objective: str = "time"             # "time": minutos sobre 180; "excess": ∫ max(0, G − 180) dt / 50
                                        # (mg/dL·min en «minutos a 230»: misma escala que "time" con G ≈ 230)
    terminal_minutes: int = 0           # cola proyectada: se agregan estos minutos con la glucosa proyectada
                                        # G(H) + CF·(COB/ICR − IOB) a la trayectoria (ve la insulina que queda)
    objective_minutes: int | None = None        # J solo en los primeros minutos del horizonte (de día); la
    objective_minutes_night: int | None = None  # restricción de hipoglicemia sigue en todo el horizonte
    tbr_daily_budget: bool = False      # modo "tbr": el límite por horizonte sale del presupuesto diario restante
    tbr_daily_target: float = 0.03      # presupuesto diario: fracción del día bajo 70 que se acepta
    tbr_budget_gain: float = 3.0        # tope del horizonte = ganancia × presupuesto restante / minutos restantes
    tbr_budget_bounds: tuple = (0.01, 0.15)  # límites del tope por horizonte con presupuesto diario
    injection_price: float = 0.0        # min de J por inyección de corrección cuando sobra stock (precio sombra)
    snack_price: float = 0.0            # min de J por ingesta extra (también en la alarma) cuando sobra stock
    # --- rescates (decisión M30; por defecto, como antes)
    rescue_budget: float | None = None  # rescates al día: los esperados en el horizonte se restringen con lo que queda
    rescue_budget_gain: float = 2.0     # tope del horizonte = ganancia × rescates restantes × H / minutos restantes
    rescue_budget_bounds: tuple = (0.2, 2.0)  # límites del tope de rescates esperados por horizonte
    rescue_limit: float | None = None   # tope de rescates esperados en el horizonte (lo fija la estrategia)
    # --- noche (fase 3: la persona duerme y nadie revisa entre la hora de dormir y la de despertar)
    rescue_limit_night: float | None = None  # tope de rescates esperados en la decisión de la hora de dormir
                                        # (despertar a la persona cuesta más que un rescate de día); None = el de día
    bedtime_safety: tuple = ()          # cambios al escudo solo en la decisión de la hora de dormir, la última
                                        # oportunidad de corregir: ((campo, valor), ...), p. ej. corregir desde 130
    alarm_cgm_max: float | None = None  # alarma predictiva solo si el CGM está bajo esto y bajando (None = siempre)
    alarm_cgm_max_night: float | None = None  # el mismo umbral, pero después de la hora de dormir (None = el de día)
    # Tope de dosis relativo a la política base (pruebas finales, B1): el bolo de una comida no pasa de este factor
    # × la dosis de la calculadora, y una corrección no pasa de este factor × la corrección de la calculadora
    # ((G − meta)/CF − insulina activa). None = como antes (tope fijo de max_dose y el margen de las comidas).
    dose_cap_factor: float | None = None
    alarm_confirm: int = 1              # lecturas seguidas con pronóstico bajo 70 para disparar la alarma predictiva
    alarm_fixed_rescue: bool = False    # en la alarma, el MPC solo elige entre esperar y el rescate de la regla
                                        # (``CalculatorSettings.rescue_grams``), no la cantidad
    # --- alarma de registro faltante (fase 4; por defecto, apagada)
    missing_d_min: float | None = None  # mg/kg/min: avisar si la perturbación d del filtro se mantiene sobre esto…
    missing_confirm: int = 3            # …durante estas lecturas seguidas (cada 5 min)…
    missing_after_meal: int = 90        # …sin una comida registrada a menos de estos minutos…
    missing_cgm_min: float = 140.0      # …y con el CGM sobre este valor
    missing_refractory: int = 120       # min entre dos avisos
    # --- comidas anticipadas (fase 3 del plan final; por defecto, apagado)
    anticipate_meals: bool = False      # contar con las comidas habituales de la persona que aún no se anuncian
                                        # (horas, gramos y probabilidad aprendidos de su historial: mpc/meal_pattern.py)
    seed: int = 0
    scenarios: ScenarioSettings = field(default_factory=ScenarioSettings)


# Ajuste R1 del MPC (decisiones M29–M30; archivo/documentos_previos/informe_experimentos_mpc.pdf): el que se usó hasta la Fase 5.
# Restricción en el tiempo bajo 70 con presupuesto diario, alarma predictiva menos sensible, presupuesto de
# ≈ 3 rescates al día y stock (≤ 8 bolos contando comidas; ≤ 4 ingestas extra). En 300 días del mundo de prueba:
# TIR 73,7 % contra 71,2 % de la calculadora, 2,7 % bajo 70 contra 4,6 %, 3,6 rescates al día contra 5,0.
# Los valores por defecto de MPCConfig, SafetyConfig y CalculatorSettings no cambian (el MPC de la Propuesta).
R1_MPC = MPCConfig(constraint="tbr", tbr_daily_budget=True, alarm_cgm_max=80.0, alarm_confirm=2,
                        rescue_budget=3.0)
R1_SAFETY = SafetyConfig(stock=True, max_injections_stock=8, max_snacks_per_day=4)
R1_CALC = {"rescue_smart": True}   # cambios a la calculadora del paciente: regla de los 15 inteligente

# Ajuste actual del MPC: la versión final («MPC final» en mpc/presets.py), elegida en las Fases 3 y 5
# (archivo/experimentos_intermedios/resultados_fase3.md, archivo/experimentos_intermedios/resultados_fase3_evaluacion.md, archivo/experimentos_intermedios/resultados_fase5.md). TBR ≤ 4 % en cada
# decisión, alarma con 3 lecturas, ≤ 1,5 rescates esperados, rescate fijo de la regla en la alarma, ≤ 6 bolos y
# ≤ 2 colaciones. Resultados simulados.
CURRENT_MPC = MPCConfig(constraint="tbr", tbr70_max=0.04, tbr54_max=0.01, alarm_cgm_max=75.0, alarm_confirm=3,
                        rescue_budget=1.5, alarm_fixed_rescue=True)
CURRENT_SAFETY = SafetyConfig(stock=True, max_injections_stock=6, max_snacks_per_day=2, snacks_exclude_rescues=True)
CURRENT_CALC = {"rescue_smart": True, "rescue_confirm": 3, "rescue_skip_rising": True}
