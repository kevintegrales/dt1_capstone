"""Perfil de glucosa de la población amplia con su terapia habitual, para compararlo con Chile (información, no metas).

UVA/Padova y mGIPsim: el historial de 28 días con la receta titulada (la preparación de cada persona).
Cohorte: 5 días con las reglas 500/1800 (no tiene titulación). Escribe archivo/experimentos_intermedios/revision/glucemia_poblacion.csv
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[3])
sys.path.insert(0, ROOT)
N = int(os.environ.get("N_PERSONAS", "30"))


def gmi(mean_mgdl):
    return 3.31 + 0.02392 * mean_mgdl     # Bergenstal et al., Diabetes Care 2018


def one(task):
    import numpy as np
    from mpc import bench
    from mpc.poblacion import describe
    mundo, k = task
    if mundo == "cohorte":
        w = bench.get_world("cohorte", n=N, poblacion="amplia")
        v = bench.variant("Reglas 500/1800", world={"quiet_night": True})
        G = np.concatenate([w.run(k, v, s, seed).G for s, _, seed in w.days(k, 5, bench.TUNE)])
        d = describe(w.patients[k])
        terapia = "reglas 500/1800"
    else:
        w = bench.get_world(mundo, n=N, poblacion="amplia")
        s = w.subjects()[k]
        prep = w.prep(s)
        G = np.asarray(prep.history.cgm, float)
        d = describe(prep.person)
        terapia = "receta titulada"
    G = G[np.isfinite(G)]
    return {"mundo": mundo, "k": k, "grupo": d["grupo"], "edad": d["edad"], "peso": d["peso"], "terapia": terapia,
            "glucosa_media": round(float(G.mean()), 1), "gmi": round(gmi(G.mean()), 2),
            "tir": round(100 * float(np.mean((G >= 70) & (G <= 180))), 1), "tbr70": round(100 * float(np.mean(G < 70)), 2),
            "tar180": round(100 * float(np.mean(G > 180)), 1), "cv": round(100 * float(G.std() / G.mean()), 1)}


if __name__ == "__main__":
    tasks = [(m, k) for k in range(N) for m in ("cohorte", "uva", "mgipsim")]
    out = os.path.join(ROOT, "archivo", "experimentos_intermedios", "revision", "glucemia_poblacion.csv")
    with ProcessPoolExecutor(4) as pool, open(out, "w", newline="", encoding="utf-8") as fh:
        w = None
        for r in pool.map(one, tasks):
            if w is None:
                w = csv.DictWriter(fh, fieldnames=list(r))
                w.writeheader()
            w.writerow(r)
            fh.flush()
            print(r, flush=True)
