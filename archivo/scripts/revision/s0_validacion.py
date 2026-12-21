"""S0: elegir el tope de dosis (B1) y los parámetros de «MPC noche» con días de AJUSTE (archivo/planes_y_bitacoras/pruebas_finales/PLAN.md, S0).

    QUE=tope   → mGIPsim (población amplia, personas 0–11, 6 días por tipo): MPC final sin tope y con tope. Las
                 variantes «tope» se corrieron midiendo el tope contra la política base; «receta», contra la receta
                 titulada (el código final: el tope siempre se mide contra la receta).
    QUE=noche  → cohorte (población amplia, pacientes 0–29): variantes de la noche. No se usó: la noche se elige con
                 la fase 1 (METAS.md, sección 7).
Resultados en archivo/experimentos_intermedios/s0/<que>/runs.csv.
"""
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from mpc import bench  # noqa: E402
from pruebas_finales.correr import ANCHOR, realistic, world_opts  # noqa: E402

bench.OUT = bench.ROOT / "archivo" / "experimentos_intermedios"   # estos experimentos están archivados

QUE = os.environ.get("QUE", "tope")
P = int(os.environ.get("P", "4"))


def mpc(name, preset="MPC final", cap=None, world="mgipsim", cfg=None, safety=None):
    c = {**({"dose_cap_factor": cap} if cap else {}), **(cfg or {})}
    return bench.variant(name, preset, cfg=c, safety=safety, world=world_opts(world))


if __name__ == "__main__":
    if QUE == "tope":
        kw = {"n": 12, "poblacion": "amplia"}
        variants = [mpc("MPC final · sin tope"), mpc("MPC final · tope 1,0", cap=1.0), mpc("MPC final · tope 1,25", cap=1.25),
                    mpc("MPC final · receta × 1,0", cap=1.0), mpc("MPC final · receta × 1,1", cap=1.1),
                    bench.variant("Calculadora inteligente anclada", "Calculadora inteligente", world=world_opts("mgipsim")),
                    bench.variant("Habitual (titulada)", world=world_opts("mgipsim"))]
        world, days = "mgipsim", 6
    else:
        cap = float(os.environ.get("TOPE", "1.25"))
        kw = {"n": 30, "poblacion": "amplia"}
        night = lambda name, limit, alarm, reserved=True: mpc(   # noqa: E731
            name, cap=cap, world="cohorte",
            cfg={"rescue_limit_night": limit, **({"alarm_cgm_max_night": alarm} if alarm else {})},
            safety={"max_snacks_per_day": 2, "bedtime_snack_reserved": reserved})
        variants = [mpc("MPC final", cap=cap, world="cohorte"),
                    night("noche · 0,1 rescates · alarma 75", 0.1, None),
                    night("noche · 0,1 rescates · alarma 70", 0.1, 70.0),
                    night("noche · 0,1 rescates · alarma 65", 0.1, 65.0),
                    night("noche · 0,05 rescates · alarma 70", 0.05, 70.0),
                    night("noche · 0,2 rescates · alarma 70", 0.2, 70.0),
                    night("noche · 0,1 rescates · alarma 70 · sin colación reservada", 0.1, 70.0, reserved=False),
                    *realistic("cohorte")]
        world, days = "cohorte", int(os.environ.get("DIAS", "30"))
    subjects = bench.get_world(world, **kw).subjects()
    bench.run_experiment(f"s0/{QUE}", world, variants, days, seeds=bench.TUNE, subjects=subjects, processes=P,
                         world_kw=kw, log=lambda m: print(m, flush=True))
