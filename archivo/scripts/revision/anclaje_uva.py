"""¿Cuánto cambia el MPC en UVA/Padova al anclar su política base a la receta titulada? (días de ajuste)."""
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from mpc import bench  # noqa: E402

bench.OUT = bench.ROOT / "archivo" / "experimentos_intermedios"   # estos experimentos están archivados

N, DIAS = int(os.environ.get("N", "12")), int(os.environ.get("DIAS", "10"))
if __name__ == "__main__":
    kw = {"n": N, "poblacion": "amplia"}
    w = {"quiet_night": True}
    variants = [bench.variant("MPC final · sin anclar", "MPC final", world=w),
                bench.variant("MPC final · anclado", "MPC final", world={**w, "anchor": (0.8, 1.25)}),
                bench.variant("Habitual (titulada)", world=w)]
    bench.run_experiment("revision/anclaje_uva", "uva", variants, DIAS, seeds=bench.TUNE,
                         subjects=bench.get_world("uva", **kw).subjects(), processes=int(os.environ.get("P", "3")),
                         world_kw=kw, log=lambda m: print(m, flush=True))
