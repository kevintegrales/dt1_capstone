"""Pruebas finales: corre la batería de pruebas en un tramo de pacientes de un mundo
(metas y reglas: ``pruebas_finales/METAS.md``; fases: ``pruebas_finales/fases.py``).

Todas las estrategias de la batería viven los mismos días; un día de una estrategia se simula una sola vez aunque
sirva a varias pruebas (T1 a T10 son agrupaciones para el análisis). Los resultados quedan en

    resultados/prueba_final/<mundo>_<desde>-<hasta>/runs.csv

y se reanudan si la corrida se corta. Primero se corre toda la prioridad A del tramo, después la B y al final la C.

Uso:
    python pruebas_finales/correr.py --mundo mgipsim --desde 0 --hasta 100            # A, B y C
    python pruebas_finales/correr.py --mundo uva --desde 0 --hasta 5 --prioridades A --semillas ajuste   # piloto
    python pruebas_finales/correr.py --listar --mundo cohorte                         # solo muestra la batería
"""

import argparse
import os

if __name__ in ("__main__", "__mp_main__"):   # un hilo por proceso (solo al correr, no al importar: pytest)
    for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ.setdefault(_v, "1")
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from mpc.bench import EVAL, TUNE, variant  # noqa: E402

SMALL_TESTS = ("T7", "T12")          # sensibilidad de parámetros ya elegidos: solo en pocas personas
SMALL_EVERY = 5                      # sensibilidad (T7, T12): personas con k % 5 == 0 (20 %, en cualquier fase)
EXERCISE_WORLDS = ("cohorte", "mgipsim")
EXERCISE_DAYS = ("aerobic_low", "aerobic_high", "intervals", "strength")
ANCHOR = (0.8, 1.25)                 # paso 2: ICR y CF dentro de × [0,8; 1,25] de la terapia titulada
DAYS = {"cohorte": 30, "uva": 30, "mgipsim": 6}   # 30 días por persona (METAS.md); mgipsim: 6 por tipo (×5)
SMART = "Calculadora inteligente"
IRREGULAR = {"meals": {"skip": 0.12, "shift_sd": 40.0}}          # como archivo/scripts/fase3.py
WORSE_SENSOR = {"tau_s": 20.0, "sensor": {"noise_scale": 1.75}}  # «sensor_peor» de archivo/scripts/fase3.py


DOSE_CAP = 1.0                       # B1: el MPC nunca pone más insulina que la receta titulada (METAS.md)
REALISTIC = "sin alarmas de noche"   # calculadoras «realistas»: nadie despierta a la persona (sí el despertar espontáneo)
# Candidatos de la noche (T11): tope de rescates esperados al dormir y umbral de la alarma nocturna; todos con la
# colación reservada para dormir (preset «MPC noche»). La fase 1 elige uno (METAS.md, sección 7).
NIGHT_CANDIDATES = (("0,1 rescates · alarma 75", {"rescue_limit_night": 0.1, "alarm_cgm_max_night": 75.0}),
                    ("0,1 rescates · alarma 70", {"rescue_limit_night": 0.1, "alarm_cgm_max_night": 70.0}),
                    ("0,1 rescates · alarma 65", {"rescue_limit_night": 0.1, "alarm_cgm_max_night": 65.0}),
                    ("0,05 rescates · alarma 70", {"rescue_limit_night": 0.05, "alarm_cgm_max_night": 70.0}))
BEDTIME_LATE = {"bedtime_tod": 1410.0}                    # T12: dormir 23:30 (en vez de 22:30)
BEDTIME_LATE_CFG = {"bedtime_tod": 1410.0, "wake_tod": 450.0}   # …y despertar 7:30 en el MPC


def world_opts(world, **extra):
    """Opciones de todas las estrategias: noche tranquila, despertar espontáneo con hipoglucemia severa y anclaje a la
    receta titulada (en todos los mundos: el MPC no sabe qué modelo es la persona)."""
    return {"quiet_night": True, "spontaneous_wake": True, "anchor": ANCHOR, **extra}


def main_mpc(mundo, name="MPC final", preset="MPC final", world=None, cfg=None, **kw):
    """Un MPC de la batería: anclado y con el tope de dosis relativo a su política base (B1)."""
    return variant(name, preset, world=world_opts(mundo, **(world or {})),
                   cfg={"dose_cap_factor": DOSE_CAP, **(cfg or {})}, **kw)


def calc(mundo, preset=SMART, suffix="", **world_extra):
    """La calculadora de referencia, anclada a la receta titulada."""
    return variant(f"{preset} anclada{suffix}", preset, world=world_opts(mundo, **world_extra))


def base_policy(mundo):
    """La política base del MPC final (anclada), sola: E3 de METAS.md."""
    return variant("Política base del MPC (anclada)", "Política base del MPC", world=world_opts(mundo))


def realistic(mundo):
    """Las calculadoras sin alarmas de noche: la habitual, la inteligente anclada y las reglas 500/1800."""
    return [variant(f"Habitual (titulada) · {REALISTIC}", "Habitual (titulada)",
                    world=world_opts(mundo, night_alarms=False)),
            calc(mundo, suffix=f" · {REALISTIC}", night_alarms=False),
            variant(f"Reglas 500/1800 · {REALISTIC}", "Reglas 500/1800", world=world_opts(mundo, night_alarms=False))]


def battery(world):
    """[(prueba, prioridad, solo días con ejercicio, [variantes])]. Nombres únicos y estables entre mundos."""
    tests = []
    # T1 · base: todas las calculadoras (sin anclar, como se usan hoy), la inteligente anclada, las realistas (sin
    # alarmas de noche: la ★ realista de METAS.md) y el MPC final
    t1 = [variant(v.name, v.preset, world={k: x for k, x in world_opts(world).items() if k != "anchor"})
          for v in bench.calculator_variants(world)]
    t1 += [calc(world), base_policy(world)] + realistic(world) + [main_mpc(world)]
    tests.append(("T1", "A", False, t1))
    tests.append(("T2", "A", False, [main_mpc(world, "MPC mejor", "MPC mejor")]))
    tests.append(("T3", "A", False, [main_mpc(world, "MPC final · ≤ 0,1 rescates nocturnos", "MPC final",
                                              cfg={"rescue_limit_night": 0.1})]))
    if world in EXERCISE_WORLDS:
        t4 = []
        # escala de anticipación del anuncio; «al inicio del día» (6:00, o días antes) es el de T1
        for label, lead in (("180 min antes", 180), ("90 min antes", 90), ("45 min antes", 45),
                            ("sin anunciar", "nunca")):
            t4.append(main_mpc(world, f"MPC final · ejercicio {label}", "MPC final", world={"session_lead": lead}))
            t4.append(calc(world, suffix=f" · ejercicio {label}", session_lead=lead))
        tests.append(("T4", "A", True, t4))
        tests.append(("T5", "B", True, [main_mpc(world, "MPC final · ejercicio solo hora y tipo", "MPC final",
                                                 world={"session_info": "hora_tipo"})]))
        t6 = []
        for label, dev in (("no ocurre", "no_ocurre"), ("se atrasa", "se_atrasa")):
            t6.append(main_mpc(world, f"MPC final · sesión {label}", "MPC final", world={"deviation": dev}))
            t6.append(calc(world, suffix=f" · sesión {label}", deviation=dev))
        tests.append(("T6", "B", True, t6))
    # T7 · sensibilidad del límite por decisión: solo en las personas con k % 5 == 0 (como T12)
    tests.append(("T7", "B", False, [main_mpc(world, f"MPC final · TBR ≤ {x} %", "MPC final", cfg={"tbr70_max": x / 100})
                                     for x in (6, 8)]))
    if world != "mgipsim":
        tests.append(("T8", "B", False, [main_mpc(world, "MPC final · comidas irregulares", "MPC final", world=IRREGULAR),
                                         calc(world, suffix=" · comidas irregulares", **IRREGULAR)]))
    if world == "cohorte":
        tests.append(("T9", "C", False, [main_mpc(world, "MPC final · sensor peor", "MPC final", world=WORSE_SENSOR),
                                         calc(world, suffix=" · sensor peor", **WORSE_SENSOR)]))
    # T11 · la noche: candidatos de MPC noche contra las calculadoras realistas de T1 (que ya dan colación al dormir
    # bajo 120). La fase 1 elige uno con la regla de METAS.md (sección 7) y la fase 2 lo evalúa.
    tests.append(("T11", "A", False, [main_mpc(world, f"MPC noche · {label}", "MPC noche", cfg=c)
                                      for label, c in NIGHT_CANDIDATES]))
    # T12 · personalización (sensibilidad, k % 5 == 0): de a un parámetro, sobre MPC noche (con sus valores por defecto,
    # 0,1 rescates y alarma 70: el valor de fábrica de los sensores) y sobre la calculadora realista
    night = lambda label, **kw: main_mpc(world, f"MPC noche · {label}", "MPC noche", **kw)   # noqa: E731
    real = lambda label, **kw: calc(world, suffix=f" · {REALISTIC} · {label}", night_alarms=False, **kw)  # noqa: E731
    t12 = [night("≤ 1 rescate", cfg={"rescue_budget": 1.0}), night("≤ 2 rescates", cfg={"rescue_budget": 2.0}),
           night("1 colación", safety={"max_snacks_per_day": 1}), night("3 colaciones", safety={"max_snacks_per_day": 3}),
           night("4 comidas", world={"meals4": True}),
           night("dormir 23:30", world=BEDTIME_LATE, cfg=BEDTIME_LATE_CFG),
           real("colación al dormir bajo 100", calc={"bedtime_threshold": 100.0}),
           real("colación al dormir bajo 130", calc={"bedtime_threshold": 130.0}),
           real("4 comidas", meals4=True), real("dormir 23:30", **BEDTIME_LATE)]
    tests.append(("T12", "B", False, t12))
    return tests


def world_kw(world, desde, hasta, poblacion="amplia"):
    """Opciones del mundo para un tramo. ``poblacion``: "amplia" (pruebas finales, mpc/poblacion.py) u "original"."""
    if world not in ("cohorte", "uva", "mgipsim"):
        raise ValueError(world)
    kw = {"n": hasta, "poblacion": poblacion}
    if world == "cohorte":
        kw["calib_file"] = f"prueba_final/calibracion_cohorte_{poblacion}_{desde}-{hasta}.json"
    return kw


def is_small(k):
    """¿La persona ``k`` corre las pruebas de sensibilidad (T7, T12)?"""
    return k % SMALL_EVERY == 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mundo", choices=("cohorte", "uva", "mgipsim"), required=True)
    ap.add_argument("--desde", type=int, default=0, help="primer paciente del tramo (incluido)")
    ap.add_argument("--hasta", type=int, default=100, help="último paciente del tramo (excluido)")
    ap.add_argument("--prioridades", default="ABC", help="qué prioridades correr, en orden (p. ej. A o AB)")
    ap.add_argument("--pruebas", default=None, help="solo estas pruebas, p. ej. T1,T3")
    ap.add_argument("--dias", type=int, default=None, help=f"días por paciente (por defecto {DAYS})")
    ap.add_argument("--semillas", choices=[TUNE, EVAL], default=EVAL)
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--experimento", default=None, help="por defecto prueba_final/<mundo>_<desde>-<hasta>")
    ap.add_argument("--poblacion", choices=("amplia", "original"), default="amplia",
                    help="amplia: la de las pruebas finales (mpc/poblacion.py); original: la de las fases anteriores")
    ap.add_argument("--listar", action="store_true", help="solo mostrar la batería")
    args = ap.parse_args()

    tests = battery(args.mundo)
    if args.pruebas:
        keep = set(args.pruebas.split(","))
        tests = [t for t in tests if t[0] in keep]
    if args.listar:
        for tid, prio, ex, vs in tests:
            print(f"{tid} [{prio}]{' (solo días con ejercicio)' if ex else ''}")
            for v in vs:
                print(f"    {v.name}")
        return

    experiment = args.experimento or f"prueba_final/{args.mundo}_{args.desde}-{args.hasta}"
    if args.semillas == TUNE and args.experimento is None:
        experiment = f"prueba_final_piloto/{args.mundo}_{args.desde}-{args.hasta}"
    kw = world_kw(args.mundo, args.desde, args.hasta, args.poblacion)
    subjects = bench.get_world(args.mundo, **kw).subjects()[args.desde:args.hasta]
    n_days = args.dias or DAYS[args.mundo]
    t0 = time.time()
    print(f"{experiment}: {len(subjects)} pacientes, {n_days} días, prioridades {args.prioridades}", flush=True)
    for prio in args.prioridades:
        for exercise_only in (False, True):
            for small in (False, True):
                variants = [v for tid, p, ex, vs in tests if p == prio and ex == exercise_only
                            and (tid in SMALL_TESTS) == small for v in vs]
                if not variants:
                    continue
                subj = [s for i, s in enumerate(subjects, start=args.desde) if is_small(i)] if small else subjects
                print(f"== prioridad {prio}{' · días con ejercicio' if exercise_only else ''}"
                      f"{f' · sensibilidad en {len(subj)} personas' if small else ''}: {len(variants)} estrategias",
                      flush=True)
                bench.run_experiment(experiment, args.mundo, variants, n_days, seeds=args.semillas, subjects=subj,
                                     sessions=EXERCISE_DAYS if exercise_only else None, processes=args.procesos,
                                     world_kw=kw, log=lambda m: print(m, flush=True))
    print(f"FIN en {(time.time() - t0) / 3600:.2f} h", flush=True)


if __name__ == "__main__":
    main()
