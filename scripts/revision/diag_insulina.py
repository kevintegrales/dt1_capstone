"""Diagnóstico B1: ¿de dónde sale la insulina extra del MPC anclado en mGIPsim?

Para cada decisión del MPC guarda el tipo de evento, la dosis elegida y la dosis que habría dado su calculadora
anclada (política base) en ese mismo momento. Además corre la Habitual los mismos días.
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2])
sys.path.insert(0, ROOT)
OUT = sys.argv[1]


def one(task):
    k, session, seed = task
    from mpc import bench
    from mpc.calculator import bolus_units, correction_units
    from mpc.closed_loop import run_day
    from mpc.practice import PracticeSettings, practice_day
    from mpc.calculator import meal_reduction
    w = bench.get_world("mgipsim", n=12)
    name = w.subjects()[k]
    rows = []
    for vname, preset in (("MPC final anclado", "MPC final"), ("Habitual (titulada)", "Habitual (titulada)"),
                          ("Calculadora inteligente anclada", "Calculadora inteligente")):
        world_opts = {"quiet_night": True}
        if vname != "Habitual (titulada)":
            world_opts["anchor"] = (0.8, 1.25)
        v = bench.variant(vname, preset, world=world_opts)
        strat = w.strategy(name, v)
        orig = strat.decide

        def decide(event, strat=strat, orig=orig):
            rec, calc = strat.record, strat.calc
            g, iob = rec.cgm_now(event.t), rec.iob(event.t)
            if event.kind == "meal":
                red, _ = meal_reduction(rec, event.t, calc)
                ref = float(bolus_units(event.meal_grams, g, iob, calc, red))
            elif event.kind == "alarm":
                ref = 0.0
            else:
                ref = float(correction_units(g, iob, calc))
            dec = orig(event)
            rows.append({"persona": name, "sesion": session, "seed": seed, "variante": vname, "evento": event.kind,
                         "t": event.t, "glucosa": round(float(g), 1), "iob": round(float(iob), 2),
                         "dosis": dec.action.dose, "ref_calc": round(ref, 2),
                         "carbs": dec.action.carbs, "certificada": getattr(dec, "certified", None)})
            return dec
        strat.decide = decide
        settings = PracticeSettings()
        person = w.prep(name).person
        plan = practice_day(person, session, seed, settings)
        world = person.world(plan, settings)
        run_day(person.base, None, strat, plan, world=world, quiet_night=True)
    return rows


if __name__ == "__main__":
    from mpc import bench
    w = bench.get_world("mgipsim", n=12)
    tasks = [(k, s, seed) for k, name in enumerate(w.subjects()) for s, _, seed in w.days(name, 1, bench.TUNE)]
    out = []
    with ProcessPoolExecutor(4) as pool:
        for r in pool.map(one, tasks):
            out += r
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(out[0]))
        wr.writeheader()
        wr.writerows(out)
    print(len(out), "decisiones")
