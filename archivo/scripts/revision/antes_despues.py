"""¿Cómo cambia el MPC final con las modificaciones de S0? Una persona por mundo, mismos días de ajuste.

antes: MPC final sin anclar, sin tope, sin despertar espontáneo (la versión de la Fase 5/6)
+ anclaje · + tope de dosis (receta × 1,0) · + despertar espontáneo (= la versión de las pruebas finales)
"""
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from mpc import bench  # noqa: E402

bench.OUT = bench.ROOT / "archivo" / "experimentos_intermedios"   # estos experimentos están archivados

A = (0.8, 1.25)
VARIANTS = [
    bench.variant("MPC final · sin anclar", "MPC final", world={"quiet_night": True}),
    bench.variant("MPC final · anclado", "MPC final", world={"quiet_night": True, "anchor": A}),
    bench.variant("MPC final · anclado + tope", "MPC final", cfg={"dose_cap_factor": 1.0},
                  world={"quiet_night": True, "anchor": A}),
    bench.variant("MPC final · anclado + tope + despertar", "MPC final", cfg={"dose_cap_factor": 1.0},
                  world={"quiet_night": True, "anchor": A, "spontaneous_wake": True}),
    bench.variant("Habitual (titulada)", world={"quiet_night": True}),
]
if __name__ == "__main__":
    for world, kw, k, exp in (("uva", {"n": 12, "poblacion": "amplia"}, 6, "revision/anclaje_uva"),
                              ("cohorte", {"n": 6, "poblacion": "amplia"}, 5, "revision/antes_despues_cohorte")):
        w = bench.get_world(world, **kw)
        bench.run_experiment(exp, world, VARIANTS, 10, seeds=bench.TUNE, subjects=[w.subjects()[k]], processes=4,
                             world_kw=kw, log=lambda m: print(m, flush=True))
