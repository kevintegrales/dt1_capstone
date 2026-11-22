"""Piloto de costos: núcleo·segundos por día de cada tipo de estrategia, por preparar a una persona y por calibrar."""
import csv
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))

KW = {"cohorte": {"n": 300}, "uva": {"n": 240}, "mgipsim": {"n": 240}}


def task(t):
    kind, world_name, subject, payload = t
    from mpc import bench
    w = bench.get_world(world_name, **KW[world_name])
    s = w.subjects()[subject]
    t0 = time.process_time()
    if kind == "prep":
        w.prep(s)
        return {"tipo": "preparar", "mundo": world_name, "seg": time.process_time() - t0}
    if kind == "calib":
        w.calibrate(s, payload)
        return {"tipo": "calibrar · " + payload.name, "mundo": world_name, "seg": time.process_time() - t0}
    v, session, seed, label = payload
    w.run(s, v, session, seed)
    return {"tipo": label, "mundo": world_name, "sesion": session, "seg": time.process_time() - t0}


def main(out):
    from mpc import bench
    from pruebas_finales.correr import ANCHOR
    tasks = []
    # preparar personas nuevas y calibrar calculadoras de pacientes nuevos
    for k in (31, 32, 33):
        tasks.append(("prep", "uva", k, None))
    for k in (20, 21, 22):
        tasks.append(("prep", "mgipsim", k, None))
    for k in (150, 151):
        for name in ("Calculadora calibrada + stock", "Calculadora inteligente"):
            tasks.append(("calib", "cohorte", k, bench.variant(name)))
    # días con personas ya preparadas o calibradas
    ex = ("aerobic_low", "aerobic_high", "intervals", "strength")
    for world, subjects in (("cohorte", (12, 13)), ("uva", (30,)), ("mgipsim", (0, 1))):
        anchor = {"anchor": ANCHOR} if world != "cohorte" else {}
        mpc = bench.variant("MPC final", "MPC final", world={"quiet_night": True, **anchor})
        mpc_ex = bench.variant("MPC sin anunciar", "MPC final", world={"quiet_night": True, **anchor, "session_lead": "nunca"})
        cal = bench.variant("Calculadora inteligente", "Calculadora inteligente", world={"quiet_night": True, **anchor})
        w = bench.get_world(world, **KW[world])
        for subj in subjects:
            s = w.subjects()[subj]
            days = w.days(s, 4, bench.TUNE) if world != "mgipsim" else w.days(s, 1, bench.TUNE)
            for session, _, seed in days:
                tasks.append(("day", world, subj, (mpc, session, seed, "día MPC")))
                tasks.append(("day", world, subj, (cal, session, seed, "día calculadora")))
                if session in ex:
                    tasks.append(("day", world, subj, (mpc_ex, session, seed, "día MPC sin anunciar")))
    rows = []
    t0 = time.time()
    with ProcessPoolExecutor(4) as pool:
        for r in pool.map(task, tasks):
            rows.append(r)
    with open(out, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["tipo", "mundo", "sesion", "seg"])
        wr.writeheader()
        wr.writerows(rows)
    print(f"{len(rows)} tareas en {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1])
