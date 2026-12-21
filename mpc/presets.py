"""Estrategias con nombre (decisión M33): un solo lugar con la configuración de cada MPC y calculadora que se compara.

Los criterios con que se reportan son los mismos en los dos mundos (Deichmann y UVA/Padova):

* **Metas clínicas** (consenso CGM): tiempo bajo 70 ≤ 4 % (también en el peor paciente) y bajo 54 ≤ 1 %.
* **Carga realista** (literatura + 1; ver ``archivo/planes_y_bitacoras/estado_trabajo_mpc.md``): ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día,
  en promedio. Bolos ≈ 5/día (Hellman et al. 2024; Adolfsson et al. 2022); colaciones 1–2/día (Øverby et al. 2008;
  Li et al. 2018); hipoglicemias ≈ 1/día con CGM en niños (Hill et al. 2023).
* **Frente a las calculadoras**: diferencia pareada de TIR contra las reglas 500/1800 y contra la calculadora inteligente.

Cada estrategia del MPC usa la calculadora calibrada en el gemelo como política base, con los cambios de
``calc_over``. Las calculadoras dicen de dónde salen su ICR y su CF (``calc_source``).
"""

from dataclasses import dataclass, field, replace

from .config import MPCConfig, SafetyConfig

STOCK = SafetyConfig(stock=True, max_injections_stock=8, max_snacks_per_day=4)          # M29
REAL_STOCK = SafetyConfig(stock=True, max_injections_stock=6, max_snacks_per_day=3,      # M32
                          snacks_exclude_rescues=True)
SMART = {"rescue_smart": True}                                                            # M30
SMART3 = {"rescue_smart": True, "rescue_confirm": 3, "rescue_skip_rising": True}          # M32: 3 lecturas
ALARM = {"alarm_cgm_max": 80.0, "alarm_confirm": 2}                                       # M30
ALARM3 = {"alarm_cgm_max": 75.0, "alarm_confirm": 3}                                      # M32: 3 lecturas
TBR_BUDGET = {"tbr_daily_budget": True}                                                   # M29 (3 %, ganancia 3)
TBR_BUDGET_2 = {"tbr_daily_budget": True, "tbr_daily_target": 0.02, "tbr_budget_gain": 2.0}
BASE = {"constraint": "tbr", "tbr70_max": 0.04, "tbr54_max": 0.01}                        # M26
NIGHT = {"rescue_limit_night": 0.1, "alarm_cgm_max_night": 70.0}                          # S0: «MPC noche»


@dataclass(frozen=True)
class Preset:
    name: str
    kind: str                         # "mpc" o "calc"
    description: str
    cfg: dict = field(default_factory=dict)          # cambios a MPCConfig (solo MPC)
    safety: SafetyConfig = SafetyConfig()
    calc_over: dict = field(default_factory=dict)    # cambios a la calculadora (política base o la calculadora misma)
    calc_source: str = "calibrada"    # calculadoras: "calibrada", "calibrada_stock", "inteligente" (≤ 2 rescates),
                                      # "reglas_1800", "reglas_1500"

    def mpc_config(self):
        return replace(MPCConfig(), **self.cfg)


def _mpc(name, description, cfg, safety=REAL_STOCK, calc_over=SMART3):
    return Preset(name, "mpc", description, cfg={**BASE, **cfg}, safety=safety, calc_over=dict(calc_over))


PRESETS = {p.name: p for p in [
    Preset("Reglas 500/1800", "calc", "ICR = 500/TDD, CF = 1800/TDD, sin titular ni reglas de ejercicio",
           calc_source="reglas_1800"),
    Preset("Reglas 500/1500", "calc", "ICR = 500/TDD, CF = 1500/TDD", calc_source="reglas_1500"),
    Preset("Calculadora calibrada + stock", "calc", "ICR y CF calibrados en el gemelo (TBR ≤ 4 %), stock M29 y regla "
           "de los 15 que no repite si sube", safety=STOCK, calc_over=SMART, calc_source="calibrada_stock"),
    Preset("Calculadora inteligente", "calc", "Rescate con 3 lecturas bajo 70 (o una bajo 55) y sin tendencia de "
           "subida; calibrada con ≤ 2 rescates al día; topes realistas", safety=REAL_STOCK, calc_over=SMART3,
           calc_source="inteligente"),
    _mpc("MPC R1 (M30)", "Presupuesto diario de TBR (3 %), alarma menos sensible, ≤ 3 rescates, stock M29",
         {**TBR_BUDGET, **ALARM, "rescue_budget": 3.0}, safety=STOCK, calc_over=SMART),
    _mpc("MPC R1 realista", "R1 con 3 lecturas, ≤ 2 rescates y topes realistas", {**TBR_BUDGET, **ALARM3,
                                                                                    "rescue_budget": 2.0}),
    _mpc("MPC conservadora realista", "TBR ≤ 4 % en cada decisión (sin presupuesto diario), 3 lecturas, ≤ 2 rescates y "
         "topes realistas", {**ALARM3, "rescue_budget": 2.0}),
    # La elegida en la grilla M33 («MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2»), con nombre corto
    _mpc("MPC mejor", "TBR ≤ 4 % en cada decisión (sin presupuesto diario), 3 lecturas, ≤ 1,5 rescates, ≤ 6 bolos y "
         "≤ 2 colaciones", {**ALARM3, "rescue_budget": 1.5}, safety=replace(REAL_STOCK, max_snacks_per_day=2)),
    # La versión final (Fases 3 y 5): MPC mejor que, en la alarma, solo elige entre esperar y el rescate de la regla
    _mpc("MPC final", "TBR ≤ 4 % en cada decisión, 3 lecturas, ≤ 1,5 rescates, rescate fijo de 15 g en la alarma, "
         "≤ 6 bolos y ≤ 2 colaciones", {**ALARM3, "rescue_budget": 1.5, "alarm_fixed_rescue": True},
         safety=replace(REAL_STOCK, max_snacks_per_day=2)),
    # Pruebas finales (S0): MPC final que planifica la noche: tope de rescates esperados al dormir, alarma nocturna más
    # baja y una colación reservada para la hora de dormir que no gasta el tope de colaciones. Los valores son los por
    # defecto (0,1 rescates, alarma 70); T11 prueba 4 candidatos y la fase 1 elige (pruebas_finales/METAS.md).
    _mpc("MPC noche", "MPC final con tope de rescates esperados al dormir, alarma nocturna más baja y colación "
         "reservada para dormir", {**ALARM3, "rescue_budget": 1.5, "alarm_fixed_rescue": True, **NIGHT},
         safety=replace(REAL_STOCK, max_snacks_per_day=2, bedtime_snack_reserved=True)),
    # La política base del MPC final usada sola, como calculadora (METAS.md, E3: ¿cuánto agrega el MPC sobre ella?)
    Preset("Política base del MPC", "calc", "La calculadora que usa el MPC final para planificar (calibrada en el gemelo, "
           "regla de rescate con 3 lecturas, ≤ 6 bolos y ≤ 2 colaciones), sin el MPC",
           safety=replace(REAL_STOCK, max_snacks_per_day=2), calc_over=SMART3, calc_source="calibrada"),
    Preset("Habitual (titulada)", "calc", "Reglas 500/1800 ajustadas cada semana por el equipo clínico (en UVA/Padova, "
           "mGIPsim y la cohorte amplia, donde hay titulación)", calc_source="habitual"),
]}
CALCULATORS = tuple(p.name for p in PRESETS.values() if p.kind == "calc")


def get_preset(name):
    """Una estrategia con nombre: las de ``PRESETS`` o las de la grilla M33."""
    if name in PRESETS:
        return PRESETS[name]
    for g in grid_presets():
        if g.name == name:
            return g
    raise KeyError(f"estrategia desconocida: {name!r}")


def grid_presets():
    """Grilla del MPC realista (M33): presupuesto diario de TBR × presupuesto de rescates × tope de colaciones."""
    out = []
    for tbr_name, tbr in (("sin presupuesto TBR", {}), ("TBR diario 2 %", TBR_BUDGET_2), ("TBR diario 3 %", TBR_BUDGET)):
        for rescues in (1.5, 2.0):
            for snacks in (2, 3):
                name = f"MPC realista · {tbr_name} · rescates ≤ {rescues:g} · colaciones ≤ {snacks}".replace("1.5", "1,5")
                out.append(_mpc(name, "grilla M33", {**tbr, **ALARM3, "rescue_budget": rescues},
                                safety=replace(REAL_STOCK, max_snacks_per_day=snacks)))
    return out
