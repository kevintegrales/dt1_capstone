"""RL frente al MPC y las calculadoras en las **30 personas de UVA/Padova** (10 niños, 10 adolescentes, 10 adultos).

Mismo protocolo que ``scripts/control_mpc/uva_gemelo.py`` (mismos días de evaluación, mismo gemelo ajustado al historial de
cada persona, mismas calculadoras); la evaluación del MPC del repositorio usó las 15 primeras. Se guarda cada día
con los atributos de la persona: edad, peso, insulina diaria total (TDI), CR, CF y basal.

Uso:  python scripts/control_rl/rl_uva.py [--dias 10] [--estrategias "..."]
Necesita la preparación de las personas en ``datos_locales/uva_gemelo/`` (``scripts/control_mpc/uva_gemelo.py``, etapa preparar).
Escribe ``resultados/rl/uva30_runs.csv`` (se reanuda si se corta).
"""

import os

os.environ.setdefault("NUMBA_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import multiprocessing  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

RUNS = ROOT / "resultados" / "rl" / "uva30_runs.csv"
SMART_CACHE = ROOT / "datos_locales" / "uva_gemelo" / "smart_calcs.json"
BEST_MPC = "MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2"
MODELS = {"RL v1": "modelos_rl/v1/final", "RL v2": "modelos_rl/v2/final", "RL v3": "modelos_rl/v3/final", "RL v4": "modelos_rl/v4/final", "RL v1-K": "modelos_rl/v1k/final"}
DEFAULT = ["Reglas 500/1800", "Habitual (titulada)", "Calculadora inteligente", "Base del RL", "MPC R1 (M30)",
           BEST_MPC, "RL v1", "RL v2"]
FIELDS = ["persona", "grupo", "edad", "peso", "tdi", "cr", "cf", "basal", "carbs_dia", "dia", "seed", "estrategia",
          "tir", "tbr70", "tbr54", "tar180", "tar250", "cv", "insulina", "carbs", "inyecciones", "ingestas", "rescates"]
_MODEL = {}


def all_names():
    import uva_gemelo as ug
    return [n for g in ("child", "adolescent", "adult") for n in ug.GROUPS[g]]


def smart_task(name):
    import uva_gemelo as ug
    prep, _ = ug.prepare_person(name)
    c = ug.smart_calc(prep)
    return name, {f: getattr(c, f) for f in c.__dataclass_fields__}


def build(name, uva_name, smart):
    import uva_gemelo as ug
    from mpc.config import CalculatorSettings
    from rl.agent import RLStrategy, sb3_policy
    from rl.env import RL_SAFETY, SMART3
    prep, extra = ug.prepare_person(uva_name)
    extra = {**extra, "smart_calc": CalculatorSettings(**smart)}
    table = ug.strategies(prep, extra)
    unified = {"Reglas 500/1800": ug.RULES, "Habitual (titulada)": ug.HABITUAL,
               "Calculadora inteligente": ug.SMART_CALC_NAME, "MPC R1 (M30)": ug.MPC_CURRENT}
    if name in unified:
        return prep, table[unified[name]]
    twin = prep.twin
    base = twin.with_calc(replace(twin.calc, **SMART3))
    if name == "Base del RL":
        from rl_evaluate import BaseRL, calc_policy_factory
        s = BaseRL(base, safety=RL_SAFETY)
        s.policy = calc_policy_factory(s)
        return prep, s
    if name.startswith("RL"):
        if name == "RL presets":   # la política del tipo del paciente, elegida con el p1 y el p3 de su gemelo
            from rl.presets import model_path, preset_of
            path = str(ROOT / model_path(preset_of(twin.params)))
        else:
            path = str(ROOT / MODELS[name])
        if path not in _MODEL:
            from sb3_contrib import MaskablePPO
            _MODEL[path] = MaskablePPO.load(path, device="cpu")
        return prep, RLStrategy(base, safety=RL_SAFETY, policy=sb3_policy(_MODEL[path]))
    return prep, ug.preset_strategy(prep, extra, name)


def one_task(task):
    name, uva_name, day, smart = task
    import torch
    torch.set_num_threads(1)
    import uva_gemelo as ug
    from mpc.practice import EVALUATION_SEED, PracticeSettings, practice_day, run_practice_day
    prep, strat = build(name, uva_name, smart)
    person = prep.person
    seed = EVALUATION_SEED + 1000 * person.index + day
    plan = practice_day(person, "none", seed, PracticeSettings())
    o = run_practice_day(person, strat, plan, PracticeSettings())
    m = o.metrics
    q = person.base.info["quest"]
    return {"persona": person.name, "grupo": ug.group_of(person), "edad": q["edad"], "peso": person.uva["BW"],
            "tdi": q["TDI"], "cr": q["CR"], "cf": q["CF"], "basal": person.base.basal_u_per_day,
            "carbs_dia": person.base.daily_carbs, "dia": day, "seed": seed, "estrategia": name,
            "tir": m["tir_pct"], "tbr70": m["tbr70_pct"], "tbr54": m["tbr54_pct"], "tar180": m["tar180_pct"],
            "tar250": m["tar250_pct"], "cv": m["cv_pct"], "insulina": o.insulin_bolus, "carbs": o.carbs_extra,
            "inyecciones": o.injections, "ingestas": o.intakes,
            "rescates": sum(1 for d in o.decisions if d["evento"] == "alarm" and d["carbohidratos"] > 0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=10)
    ap.add_argument("--estrategias", default=";".join(DEFAULT))
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    args = ap.parse_args()
    t0 = time.time()
    cache_dir = ROOT / "datos_locales" / "uva_gemelo"
    names = [n for n in all_names() if (cache_dir / f"{n.replace('#', '_')}.pkl").exists()]
    print(f"{len(names)} personas preparadas", flush=True)
    pool = ProcessPoolExecutor(max_workers=args.procesos, mp_context=multiprocessing.get_context("spawn"))
    smart = json.loads(SMART_CACHE.read_text()) if SMART_CACHE.exists() else {}
    for n, c in pool.map(smart_task, [n for n in names if n not in smart]):
        smart[n] = c
    SMART_CACHE.write_text(json.dumps(smart))
    strategies = [s for s in args.estrategias.split(";") if s]
    strategies = [s for s in strategies if not s.startswith("RL") or s == "RL presets" or (ROOT / (MODELS[s] + ".zip")).exists()]
    done = set()
    if RUNS.exists():
        done = {(r["estrategia"], r["persona"], int(r["dia"])) for r in csv.DictReader(open(RUNS))}
    import uva_gemelo as ug  # noqa: F401
    from mpc.practice import uva_persons
    label = {n: uva_persons([n])[0].name for n in names}
    tasks = [(s, n, d, smart[n]) for d in range(args.dias) for n in names for s in strategies
             if (s, label[n], d) not in done]
    print(f"{len(tasks)} días por simular", flush=True)
    new = not RUNS.exists()
    fh = open(RUNS, "a", newline="")
    w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
    if new:
        w.writeheader()
    futs = [pool.submit(one_task, t) for t in tasks]
    for k, f in enumerate(as_completed(futs)):
        w.writerow(f.result())
        if (k + 1) % 100 == 0:
            fh.flush()
            print(f"[{(time.time() - t0) / 60:5.1f} min] {k + 1}/{len(tasks)}", flush=True)
    fh.close()
    pool.shutdown()
    print(f"listo en {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
