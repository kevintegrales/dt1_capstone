"""Experimentos del MPC (decisión M29): gemelo oráculo, stock de inyecciones e ingestas, y búsqueda de variantes.

Tres etapas, todas en el mundo de prueba de ``scripts/control_mpc/mpc_evaluation.py`` (mismos pacientes y días):

1. **Oráculo** (semillas de evaluación): ¿el MPC pierde contra la calculadora por el modelo o por
   el controlador? Niveles O0 (MPC actual), O1 (el gemelo es el paciente real: sus parámetros y
   los módulos del mundo de prueba), O2 (O1 + comidas y ejercicio reales) y O3 (O2 + escenarios
   sin dispersión); y la calculadora calibrada en el gemelo (calc-O0), en el paciente real
   (calc-O1) y en el paciente real con los gramos reales (calc-O2).
2. **Búsqueda** (semillas de ajuste, nunca usadas para evaluar): variantes del MPC de a una y luego
   combinaciones de las que mejoran, todas con el stock del día (≤ 8 bolos contando los de comida;
   ≤ 4 ingestas extra, una guardada para un rescate: ≤ 7 ingestas con las 3 comidas).
3. **Confirmación** (semillas de evaluación): las mejores variantes contra la calculadora, con y sin stock.

Cada simulación se guarda en ``resultados/diseno_mpc/runs.csv``: si se vuelve a correr, solo se
simula lo que falta (así se puede alargar con ``--dias`` o ``--minutos`` en otra sesión).

Uso:  python scripts/control_mpc/mpc_experiments.py [--minutos 55] [--dias-oraculo 1] [--dias-busqueda 1] [--dias 2] [--procesos N]
Escribe resultados/diseno_mpc/resultados_experimentos_mpc.md.
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")  # un proceso por día simulado; numba en un hilo

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import multiprocessing  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))
sys.path.insert(0, str(ROOT))

from mpc.calibration import CALIBRATION_SESSIONS, calibrate_calculator  # noqa: E402
from mpc.practice import rules_calculator  # noqa: E402
from mpc.closed_loop import SESSION_LABELS, SESSION_TYPES, make_day_plan, run_day  # noqa: E402
from mpc.config import CalculatorSettings, EstimatorSettings, MPCConfig, SafetyConfig, ScenarioSettings  # noqa: E402
from mpc.strategies import CalculatorStrategy, MPCStrategy  # noqa: E402
from mpc.virtual_patients import cohort, real_patient  # noqa: E402
from t1dsim.anaerobic import AnaerobicFit, AnaerobicLibrary  # noqa: E402
from t1dsim.config import ModelConfig  # noqa: E402
from t1dsim.test_world import TEST_SENSOR  # noqa: E402

OUT = ROOT / "resultados" / "diseno_mpc"
RUNS = OUT / "runs.csv"
CALIB = OUT / "calibracion.json"
DOC = ROOT / "resultados" / "diseno_mpc" / "resultados_experimentos_mpc.md"

TUNE_BASE = 300_000      # semillas de ajuste (búsqueda)
EVAL_BASE = 500_000      # semillas de evaluación (las de scripts/control_mpc/mpc_evaluation.py)
TEST_SENSOR_SD = 18.0    # mg/dL: ruido del sensor del mundo de prueba (σ ≈ 18; t1dsim/test_world.py)

# El stock del día (decisión M29): ≤ 8 bolos contando los de comida; ≤ 4 ingestas extra (una guardada
# para un rescate), es decir, ≤ 7 ingestas con las 3 comidas. Los rescates nunca se bloquean.
STOCK = {"stock": True, "max_injections_stock": 8, "max_snacks_per_day": 4}
REF = {"constraint": "tbr"}  # la mejor versión del MPC antes de este trabajo (M26)

FIELDS = ["etapa", "variante", "paciente", "k", "sesion", "dia", "seed", "tir", "tbr70", "tbr54", "tar180", "tar250",
          "cv", "insulina", "carbs", "inyecciones", "ingestas", "rescates", "inyecciones_max_dia", "decisiones", "certificadas",
          "seg_mediana", "seg_max"]


# ---------------------------------------------------------------------------- variantes
def spec(name, kind="mpc", cfg=None, safety=None, scen_scale=1.0, oracle=0, model=None, calc="nominal", calc_over=None):
    """Una estrategia a simular. ``oracle``: nivel 0–3 (solo MPC); ``calc``: qué calculadora usa
    («nominal» = calibrada en el gemelo; «oracle_day» = calibrada en el paciente real de ese mismo día,
    la que usan la calculadora oráculo y el MPC oráculo); ``model``: módulos del gemelo."""
    return {"name": name, "kind": kind, "cfg": dict(cfg or {}), "safety": dict(safety or {}),
            "scen_scale": scen_scale, "oracle": oracle, "model": model, "calc": calc, "calc_over": dict(calc_over or {})}


def oracle_specs():
    return [
        spec("calc-O0", "calc"),
        spec("calc-O1", "calc", calc="oracle_day"),
        spec("calc-O2", "calc", calc="oracle_day", oracle=2),
        spec("MPC-O0", cfg=REF),
        spec("MPC-O1", cfg=REF, oracle=1, calc="oracle_day"),
        spec("MPC-O2", cfg=REF, oracle=2, calc="oracle_day"),
        spec("MPC-O3", cfg=REF, oracle=3, calc="oracle_day"),
    ]


# Variantes de a una (cada una con su grupo: en las combinaciones entra a lo más una por grupo).
SINGLES = [
    # (nombre, grupo, cfg, safety, escala de escenarios, módulos del gemelo)
    # Horizonte corto tal cual (objetivo y restricción en 1 h de día; 3 o 5 h de noche):
    ("horizonte 60/180", "horizonte", {"horizon_meal": 60, "horizon_review": 60, "horizon_night": 180}, {}, 1.0, None),
    ("horizonte 60/300", "horizonte", {"horizon_meal": 60, "horizon_review": 60, "horizon_night": 300}, {}, 1.0, None),
    # Objetivo en la ventana corta, pero la hipoglicemia se sigue revisando en 5 h (y toda la noche):
    ("objetivo a 60/180 min", "horizonte", {"objective_minutes": 60, "objective_minutes_night": 180}, {}, 1.0, None),
    ("objetivo a 120/300 min", "horizonte", {"objective_minutes": 120, "objective_minutes_night": 300}, {}, 1.0, None),
    ("cola proyectada 60", "cola", {"terminal_minutes": 60}, {}, 1.0, None),
    ("hipo < 65", "umbral", {"hypo": 65.0}, {}, 1.0, None),
    ("TBR ≤ 8 %", "nivel", {"tbr70_max": 0.08}, {}, 1.0, None),
    ("TBR ≤ 12 %", "nivel", {"tbr70_max": 0.12}, {}, 1.0, None),
    ("presupuesto diario", "nivel", {"tbr_daily_budget": True}, {}, 1.0, None),
    ("confianza 80 %", "confianza", {"confidence": 0.80}, {}, 1.0, None),
    ("objetivo exceso", "objetivo", {"objective": "excess"}, {}, 1.0, None),
    ("escenarios × 0,6", "escenarios", {}, {}, 0.6, None),
    ("dosis de 0,5 U", "dosis", {"dose_step": 0.5}, {}, 1.0, None),
    ("política base corrige", "base", {"base_corrections": True}, {}, 1.0, None),
    ("gemelo con glucagón", "modelo", {}, {}, 1.0, "glucagon"),
    ("precio sombra", "precio", {"injection_price": 30.0, "snack_price": 30.0}, {}, 1.0, None),
    ("precio sombra alto", "precio", {"injection_price": 60.0, "snack_price": 90.0}, {}, 1.0, None),
    ("3 h entre bolos", "gap", {}, {"min_gap_correction": 180}, 1.0, None),
]


# Combinaciones que se prueban siempre: el presupuesto diario (la mejor de la primera corrida) con el precio
# sombra, para ver si el precio baja las ingestas extra sin perder el TIR ganado.
EXTRA_COMBOS = [("presupuesto diario", "precio sombra"), ("presupuesto diario", "precio sombra alto"),
                ("presupuesto diario", "hipo < 65", "precio sombra")]


# Etapa de rescates (decisión M30): regla de los 15 inteligente, alarma predictiva menos sensible y presupuesto
# diario de rescates, sobre las mejores variantes de la búsqueda.
SMART = {"rescue_smart": True}
ALARM = {"alarm_cgm_max": 80.0, "alarm_confirm": 2}
BUDGET = {"tbr_daily_budget": True}
BEST = {**BUDGET, "hypo": 65.0, "horizon_meal": 60, "horizon_review": 60, "horizon_night": 180}


def rescue_specs():
    def mpc(name, cfg, model=None):
        return spec(name, cfg={**REF, **ALARM, **cfg}, safety=STOCK, calc_over=SMART, model=model)
    return [
        spec("calc + stock + regla", "calc", safety=STOCK, calc_over=SMART),
        mpc("R0: MPC ref", {}),
        mpc("R1: presupuesto", BUDGET),
        mpc("R2: presupuesto + hipo 65", {**BUDGET, "hypo": 65.0}),
        mpc("R3: R2 + horizonte 60/180 + glucagón", BEST, model="glucagon"),
        mpc("R0 + rescates ≤ 2", {"rescue_budget": 2.0}),
        mpc("R1 + rescates ≤ 3", {**BUDGET, "rescue_budget": 3.0}),
        mpc("R2 + rescates ≤ 3", {**BUDGET, "hypo": 65.0, "rescue_budget": 3.0}),
        mpc("R2 + rescates ≤ 2", {**BUDGET, "hypo": 65.0, "rescue_budget": 2.0}),
        mpc("R3 + rescates ≤ 3", {**BEST, "rescue_budget": 3.0}, model="glucagon"),
        mpc("R3 + rescates ≤ 2", {**BEST, "rescue_budget": 2.0}, model="glucagon"),
    ]


# Etapa «realista» (decisión M32): topes de la literatura + 1. Bolos ≈ 5/día (Hellman 2024; Adolfsson 2022) → ≤ 6;
# colaciones 1–2/día (Øverby 2008; SEARCH) → ≤ 3, sin contar rescates; hipoglicemias ≈ 1/día con CGM (Hill 2023)
# → ≤ 2 rescates. La calculadora «inteligente» confirma el rescate con 2 lecturas, no lo repite si la glucosa ya
# sube y se calibra también con un tope de 2 rescates al día (en el gemelo, con el sensor ruidoso).
REAL_STOCK = {"stock": True, "max_injections_stock": 6, "max_snacks_per_day": 3, "snacks_exclude_rescues": True}
SMART_CALC = {"rescue_smart": True, "rescue_confirm": 2}
SMART3 = {"rescue_smart": True, "rescue_confirm": 3, "rescue_skip_rising": True}
ALARM3 = {"alarm_cgm_max": 75.0, "alarm_confirm": 3}
REAL_RESCUES = 2.0


def realistic_specs():
    def mpc(name, cfg, model=None):
        return spec(name, cfg={**REF, **cfg}, safety=REAL_STOCK, calc_over=SMART_CALC, model=model)
    R1 = {**ALARM, **BUDGET}
    return [
        spec("calc + stock + regla", "calc", safety=STOCK, calc_over=SMART),
        spec("calc inteligente", "calc", safety=REAL_STOCK, calc="smart", calc_over=SMART_CALC),
        mpc("R1 realista", {**R1, "rescue_budget": REAL_RESCUES}),
        mpc("R1 realista, rescates ≤ 1,5", {**R1, "rescue_budget": 1.5}),
        mpc("R1 realista, TBR diario 2 %", {**R1, "rescue_budget": REAL_RESCUES, "tbr_daily_target": 0.02}),
        mpc("R1 realista sin alarma menos sensible", {**BUDGET, "rescue_budget": REAL_RESCUES}),
        mpc("conservadora realista", {"rescue_budget": REAL_RESCUES}),
        # 3 lecturas (sugerencia del equipo): rescate con 3 lecturas bajo 70 y sin tendencia de subida; la alarma
        # predictiva exige 3 pronósticos seguidos bajo 70 con CGM < 75 y bajando
        spec("calc inteligente, 3 lecturas", "calc", safety=REAL_STOCK, calc="smart3", calc_over=SMART3),
        spec("R1 realista, 3 lecturas", cfg={**REF, **BUDGET, **ALARM3, "rescue_budget": REAL_RESCUES},
             safety=REAL_STOCK, calc_over=SMART3),
        spec("R1 realista sin alarma menos sensible, 3 lecturas", cfg={**REF, **BUDGET, "rescue_budget": REAL_RESCUES},
             safety=REAL_STOCK, calc_over=SMART3),
        spec("conservadora realista, 3 lecturas", cfg={**REF, **ALARM3, "rescue_budget": REAL_RESCUES},
             safety=REAL_STOCK, calc_over=SMART3),
    ]


def realistic_ok(st):
    """Metas de hipoglicemia y topes realistas en promedio (≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día)."""
    return st["hypo_ok"] and st["resc"] <= REAL_RESCUES and st["iny"] <= 6 and st["ing"] - st["resc"] <= 3


def realistic_confirm_specs(R, top):
    calc = R.select("realista", "calc inteligente")
    ranked_ = []
    for sp in realistic_specs():
        if sp["kind"] != "mpc":
            continue
        st = summarize(R.select("realista", sp["name"]), calc)
        if st:
            ranked_.append((not realistic_ok(st), -st.get("d_tir", -np.inf), sp["name"], sp))
    ranked_.sort(key=lambda x: x[:3])
    calcs = [sp for sp in realistic_specs() if sp["kind"] == "calc"]
    return calcs + [r[3] for r in ranked_[:top]]


# Grilla M33 (mpc/presets.py): presupuesto diario de TBR × rescates × colaciones, todas con 3 lecturas y topes realistas.
def preset_spec(p):
    from dataclasses import asdict
    if p.kind == "calc":
        source = {"inteligente": "smart3", "calibrada_stock": "nominal", "reglas_1800": "rules_1800",
                  "reglas_1500": "rules_1500"}.get(p.calc_source, "nominal")
        return spec(p.name, "calc", safety=asdict(p.safety), calc=source, calc_over=p.calc_over)
    return spec(p.name, cfg=p.cfg, safety=asdict(p.safety), calc_over=p.calc_over)


def grid_specs():
    from mpc.presets import PRESETS, grid_presets
    return [preset_spec(PRESETS["Calculadora inteligente"])] + [preset_spec(p) for p in grid_presets()]


def grid_ok(sp, st):
    caps = sp["safety"]
    return (st["hypo_ok"] and st["resc"] <= REAL_RESCUES and st["iny"] <= caps.get("max_injections_stock", 6)
            and st["ing"] - st["resc"] <= caps.get("max_snacks_per_day", 3))


def grid_confirm_specs(R, top):
    ranked_ = []
    for sp in grid_specs()[1:]:
        st = summarize(R.select("grilla", sp["name"]), None)
        if st:
            ranked_.append((not grid_ok(sp, st), -st["tir"], sp["name"], sp))
    ranked_.sort(key=lambda x: x[:3])
    return grid_specs()[:1] + [r[3] for r in ranked_[:top]]


def rescue_ranked(R):
    """Variantes de la etapa de rescates: primero las que cumplen hipoglicemia y ≤ 4 rescates al día en promedio
    (y en al menos 3 de cada 4 días); luego por ΔTIR pareado contra la calculadora con stock y la regla inteligente."""
    calc = R.select("rescates", "calc + stock + regla")
    out = []
    for sp in rescue_specs()[1:]:
        st = summarize(R.select("rescates", sp["name"]), calc)
        if st:
            ok = st["hypo_ok"] and st["resc"] <= 4.0 and st["dias_resc_4"] <= 25.0
            out.append((sp, st, ok))
    out.sort(key=lambda x: (not x[2], -x[1].get("d_tir", -np.inf)))
    return out


# Calculadoras que usa la gente hoy: reglas clínicas con la dosis diaria típica (TDD = 2 × basal), sin reglas de
# ejercicio ni stock (como en la validación «como en la práctica», mpc/practice.py).
RULE_SPECS = [spec("reglas 500/1800", "calc", calc="rules_1800"), spec("reglas 500/1500", "calc", calc="rules_1500")]


def rescue_confirm_specs(R, top):
    specs = rescue_specs()
    return [specs[0], spec("calc + stock", "calc", safety=STOCK), specs[1]] + RULE_SPECS + [
        sp for sp, _, _ in rescue_ranked(R) if sp["name"] != specs[1]["name"]][:top]


def single_specs():
    out = [spec("calc", "calc"), spec("calc + stock", "calc", safety=STOCK), spec("MPC ref + stock", cfg=REF, safety=STOCK)]
    for name, _, cfg, safety, scale, model in SINGLES:
        out.append(spec(name, cfg={**REF, **cfg}, safety={**STOCK, **safety}, scen_scale=scale, model=model))
    return out


def combo_specs(screen, max_combos=4):
    """Combinaciones de las variantes que mejoran a «MPC ref + stock» en la búsqueda, sin repetir grupo, y las
    de ``EXTRA_COMBOS``. Basta con cumplir las metas de hipoglicemia: en la primera corrida ninguna variante,
    ni la calculadora, cumplió el stock de ingestas (los rescates se repiten cada 15 min bajo 70)."""
    ref = screen.get("MPC ref + stock")
    if ref is None:
        return []
    good = []
    for name, group, cfg, safety, scale, model in SINGLES:
        s = screen.get(name)
        if s and s["hypo_ok"] and s.get("d_tir", -np.inf) > ref.get("d_tir", np.inf):  # ΔTIR pareado vs calc + stock
            good.append((s["d_tir"] - ref["d_tir"], name, group, cfg, safety, scale, model))
    good.sort(reverse=True)
    picked, groups = [], set()
    for item in good:
        if item[2] not in groups:
            picked.append(item)
            groups.add(item[2])
    combos = []
    for n in range(2, len(picked) + 1):  # las n mejores juntas
        combos.append(picked[:n])
    for i in range(min(3, len(picked))):  # y pares entre las 3 mejores
        for j in range(i + 1, min(3, len(picked))):
            if [picked[i], picked[j]] not in combos:
                combos.append([picked[i], picked[j]])
    by_name = {it[0]: it for it in SINGLES}
    extra = [[(0.0, *by_name[n]) for n in names] for names in EXTRA_COMBOS]
    combos = combos[:max_combos] + [c for c in extra if [it[1] for it in c] not in [[x[1] for x in cc] for cc in combos]]
    out = []
    for items in combos:
        cfg, safety, scale, model = dict(REF), dict(STOCK), 1.0, None
        for _, _, _, c, s, sc, m in items:
            cfg.update(c)
            safety.update(s)
            scale = min(scale, sc)
            model = model or m
        out.append(spec(" + ".join(it[1] for it in items), cfg=cfg, safety=safety, scen_scale=scale, model=model))
    return out


# ---------------------------------------------------------------------------- simulación
def scaled_scenarios(k):
    s = ScenarioSettings()
    if k == 1.0:
        return s
    return replace(s, carb_log_sd=s.carb_log_sd * k, meal_f_log_sd=s.meal_f_log_sd * k,
                   meal_tau_log_sd=s.meal_tau_log_sd * k, exercise_intensity_log_sd=s.exercise_intensity_log_sd * k,
                   exercise_duration_log_sd=s.exercise_duration_log_sd * k,
                   param_log_sd=tuple((n, sd * k) for n, sd in s.param_log_sd), Gb_sd=s.Gb_sd * k)


NO_SPREAD = replace(ScenarioSettings(), carb_log_sd=0.0, meal_f_log_sd=0.0, meal_tau_log_sd=0.0,
                    exercise_intensity_log_sd=0.0, exercise_duration_log_sd=0.0,
                    param_log_sd=(("p1", 0.0), ("p3", 0.0)), Gb_sd=0.0, sample_state=False)


def anaerobic_library(seed):
    """Biblioteca (A, T) «ajustada» a sesiones previas (como en scripts/control_mpc/mpc_evaluation.py)."""
    rng = np.random.default_rng(seed)
    lib = AnaerobicLibrary()
    for _ in range(10):
        lib.add("intervals", AnaerobicFit(float(rng.uniform(20, 60)), float(rng.uniform(30, 120)), 0, 0, 0))
        lib.add("strength", AnaerobicFit(float(rng.uniform(10, 40)), float(rng.uniform(30, 120)), 0, 0, 0))
    return lib


def true_library(plan):
    """Oráculo: solo el (A, T) real de la sesión del día."""
    lib = AnaerobicLibrary()
    for s, (A, T) in zip(plan.actual, plan.anaerobic):
        if A:
            lib.add(s.kind, AnaerobicFit(A, T, 0, 0, 0))
    return lib


def day_seed(base, k, j, day):
    return base + 10_000 * (k + 1) + 100 * j + day


def build(sp, p, real, plan, k):
    """La estrategia de ``sp`` para el paciente ``p`` (ya con su calculadora) en este día."""
    safety = replace(SafetyConfig(), **sp["safety"])
    if sp["kind"] == "calc":
        return CalculatorStrategy(p, safety=safety)
    oracle = sp["oracle"]
    scen = NO_SPREAD if oracle >= 3 else scaled_scenarios(sp["scen_scale"])
    cfg = replace(MPCConfig(), **sp["cfg"], scenarios=scen)
    if oracle >= 3:  # escenarios idénticos: bastan unos pocos (la cota t queda en la media)
        cfg = replace(cfg, n_scenarios=4, n_certify=4)
    model = ModelConfig(glucagon=True) if sp["model"] == "glucagon" else None
    est = None
    if oracle >= 1:
        p = replace(p, params=real)
        model = ModelConfig.test_world()
        est = replace(EstimatorSettings(), R=TEST_SENSOR_SD ** 2)
    lib = true_library(plan) if oracle >= 2 else anaerobic_library(1000 + k)
    return MPCStrategy(p, cfg=cfg, safety=safety, estimator=est, anaerobic=lib, model_config=model)


def one_task(task):
    """Un día de un paciente con una estrategia (se ejecuta en un proceso aparte)."""
    etapa, sp, k, j, day, base, calc = task
    p = cohort()[k].with_calc(CalculatorSettings(**calc, **sp.get("calc_over", {})))
    seed = day_seed(base, k, j, day)
    real = real_patient(p, np.random.default_rng([seed, 1]))
    stype = SESSION_TYPES[j]
    plan = make_day_plan(np.random.default_rng([seed, 2]), p, stype, seed=seed)
    strat = build(sp, p, real, plan, k)
    t0 = time.time()
    out = run_day(p, real, strat, plan, oracle_info=sp["oracle"] >= 2)
    m = out.metrics
    secs = [d["segundos"] for d in out.decisions] or [0.0]
    cert = [d["certificada"] for d in out.decisions if sp["kind"] == "mpc"]
    by_day = {}
    for d in out.decisions:
        if d["dosis"] > 0:
            cal = int((plan.tod0 + d["t"] + d["instante"] - 360) // 1440)   # día del stock: desde las 6:00
            by_day[cal] = by_day.get(cal, 0) + 1
    return {"etapa": etapa, "variante": sp["name"], "paciente": p.name, "k": k, "sesion": stype, "dia": day,
            "seed": seed, "tir": m["tir_pct"], "tbr70": m["tbr70_pct"], "tbr54": m["tbr54_pct"],
            "tar180": m["tar180_pct"], "tar250": m["tar250_pct"], "cv": m["cv_pct"], "insulina": out.insulin_bolus,
            "carbs": out.carbs_extra, "inyecciones": out.injections, "ingestas": out.intakes,
            "rescates": sum(1 for d in out.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0),
            "inyecciones_max_dia": max(by_day.values(), default=0), "decisiones": len(out.decisions),
            "certificadas": float(np.mean(cert)) if cert else float("nan"), "seg_mediana": float(np.median(secs)),
            "seg_max": float(np.max(secs)), "_wall": time.time() - t0}


def calibrate_task(task):
    """Calibra la calculadora de un paciente: en el gemelo («nominal») o en el paciente real del día con
    semilla ``seed`` («oracle_day»: los mismos parámetros y módulos que ve el MPC oráculo ese día, en los
    días de calibración de siempre)."""
    which, k, safety, seed = task
    p = cohort()[k]
    sp = replace(SafetyConfig(), **safety)
    if which == "nominal":
        calc, _ = calibrate_calculator(p, safety=sp)
    elif which in ("smart", "smart3"):   # M32: con la regla inteligente, el stock realista y ≤ 2 rescates al día
        p = p.with_calc(replace(p.calc, **(SMART_CALC if which == "smart" else SMART3)))
        calc, _ = calibrate_calculator(p, safety=sp, sensor=TEST_SENSOR, rescue_max=REAL_RESCUES)
    else:
        real = real_patient(p, np.random.default_rng([seed, 1]))
        calc, _ = calibrate_calculator(p, worlds=[real] * len(CALIBRATION_SESSIONS), config=ModelConfig.test_world(),
                                       sensor=TEST_SENSOR, safety=sp)
    return which, k, {"icr": calc.icr, "cf": calc.cf}


# ---------------------------------------------------------------------------- guardar y leer
def load_runs():
    if not RUNS.exists():
        return []
    with open(RUNS, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for key in FIELDS:
            if key not in ("etapa", "variante", "paciente", "sesion"):
                r[key] = float(r[key])
    return rows


def append_run(row):
    new = not RUNS.exists()
    with open(RUNS, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)


def key_of(etapa, name, seed):
    return (etapa, name, int(seed))


# ---------------------------------------------------------------------------- resúmenes
def summarize(rows, ref_rows=None):
    """Promedios por día (cada día pesa igual), máximos por paciente y diferencia pareada con ``ref_rows``.

    Con ``ref_rows`` todo se calcula solo en los días que tienen las dos estrategias (si una corrida se
    cortó, no se comparan días distintos), y el IC de la diferencia es un bootstrap por paciente
    (se remuestrean pacientes con todos sus días: los días de un paciente no son independientes).
    """
    if ref_rows:
        shared = {r["seed"] for r in ref_rows}
        rows = [r for r in rows if r["seed"] in shared]
    if not rows:
        return None
    a = {k: np.array([r[k] for r in rows]) for k in ("tir", "tbr70", "tbr54", "tar180", "tar250", "insulina", "carbs",
                                                     "inyecciones", "ingestas", "rescates", "inyecciones_max_dia", "seg_mediana",
                                                     "seg_max", "certificadas")}
    patients = sorted({r["paciente"] for r in rows})
    per = {pn: [r for r in rows if r["paciente"] == pn] for pn in patients}
    tbr_pat = {pn: float(np.mean([r["tbr70"] for r in rs])) for pn, rs in per.items()}
    tar_pat = {pn: float(np.mean([r["tar180"] for r in rs])) for pn, rs in per.items()}
    s = {"n": len(rows), "tir": a["tir"].mean(), "tbr70": a["tbr70"].mean(), "tbr54": a["tbr54"].mean(),
         "tar180": a["tar180"].mean(), "tar250": a["tar250"].mean(), "insulina": a["insulina"].mean(),
         "carbs": a["carbs"].mean(), "iny": a["inyecciones"].mean(), "ing": a["ingestas"].mean(), "resc": a["rescates"].mean(),
         "iny_max": a["inyecciones_max_dia"].max(), "dias_iny_8": float(np.mean(a["inyecciones_max_dia"] > 8)) * 100,
         "dias_ing_4": float(np.mean(a["ingestas"] > 4)) * 100, "dias_resc_4": float(np.mean(a["rescates"] > 4)) * 100, "tbr70_max_pac": max(tbr_pat.values()),
         "tbr_pat": tbr_pat, "tar_pat": tar_pat, "seg_med": float(np.median(a["seg_mediana"])),
         "seg_max": float(np.max(a["seg_max"])),
         "cert": float(np.nanmean(a["certificadas"])) * 100 if np.isfinite(a["certificadas"]).any() else float("nan")}
    # Cumple: metas de hipoglicemia (en promedio y en cada paciente) y el stock de ingestas (≤ 7 al día con
    # las 3 comidas) en promedio y en al menos 3 de cada 4 días; el de inyecciones lo garantiza el escudo.
    s["hypo_ok"] = bool(s["tbr70"] <= 4.0 and s["tbr54"] <= 1.0 and s["tbr70_max_pac"] <= 4.0)
    s["feasible"] = bool(s["hypo_ok"] and s["ing"] <= 4.0 and s["dias_ing_4"] <= 25.0)
    if ref_rows:
        ref = {r["seed"]: r for r in ref_rows}
        d = np.array([r["tir"] - ref[r["seed"]]["tir"] for r in rows if r["seed"] in ref])
        dh = np.array([r["tbr70"] - ref[r["seed"]]["tbr70"] for r in rows if r["seed"] in ref])
        if len(d):
            groups = {}
            for r in rows:
                if r["seed"] in ref:
                    groups.setdefault(r["paciente"], []).append(r["tir"] - ref[r["seed"]]["tir"])
            G = [np.array(v) for v in groups.values()]
            rng = np.random.default_rng(0)
            boot = [np.concatenate([G[i] for i in rng.integers(len(G), size=len(G))]).mean() for _ in range(2000)]
            s["d_tir"], s["d_lo"], s["d_hi"] = d.mean(), *np.percentile(boot, [2.5, 97.5])
            s["d_tbr"] = dh.mean()
            s["wins"] = float(np.mean(d > 0)) * 100
    return s


def success_count(rows, calc_rows):
    """Pacientes que cumplen el criterio del Informe 5.4 frente a ``calc_rows``."""
    ok = 0
    shared = {r["seed"] for r in calc_rows}
    rows = [r for r in rows if r["seed"] in shared]
    calc_rows = [r for r in calc_rows if r["seed"] in {x["seed"] for x in rows}]
    for pn in sorted({r["paciente"] for r in rows}):
        mine = [r for r in rows if r["paciente"] == pn]
        base = [r for r in calc_rows if r["paciente"] == pn]
        if not base:
            continue
        m = {k: np.mean([r[k] for r in mine]) for k in ("tir", "tbr70", "tbr54", "tar180")}
        b = {k: np.mean([r[k] for r in base]) for k in ("tir", "tbr70")}
        clinical = m["tbr70"] <= 4 and m["tbr54"] <= 1 and m["tar180"] <= 25
        ok += bool(clinical and m["tir"] > b["tir"] and m["tbr70"] <= b["tbr70"])
    return ok


# ---------------------------------------------------------------------------- orquestación
class Runner:
    def __init__(self, args):
        self.args = args
        self.t0 = time.time()
        self.deadline = self.t0 + 60 * args.minutos
        self.rows = load_runs()
        self.done = {key_of(r["etapa"], r["variante"], r["seed"]) for r in self.rows}
        self.skipped = []
        self.pool = ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn"))
        self.calib = json.loads(CALIB.read_text(encoding="utf-8")) if CALIB.exists() else {}

    def log(self, msg):
        print(f"[{(time.time() - self.t0) / 60:5.1f} min] {msg}", flush=True)

    def calibrations(self, needs):
        """needs: [(qué, k, safety, semilla, clave)]; calcula las que faltan, en paralelo."""
        todo = [n for n in needs if n[4] not in self.calib]
        if todo:
            self.log(f"calibrando {len(todo)} calculadoras")
            futs = {self.pool.submit(calibrate_task, n[:4]): n[4] for n in todo}
            for f in as_completed(futs):
                self.calib[futs[f]] = f.result()[2]
            OUT.mkdir(parents=True, exist_ok=True)
            CALIB.write_text(json.dumps(self.calib, indent=1, ensure_ascii=False), encoding="utf-8")

    def calc_for(self, sp, k, seed):
        """Calculadora de la estrategia. El MPC usa siempre la calibrada en el gemelo sin stock (la de
        scripts/control_mpc/mpc_evaluation.py), así entre variantes solo cambia lo que se prueba; la calculadora con
        stock se calibra con su stock (es la regla que debe cumplir)."""
        if sp["calc"] == "oracle_day":
            return self.calib[f"oracle_day|{int(seed)}"]
        if sp["calc"] in ("smart", "smart3"):
            return self.calib[f"{sp['calc']}|{k}"]
        if sp["calc"].startswith("rules_"):
            c = rules_calculator(2.0 * cohort()[k].basal_u_per_day, 500.0, float(sp["calc"].split("_")[1]))
            return {f: getattr(c, f) for f in c.__dataclass_fields__}
        stock = "stock" if sp["kind"] == "calc" and sp["safety"].get("stock") else "libre"
        return self.calib[f"nominal|{stock}|{k}"]

    def run(self, etapa, specs, base, days, patients, label):
        if self.args.solo:  # solo estas variantes (p. ej. para alargar la confirmación de la mejor)
            keep = set(self.args.solo.split(";"))
            specs = [sp for sp in specs if sp["name"] in keep]
        # Por día primero y luego por estrategia: si se acaba el tiempo, todas quedan con los mismos días.
        tasks = []
        for day in range(days):
            for k in patients:
                for j in range(len(SESSION_TYPES)):
                    seed = day_seed(base, k, j, day)
                    for sp in specs:
                        if key_of(etapa, sp["name"], seed) not in self.done:
                            tasks.append((etapa, sp, k, j, day, base, self.calc_for(sp, k, seed)))
        if not tasks:
            return
        left = self.deadline - time.time()
        if left < 60:
            self.skipped.append(f"{label}: {len(tasks)} simulaciones (sin tiempo)")
            self.log(f"sin tiempo para {label}")
            return
        self.log(f"{label}: {len(tasks)} simulaciones")
        futs = [self.pool.submit(one_task, t) for t in tasks]
        n = 0
        for f in as_completed(futs):
            try:
                row = f.result()
            except Exception as exc:  # una simulación que falla no detiene el resto
                self.log(f"  error: {exc!r}")
                continue
            append_run(row)
            self.rows.append(row)
            self.done.add(key_of(row["etapa"], row["variante"], row["seed"]))
            n += 1
            if n % 50 == 0:
                self.log(f"  {n}/{len(tasks)}")
            if time.time() > self.deadline:
                pending = [x for x in futs if not x.done()]
                for x in pending:
                    x.cancel()
                self.skipped.append(f"{label}: {len(pending)} simulaciones canceladas por tiempo")
                self.log(f"tiempo agotado en {label}")
                break

    def select(self, etapa, name):
        return [r for r in self.rows if r["etapa"] == etapa and r["variante"] == name]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutos", type=float, default=55.0, help="tiempo máximo de simulación")
    ap.add_argument("--dias-busqueda", type=int, default=1, help="días por paciente y tipo de sesión en la búsqueda")
    ap.add_argument("--dias", type=int, default=2, help="días por paciente y tipo de sesión en la confirmación")
    ap.add_argument("--dias-oraculo", type=int, default=1, help="días por paciente y tipo de sesión en el oráculo")
    ap.add_argument("--pacientes", type=int, default=None)
    ap.add_argument("--top", type=int, default=3, help="variantes que pasan a la confirmación")
    ap.add_argument("--top-rescates", type=int, default=3, help="variantes de rescates que pasan a la confirmación")
    ap.add_argument("--etapas", default="oraculo,busqueda,confirmacion,rescates")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--solo-reporte", action="store_true")
    ap.add_argument("--solo", default="", help="nombres de variantes separados por «;»: simular solo esas")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    R = Runner(args)
    patients = list(range(len(cohort())))[:args.pacientes]
    etapas = args.etapas.split(",")

    if not args.solo_reporte:
        needs = []
        for k in patients:
            needs += [("nominal", k, {}, 0, f"nominal|libre|{k}"), ("nominal", k, STOCK, 0, f"nominal|stock|{k}")]
            if "oraculo" in etapas:
                for j in range(len(SESSION_TYPES)):
                    for day in range(args.dias_oraculo):
                        seed = day_seed(EVAL_BASE, k, j, day)
                        needs.append(("oracle_day", k, {}, seed, f"oracle_day|{seed}"))
        if "realista" in etapas:
            needs += [(w, k, REAL_STOCK, 0, f"{w}|{k}") for k in patients for w in ("smart", "smart3")]
        R.calibrations(needs)
        if "oraculo" in etapas:
            R.run("oraculo", oracle_specs(), EVAL_BASE, args.dias_oraculo, patients, "oráculo")
        if "busqueda" in etapas:
            R.run("busqueda", single_specs(), TUNE_BASE, args.dias_busqueda, patients, "búsqueda, de a una")
            screen = screen_table(R, single_specs())
            R.run("busqueda", combo_specs(screen), TUNE_BASE, args.dias_busqueda, patients, "búsqueda, combinaciones")
        if "confirmacion" in etapas:
            R.run("confirmacion", confirm_specs(R, args.top), EVAL_BASE, args.dias, patients, "confirmación")
        if "rescates" in etapas:
            R.run("rescates", rescue_specs(), TUNE_BASE, args.dias_busqueda, patients, "rescates, búsqueda")
        if "realista" in etapas:
            R.run("realista", realistic_specs(), TUNE_BASE, args.dias_busqueda, patients, "realista, búsqueda")
        if "realista" in etapas or "realista_conf" in etapas:
            specs = realistic_confirm_specs(R, args.top_rescates)
            if args.solo:   # también variantes que no quedaron entre las primeras de la búsqueda
                specs += [sp for sp in realistic_specs() if sp["name"] in args.solo.split(";") and sp not in specs]
            R.run("realista_conf", specs, EVAL_BASE, args.dias, patients, "realista, confirmación")
        if "grilla" in etapas:
            if "smart3|0" not in R.calib:
                R.calibrations([("smart3", k, REAL_STOCK, 0, f"smart3|{k}") for k in patients])
            R.run("grilla", grid_specs(), TUNE_BASE, args.dias_busqueda, patients, "grilla, búsqueda")
            R.run("grilla_conf", grid_confirm_specs(R, args.top_rescates), EVAL_BASE, args.dias, patients,
                  "grilla, confirmación")
        if "rescates" in etapas or "rescates_conf" in etapas:
            R.run("rescates_conf", rescue_confirm_specs(R, args.top_rescates), EVAL_BASE, args.dias, patients,
                  "rescates, confirmación")
    R.pool.shutdown(cancel_futures=True)
    write_report(R, args)
    R.log(f"listo: {DOC.relative_to(ROOT)}")


def screen_table(R, specs):
    calc = R.select("busqueda", "calc + stock")
    return {sp["name"]: summarize(R.select("busqueda", sp["name"]), calc) for sp in specs
            if R.select("busqueda", sp["name"])}


def all_search_specs(R):
    singles = single_specs()
    return singles + combo_specs(screen_table(R, singles))


def ranked(R):
    """Variantes del MPC con stock ordenadas por ΔTIR pareado contra la calculadora con stock (primero las factibles)."""
    calc = R.select("busqueda", "calc + stock")
    out = []
    for sp in all_search_specs(R):
        if sp["kind"] != "mpc" or not sp["safety"].get("stock"):
            continue
        s = summarize(R.select("busqueda", sp["name"]), calc)
        if s:
            out.append((sp, s))
    out.sort(key=lambda x: (not x[1]["hypo_ok"], -x[1].get("d_tir", -np.inf)))
    return out


def confirm_specs(R, top):
    base = [spec("calc", "calc"), spec("calc + stock", "calc", safety=STOCK), spec("MPC ref", cfg=REF),
            spec("MPC ref + stock", cfg=REF, safety=STOCK)]
    best = [sp for sp, s in ranked(R) if sp["name"] != "MPC ref + stock"][:top]
    return base + best


# ---------------------------------------------------------------------------- reporte
def fmt(x, nd=1):
    return "—" if x is None or not np.isfinite(x) else f"{x:.{nd}f}"


def table(R, etapa, names, ref_name):
    ref = R.select(etapa, ref_name)
    lines = ["| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | "
             f"ΔTIR vs {ref_name} [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | "
             "Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |",
             "|---|" + "---|" * 14]
    calc_rows = R.select(etapa, ref_name)
    for name in names:
        rows = R.select(etapa, name)
        s = summarize(rows, ref)
        if not s:
            continue
        d = f"{s['d_tir']:+.1f} [{s['d_lo']:+.1f}, {s['d_hi']:+.1f}]" if "d_tir" in s and name != ref_name else "—"
        wins = fmt(s.get("wins")) if name != ref_name else "—"
        lines.append(f"| {name} | {s['n']} | {s['tir']:.1f} | {s['tbr70']:.2f} ({s['tbr70_max_pac']:.1f}) | "
                     f"{s['tbr54']:.2f} | {s['tar180']:.1f} | {s['tar250']:.1f} | {d} | {wins} | {s['insulina']:.1f} | "
                     f"{s['carbs']:.0f} | {s['iny']:.1f} ({s['iny_max']:.0f}) | {s['ing']:.1f} ({s['resc']:.1f}) | {s['dias_resc_4']:.0f} | "
                     f"{success_count(rows, calc_rows)} |")
    return lines


def per_patient(R, etapa, names):
    patients = [p.name for p in cohort()]
    lines = ["| Estrategia | " + " | ".join(patients) + " |", "|---|" + "---|" * len(patients)]
    for name in names:
        rows = R.select(etapa, name)
        if not rows:
            continue
        cells = []
        for pn in patients:
            rs = [r for r in rows if r["paciente"] == pn]
            cells.append("—" if not rs else f"{np.mean([r['tir'] for r in rs]):.0f} / {np.mean([r['tbr70'] for r in rs]):.1f}")
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    return lines


def write_report(R, args):
    lines = ["# Experimentos del MPC: oráculo, stock y variantes", "",
             f"> Generado por `scripts/control_mpc/mpc_experiments.py` ({(time.time() - R.t0) / 60:.0f} min en esta corrida, "
             f"{args.procesos} procesos). Datos de cada simulación en `resultados/diseno_mpc/runs.csv`. No editar a mano.",
             "",
             "Mundo de prueba y pacientes: los de `resultados/diseno_mpc/resultados_mpc.md` (5 niños y HUPA-0027; glucagón, sensibilidad "
             "intradiaria, absorción acelerada por el ejercicio, residuo anaeróbico y sensor más ruidoso). Cada día es el "
             "mismo para todas las estrategias, así que las diferencias se calculan **pareadas por día** (IC 95 % "
             "bootstrap). «Cumplen» = pacientes con el criterio del Informe 5.4 (TBR < 70 ≤ 4 %, < 54 ≤ 1 %, TAR ≤ 25 % y "
             "más TIR que la calculadora de referencia sin más TBR < 70). «Stock» = ≤ 8 bolos al día contando los de "
             "comida y ≤ 4 ingestas extra (una guardada para un rescate; los rescates nunca se bloquean): ≤ 7 ingestas "
             "con las 3 comidas.", ""]
    if R.skipped:
        lines += ["**Simulaciones que no alcanzaron a correr:** " + "; ".join(R.skipped) + ".", ""]

    # ---- búsqueda
    singles = single_specs()
    names = [sp["name"] for sp in singles]
    combos = [sp["name"] for sp in combo_specs(screen_table(R, singles))]
    n_days = len({r["seed"] for r in R.rows if r["etapa"] == "busqueda"})
    lines += ["## 1. Búsqueda (semillas de ajuste)", "",
              f"{n_days} días distintos (semillas de ajuste, nunca usadas para evaluar). Todas las variantes del MPC "
              "parten de la restricción en TBR (≤ 4 % por horizonte, M26) con stock, y cambian una cosa; después se "
              "combinan las que mejoran el TIR sin pasar las metas de hipoglicemia (a lo más una por grupo). Las "
              "variantes «horizonte 60/…» acortan el horizonte entero: la restricción de hipoglicemia solo mira 1 h de "
              "día, así que una caída posterior no se ve (se incluyen porque las pidió el equipo; las «objetivo a …» "
              "miden el objetivo en la ventana corta y la seguridad en todo el horizonte).", "",
              "### De a una", ""] + table(R, "busqueda", names, "calc + stock")
    if combos:
        lines += ["", "### Combinaciones", ""] + table(R, "busqueda", ["MPC ref + stock"] + combos, "calc + stock")
    lines += ["", "Por paciente (TIR / TBR < 70, %):", ""] + per_patient(R, "busqueda", names + combos)
    rk = ranked(R)
    if rk:
        lines += ["", "**Orden en la búsqueda** (primero las que cumplen TBR < 70 ≤ 4 % en promedio y en cada paciente, "
                  "TBR < 54 ≤ 1 %, ≤ 4 ingestas extra al día en promedio y en al menos 3 de cada 4 días; luego por ΔTIR pareado "
                  "contra la calculadora con stock): " + "; ".join(
                      f"{i + 1}. {sp['name']} ({s['tir']:.1f} % TIR, {s['tbr70']:.2f} % bajo 70"
                      f"{'' if s['feasible'] else ', no cumple'})" for i, (sp, s) in enumerate(rk[:8])) + "."]

    # ---- confirmación
    conf = list(dict.fromkeys(r["variante"] for r in R.rows if r["etapa"] == "confirmacion"))
    if conf:
        n_days = len({r["seed"] for r in R.rows if r["etapa"] == "confirmacion"})
        lines += ["", "## 2. Confirmación (semillas de evaluación)", "",
                  f"{n_days} días distintos. Las mejores variantes de la búsqueda contra la calculadora con stock; "
                  "también la calculadora y el MPC de referencia sin stock.", ""] + table(
                      R, "confirmacion", conf, "calc + stock")
        lines += ["", "Frente a la calculadora sin stock:", ""] + table(R, "confirmacion", conf, "calc")
        lines += ["", "Por paciente (TIR / TBR < 70, %):", ""] + per_patient(R, "confirmacion", conf)

    # ---- rescates
    resc = [sp["name"] for sp in rescue_specs()]
    if any(R.select("rescates", n) for n in resc):
        n_days = len({r["seed"] for r in R.rows if r["etapa"] == "rescates"})
        lines += ["", "## 3. Rescates (decisión M30)", "",
                  f"Búsqueda: {n_days} días (semillas de ajuste). «Regla» = regla de los 15 inteligente (no repetir el "
                  "rescate mientras el CGM ya suba, dentro de 30 min); todas las variantes del MPC usan además la alarma "
                  "predictiva menos sensible (CGM < 80 y bajando, 2 lecturas seguidas con pronóstico < 70) y el stock. "
                  "R0 = MPC de referencia; R1 = presupuesto diario de TBR; R2 = R1 + umbral 65; R3 = R2 + horizonte "
                  "60/180 + gemelo con glucagón. «Rescates ≤ n» = presupuesto diario de rescates en la restricción.", ""]
        lines += table(R, "rescates", resc, "calc + stock + regla")
        conf = list(dict.fromkeys(r["variante"] for r in R.rows if r["etapa"] == "rescates_conf"))
        if conf:
            n_days = len({r["seed"] for r in R.rows if r["etapa"] == "rescates_conf"})
            lines += ["", f"Confirmación: {n_days} días (semillas de evaluación); pasan las que cumplen hipoglicemia y "
                      "≤ 4 rescates al día (en promedio y en 3 de cada 4 días), ordenadas por ΔTIR.", ""]
            lines += table(R, "rescates_conf", conf, "calc + stock + regla")
            lines += ["", "Por paciente (TIR / TBR < 70, %):", ""] + per_patient(R, "rescates_conf", conf)

    # ---- realista
    real = [sp["name"] for sp in realistic_specs()]
    if any(R.select("realista", n) for n in real):
        n_days = len({r["seed"] for r in R.rows if r["etapa"] == "realista"})
        lines += ["", "## 5. Topes realistas (decisión M32)", "",
                  f"Búsqueda: {n_days} días (semillas de ajuste). Topes de la literatura + 1: ≤ 6 bolos, ≤ 3 colaciones "
                  "(sin contar rescates) y ≤ 2 rescates al día. «Calc inteligente»: confirma el rescate con 2 lecturas "
                  "bajo 70 (o una bajo 55), no lo repite si la glucosa ya sube y se calibra con ≤ 2 rescates al día.", ""]
        lines += table(R, "realista", real, "calc inteligente")
        conf = list(dict.fromkeys(r["variante"] for r in R.rows if r["etapa"] == "realista_conf"))
        if conf:
            n_days = len({r["seed"] for r in R.rows if r["etapa"] == "realista_conf"})
            lines += ["", f"Confirmación: {n_days} días (semillas de evaluación).", ""]
            lines += table(R, "realista_conf", conf, "calc inteligente")
            lines += ["", "Por paciente (TIR / TBR < 70, %):", ""] + per_patient(R, "realista_conf", conf)

    # ---- oráculo
    orc = [sp["name"] for sp in oracle_specs()]
    if any(R.select("oraculo", n) for n in orc):
        n_days = len({r["seed"] for r in R.rows if r["etapa"] == "oraculo"})
        lines += ["", "## 4. Gemelo oráculo (semillas de evaluación, sin stock)", "",
                  f"{n_days} días distintos. MPC con la restricción en TBR (≤ 4 %). O1: el gemelo es el paciente real "
                  "(sus p1, p3, Gb, glucagón, sensibilidad intradiaria y absorción con ejercicio; R del filtro igual al "
                  "ruido del sensor) y usa la calculadora calibrada en ese paciente real (para el tope de dosis y la política "
                  "base). O2: además conoce los gramos y la absorción reales de cada comida y la sesión real. "
                  "O3: además, escenarios sin dispersión. calc-O1: calculadora calibrada en el paciente real de cada día "
                  "(la misma que usa el MPC oráculo); calc-O2: la misma, con los gramos reales.", ""]
        for ref in ("calc-O0", "calc-O1", "calc-O2"):
            lines += [f"Frente a {ref}:", ""] + table(R, "oraculo", orc, ref) + [""]
        lines += ["Por paciente (TIR / TBR < 70, %):", ""] + per_patient(R, "oraculo", orc)

    lines += ["", "## Calculadoras calibradas", "",
              "ICR [g/U] / CF [mg/dL/U]. El MPC usa siempre la del gemelo sin stock (salvo en el oráculo); la "
              "calculadora con stock usa la calibrada con su stock. La calculadora oráculo se calibra en el paciente "
              "real de cada día (mediana de esos días abajo).", "",
              "| Paciente | Gemelo | Gemelo con stock | Paciente real (oráculo, mediana) |", "|---|---|---|---|"]
    for k, p in enumerate(cohort()):
        c = [R.calib.get(f"{w}|{k}") for w in ("nominal|libre", "nominal|stock")]
        orc = [v for key, v in R.calib.items() if key.startswith("oracle_day|")
               and (int(key.split("|")[1]) - EVAL_BASE) // 10_000 == k + 1]
        cells = ["—" if x is None else f"{x['icr']:g} / {x['cf']:g}" for x in c]
        cells.append("—" if not orc else f"{np.median([x['icr'] for x in orc]):g} / {np.median([x['cf'] for x in orc]):g}")
        lines.append(f"| {p.name} | " + " | ".join(cells) + " |")
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
