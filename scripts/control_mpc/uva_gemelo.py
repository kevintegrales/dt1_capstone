"""El gemelo de Deichmann frente a personas UVA/Padova, y el ajuste actual del MPC con ellas (decisión M31).

Tres etapas, con las 30 personas de simglucose (10 niños, 10 adolescentes y 10 adultos; sin ejercicio):

1. **Pronóstico.** Con el protocolo de la validación «como en la práctica» (M27–M28: terapia titulada,
   historial de 28 días, gemelo ajustado solo con ese historial), se mide cuánto se equivoca cada versión
   del gemelo al predecir la glucosa a 30, 60, 120 y 240 min en 7 días nuevos:
   * Deichmann original con los parámetros de la población (sin ajustar);
   * Deichmann original ajustado al historial (el gemelo del MPC);
   * el mismo ajuste con p1 fijo en el valor de la población (¿por qué p1 se va a 0?);
   * Deichmann modificado: el ajustado con el módulo de glucagón (la variante «gemelo con glucagón»);
   * la persistencia («la glucosa seguirá igual») como referencia mínima.
   Cada versión se prueba «sola» (el modelo corrigiendo solo el nivel a la lectura) y con el filtro de
   Kalman del MPC, que es como la usa el MPC.
2. **Respuestas.** Una comida de 50 g sin bolo y un bolo de 0,05 U/kg en ayunas, en la persona UVA/Padova
   y en cada versión del gemelo: muestra en qué se parecen y en qué no (absorción, acción de la insulina).
3. **Lazo cerrado.** 10 días nuevos por persona: el MPC con el ajuste actual (``CURRENT_MPC``,
   ``CURRENT_SAFETY``, ``CURRENT_CALC``, M29–M30) y el MPC de la validación práctica (TBR ≤ 4 %), contra
   las calculadoras de la práctica (reglas 500/1800 y 500/1500, habitual titulada, calibrada en el gemelo) y la
   calibrada con el mismo stock y la regla de los 15 inteligente.

Lo pesado (titulación, historial y ajustes) se guarda en ``datos_locales/uva_gemelo/`` (fuera del
repositorio) y se reutiliza. Las simulaciones del lazo se guardan en ``resultados/diseno_mpc/uva_gemelo/runs.csv``.

Uso:  python scripts/control_mpc/uva_gemelo.py [--etapas preparar,respuestas,lazo] [--grupos child,adolescent,adult]
                                   [--dias 10] [--minutos 60] [--procesos N]
Escribe resultados/diseno_mpc/resultados_uva_gemelo.md y resultados/diseno_mpc/figuras/uva_*.png.
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import multiprocessing  # noqa: E402
import pickle  # noqa: E402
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

from mpc.calibration import calibrate_calculator  # noqa: E402
from mpc.config import R1_CALC as CURRENT_CALC, R1_MPC as CURRENT_MPC, R1_SAFETY as CURRENT_SAFETY  # noqa: E402
from mpc.config import MPCConfig, SafetyConfig  # noqa: E402
from t1dsim.test_world import TEST_SENSOR  # noqa: E402
from mpc.forecast import ukf_forecast  # noqa: E402
from mpc.practice import (EVALUATION_SEED, FIT_START, PracticeSettings, fit_twin, practice_day, prepare,  # noqa: E402
                          run_practice_day, to_daydata, uva_persons)
from mpc.strategies import CalculatorStrategy, MPCStrategy  # noqa: E402
from mpc.uva_padova import ADOLESCENTS, ADULTS, CHILDREN, UVAPadovaPatient, basal_u_per_min  # noqa: E402
from t1dsim.baselines import persistence  # noqa: E402
from t1dsim.config import VANILLA, ModelConfig  # noqa: E402
from t1dsim.inputs import ub_from_daily_basal  # noqa: E402
from t1dsim.metrics import rmsd  # noqa: E402
from t1dsim.params import DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, update  # noqa: E402
from t1dsim.simulator import Simulator  # noqa: E402
from t1dsim.validation import horizon_forecast  # noqa: E402

CACHE = ROOT / "datos_locales" / "uva_gemelo"
OUT = ROOT / "resultados" / "diseno_mpc" / "uva_gemelo"
RUNS = OUT / "runs.csv"
DOC = ROOT / "resultados" / "diseno_mpc" / "resultados_uva_gemelo.md"
FIG = ROOT / "resultados" / "diseno_mpc" / "figuras"
GROUPS = {"child": CHILDREN, "adolescent": ADOLESCENTS, "adult": ADULTS}
GROUP_LABEL = {"child": "niños", "adolescent": "adolescentes", "adult": "adultos"}
FORECAST_SEED = 740_000     # días de prueba del pronóstico (distintos de historial y evaluación)
FORECAST_DAYS = 7
HORIZONS = (30, 60, 120, 240)
GLUCAGON = ModelConfig(glucagon=True)

# Versiones del gemelo: (clave, etiqueta)
VERSIONS = (("poblacion", "Deichmann original, población (sin ajustar)"),
            ("ajustado", "Deichmann original, ajustado (gemelo del MPC)"),
            ("p1_fijo", "Ajustado con p1 fijo (población)"),
            ("glucagon", "Deichmann modificado: ajustado + glucagón"))

# Estrategias del lazo
RULES, RULES_1500 = "reglas 500/1800", "reglas 500/1500"
HABITUAL, TWIN_CALC = "habitual (titulada)", "calibrada en el gemelo"
TWIN_STOCK = "calibrada + stock + regla"
MPC_PRACTICE = "MPC (TBR ≤ 4 %)"
MPC_CURRENT = "MPC ajuste actual"
# Variantes que salen de los resultados con UVA/Padova: el MPC conservador de la validación práctica con el stock,
# y además con el presupuesto de rescates y la regla de los 15 inteligente (sin presupuesto diario de TBR ni la
# alarma menos sensible, que con estas personas dejaron más hipoglicemia).
MPC_PRACTICE_STOCK = "MPC (TBR ≤ 4 %) + stock"
MPC_PRACTICE_RESCUE = "MPC (TBR ≤ 4 %) + stock + rescates ≤ 3"
# Topes realistas (decisión M32; ver scripts/control_mpc/mpc_experiments.py): ≤ 6 bolos, ≤ 3 colaciones y ≤ 2 rescates al día.
SMART_CALC_NAME = "calc inteligente (3 lecturas)"
MPC_R1_REAL = "MPC R1 realista (3 lecturas)"
MPC_CONS_REAL = "MPC conservadora realista (3 lecturas)"
REAL_STOCK = SafetyConfig(stock=True, max_injections_stock=6, max_snacks_per_day=3, snacks_exclude_rescues=True)
SMART = {"rescue_smart": True, "rescue_confirm": 3, "rescue_skip_rising": True}   # 3 lecturas (M32)
ALARM3 = {"alarm_cgm_max": 75.0, "alarm_confirm": 3}
STRATEGIES = (RULES, RULES_1500, HABITUAL, TWIN_CALC, TWIN_STOCK, MPC_PRACTICE, MPC_CURRENT, MPC_PRACTICE_STOCK,
              MPC_PRACTICE_RESCUE, SMART_CALC_NAME, MPC_R1_REAL, MPC_CONS_REAL)
FIELDS = ["persona", "grupo", "dia", "seed", "estrategia", "tir", "tbr70", "tbr54", "tar180", "tar250", "cv",
          "insulina", "carbs", "inyecciones", "ingestas", "rescates"]


def group_of(person):
    return person.uva["Name"].split("#")[0]


# ---------------------------------------------------------------------------- etapa 1: preparar y pronosticar
def pooled(results):
    """RMSD por horizonte juntando los pares (predicho, observado) de varios días."""
    out = {}
    for h in HORIZONS:
        pred = [x for r in results for x in r[h][0]]
        obs = [x for r in results for x in r[h][1]]
        out[h] = rmsd(pred, obs) if obs else float("nan")
    return out


def twin_spec(prep, extra, key):
    """(parámetros, f, τ, módulos) de una versión del gemelo."""
    person = prep.person
    if key == "poblacion":
        return update(person.base.params, **FIT_START), DEFAULT_MEAL_F, DEFAULT_MEAL_TAU, VANILLA
    twin = extra["twin_p1"] if key == "p1_fijo" else prep.twin
    return twin.params, twin.meal_f, twin.meal_tau, GLUCAGON if key == "glucagon" else VANILLA


def prepare_person(name):
    """Titulación, historial, gemelos ajustados, calculadoras y pronósticos de una persona (cacheado)."""
    path = CACHE / f"{name.replace('#', '_')}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    settings = PracticeSettings()
    person = uva_persons([name])[0]
    t0 = time.time()
    prep = prepare(person, settings)
    twin_p1, fit_p1 = fit_twin(person, prep.history.days, settings, fixed_p1=True)
    stock_calc, _ = calibrate_calculator(prep.twin, safety=CURRENT_SAFETY)
    extra = {"twin_p1": twin_p1, "fit_p1": fit_p1, "stock_calc": stock_calc}
    # días nuevos con la terapia habitual, solo para medir el pronóstico
    days = []
    for d in range(FORECAST_DAYS):
        seed = FORECAST_SEED + 1000 * person.index + d
        plan = practice_day(person, "none", seed, settings)
        out = run_practice_day(person, CalculatorStrategy(person.patient(prep.habitual)), plan, settings)
        days.append(to_daydata(out, plan, person, np.random.default_rng([seed, 4]), settings.log_time_sd))
    fc = {"persistencia": pooled([persistence(day, HORIZONS) for day in days])}
    for key, _ in VERSIONS:
        params, f, tau, config = twin_spec(prep, extra, key)
        fc[f"{key}|filtro"] = pooled([ukf_forecast(day, params, f, tau, horizons=HORIZONS, config=config).pairs
                                      for day in days])
        if config is VANILLA:  # el modelo «solo»: corrige el nivel a la lectura y simula (sin tendencia)
            fc[f"{key}|solo"] = pooled([horizon_forecast(day, params, f, tau, HORIZONS, trend_decay=None).pairs
                                        for day in days])
    extra["forecast"] = fc
    extra["seconds"] = time.time() - t0
    result = (prep, extra)
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(result))
    return result


# ---------------------------------------------------------------------------- etapa 2: respuestas
def uva_response(p, meal_g=0.0, bolus_u=0.0, t_event=30, n=360):
    """Glucosa en sangre [mg/dL] por minuto de la persona UVA/Padova desde su equilibrio."""
    pat = UVAPadovaPatient(p)
    basal = basal_u_per_min(p)
    G = [pat.blood_glucose]
    for k in range(n):
        pat.step(meal_g if k == t_event else 0.0, basal + (bolus_u if k == t_event else 0.0))
        G.append(pat.blood_glucose)
    return np.array(G)


def twin_response(prep, extra, key, meal_g=0.0, bolus_u=0.0, t_event=30, n=360):
    params, f, tau, config = twin_spec(prep, extra, key)
    basal = prep.person.base.basal_u_per_day
    sim = Simulator(params, config=config, horizon=n + 1, tod0=480.0)
    sim.reset(ub=ub_from_daily_basal(basal))
    if meal_g:
        sim.add_meal(t_event, meal_g, f=f, tau_m=tau)
    if bolus_u:
        sim.add_bolus(t_event, bolus_u)
    sim.advance_to(n)
    return sim.G_hist[0, :n + 1].copy()


def responses(prepared):
    """{persona: {experimento: {versión: ΔG por minuto}}} (cambio respecto del inicio)."""
    out = {}
    for prep, extra in prepared:
        p = prep.person.uva
        dose = round(0.05 * p["BW"], 1)
        exps = {"comida 50 g": {"meal_g": 50.0}, f"bolo {dose:g} U": {"bolus_u": dose}}
        res = {}
        for label, kw in exps.items():
            curves = {"uva": uva_response(p, **kw)}
            for key, _ in VERSIONS:
                curves[key] = twin_response(prep, extra, key, **kw)
            res[label] = {k: v - v[0] for k, v in curves.items()}
        out[prep.person.name] = res
    return out


# ---------------------------------------------------------------------------- etapa 3: lazo cerrado
def smart_calc(prep):
    """Calculadora inteligente (M32) calibrada en el gemelo ajustado: regla inteligente, stock realista y ≤ 2 rescates."""
    path = CACHE / f"smart3_{prep.person.uva['Name'].replace('#', '_')}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    twin = prep.twin.with_calc(replace(prep.twin.calc, **SMART))
    calc, _ = calibrate_calculator(twin, safety=REAL_STOCK, sensor=TEST_SENSOR, rescue_max=2.0)
    path.write_bytes(pickle.dumps(calc))
    return calc


def strategies(prep, extra):
    person, twin = prep.person, prep.twin
    calcs = prep.calculators

    def calc(settings, safety=None):
        return CalculatorStrategy(person.patient(settings), safety=safety)

    return {
        RULES: calc(calcs[RULES]),
        RULES_1500: calc(calcs[RULES_1500]),
        HABITUAL: calc(calcs[HABITUAL]),
        TWIN_CALC: calc(calcs[TWIN_CALC]),
        TWIN_STOCK: calc(replace(extra["stock_calc"], **CURRENT_CALC), CURRENT_SAFETY),
        MPC_PRACTICE: MPCStrategy(twin, cfg=MPCConfig(constraint="tbr", tbr70_max=0.04, tbr54_max=0.01)),
        MPC_CURRENT: MPCStrategy(twin.with_calc(replace(twin.calc, **CURRENT_CALC)), cfg=CURRENT_MPC,
                                 safety=CURRENT_SAFETY),
        SMART_CALC_NAME: calc(extra["smart_calc"], REAL_STOCK),
        MPC_R1_REAL: MPCStrategy(twin.with_calc(replace(twin.calc, **SMART)),
                                 cfg=replace(CURRENT_MPC, rescue_budget=2.0, **ALARM3), safety=REAL_STOCK),
        MPC_CONS_REAL: MPCStrategy(twin.with_calc(replace(twin.calc, **SMART)),
                                   cfg=MPCConfig(constraint="tbr", tbr70_max=0.04, tbr54_max=0.01, rescue_budget=2.0,
                                                 **ALARM3), safety=REAL_STOCK),
        MPC_PRACTICE_STOCK: MPCStrategy(twin, cfg=MPCConfig(constraint="tbr", tbr70_max=0.04, tbr54_max=0.01),
                                        safety=CURRENT_SAFETY),
        MPC_PRACTICE_RESCUE: MPCStrategy(twin.with_calc(replace(twin.calc, **CURRENT_CALC)),
                                         cfg=MPCConfig(constraint="tbr", tbr70_max=0.04, tbr54_max=0.01,
                                                       rescue_budget=3.0), safety=CURRENT_SAFETY),
    }


def preset_strategy(prep, extra, name):
    """Una estrategia de mpc/presets.py (M33) por su nombre: las de la grilla, por ejemplo."""
    from mpc.presets import PRESETS, grid_presets
    p = {**PRESETS, **{g.name: g for g in grid_presets()}}[name]
    twin = prep.twin
    if p.kind == "mpc":
        return MPCStrategy(twin.with_calc(replace(twin.calc, **p.calc_over)), cfg=p.mpc_config(), safety=p.safety)
    source = {"inteligente": extra["smart_calc"], "reglas_1800": prep.calculators[RULES],
              "reglas_1500": prep.calculators[RULES_1500], "calibrada_stock": extra["stock_calc"]}[p.calc_source]
    return CalculatorStrategy(prep.person.patient(replace(source, **p.calc_over)), safety=p.safety)


def loop_task(task):
    prep, extra, day, name = task
    person = prep.person
    seed = EVALUATION_SEED + 1000 * person.index + day   # los mismos días que la validación práctica (--uva)
    plan = practice_day(person, "none", seed, PracticeSettings())
    table = strategies(prep, extra)
    strat = table[name] if name in table else preset_strategy(prep, extra, name)
    o = run_practice_day(person, strat, plan, PracticeSettings())
    m = o.metrics
    return {"persona": person.name, "grupo": group_of(person), "dia": day, "seed": seed, "estrategia": name,
            "tir": m["tir_pct"], "tbr70": m["tbr70_pct"], "tbr54": m["tbr54_pct"], "tar180": m["tar180_pct"],
            "tar250": m["tar250_pct"], "cv": m["cv_pct"], "insulina": o.insulin_bolus, "carbs": o.carbs_extra,
            "inyecciones": o.injections, "ingestas": o.intakes,
            "rescates": sum(1 for d in o.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0)}


def load_runs():
    if not RUNS.exists():
        return []
    rows = list(csv.DictReader(open(RUNS, newline="", encoding="utf-8")))
    for r in rows:
        for k in FIELDS:
            if k not in ("persona", "grupo", "estrategia"):
                r[k] = float(r[k])
    return rows


def append_run(row):
    new = not RUNS.exists()
    with open(RUNS, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)


# ---------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapas", default="preparar,respuestas,lazo")
    ap.add_argument("--grupos", default="child,adolescent,adult")
    ap.add_argument("--dias", type=int, default=10, help="días evaluados por persona en el lazo cerrado")
    ap.add_argument("--minutos", type=float, default=60.0, help="tiempo máximo del lazo cerrado")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--personas", type=int, default=None, help="solo las primeras N de cada grupo (prueba)")
    ap.add_argument("--presets", default="", help="estrategias extra de mpc/presets.py, separadas por «;»")
    args = ap.parse_args()
    t0 = time.time()
    names = [n for g in args.grupos.split(",") for n in GROUPS[g][:args.personas]]
    etapas = args.etapas.split(",")
    pool = ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn"))

    def log(msg):
        print(f"[{(time.time() - t0) / 60:5.1f} min] {msg}", flush=True)

    log(f"preparando {len(names)} personas (titulación, historial, ajustes y pronósticos)")
    futs = {pool.submit(prepare_person, n): n for n in names}
    prepared = {}
    for f in as_completed(futs):
        prepared[futs[f]] = f.result()
        log(f"  {futs[f]} listo ({len(prepared)}/{len(names)})")
    prepared = [prepared[n] for n in names]

    resp = responses(prepared) if "respuestas" in etapas else {}

    if "lazo" in etapas:
        OUT.mkdir(parents=True, exist_ok=True)
        done = {(r["persona"], int(r["dia"]), r["estrategia"]) for r in load_runs()}
        # sin el historial (pesado de enviar a cada proceso): el lazo solo usa la persona, el gemelo y las calculadoras
        smart = dict(zip([p.person.name for p, _ in prepared], pool.map(smart_calc, [p for p, _ in prepared])))
        lite = [(replace(prep, history=None), {"stock_calc": extra["stock_calc"], "smart_calc": smart[prep.person.name]})
                for prep, extra in prepared]
        tasks = [(prep, extra, day, name) for day in range(args.dias) for prep, extra in lite
                 for name in list(STRATEGIES) + [n for n in args.presets.split(";") if n]
                 if (prep.person.name, day, name) not in done]
        deadline = t0 + 60 * args.minutos
        log(f"lazo cerrado: {len(tasks)} simulaciones")
        futs = [pool.submit(loop_task, t) for t in tasks]
        for i, f in enumerate(as_completed(futs)):
            append_run(f.result())
            if (i + 1) % 100 == 0:
                log(f"  {i + 1}/{len(tasks)}")
            if time.time() > deadline:
                for x in futs:
                    x.cancel()
                log("tiempo agotado: el resto queda para otra corrida (se reanuda desde runs.csv)")
                break
    pool.shutdown(cancel_futures=True)
    import uva_gemelo_reporte
    uva_gemelo_reporte.write(prepared, resp, load_runs(), time.time() - t0)
    log(f"listo: {DOC.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
