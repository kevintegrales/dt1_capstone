"""Una persona completa de las pruebas finales: preparación, calibraciones y todos sus días con todas las estrategias.

Es la unidad de trabajo de ``pruebas_finales/fases.py`` (en este computador) y de ``pruebas_finales/modal_app.py``
(en Modal). No escribe nada en ``docs/``: devuelve las filas y el que la llama las guarda.

    >>> from pruebas_finales.persona import plan_persona, simular_persona
    >>> len(plan_persona("uva", 30, "evaluacion"))          # días × estrategias que le tocan
    >>> res = simular_persona("uva", 30, "evaluacion")      # {"filas": [...], "errores": [...], ...}
"""

import os
import sys
import time
from pathlib import Path

if __name__ in ("__main__", "__mp_main__"):   # un hilo por proceso (solo al correr, no al importar: pytest)
    for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ.setdefault(_v, "1")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from pruebas_finales.correr import DAYS, EXERCISE_DAYS, SMALL_TESTS, battery, is_small, world_kw  # noqa: E402


def _world(mundo, k, poblacion, n=None):
    """El mundo con al menos ``k + 1`` personas (``n``: cuántas, para reutilizar el mismo al revisar una fase)."""
    kw = world_kw(mundo, 0, max(k + 1, n or 0), poblacion)
    return bench.get_world(mundo, **kw), kw


def plan_persona(mundo, k, semillas, dias=None, prioridades="ABC", poblacion="amplia", n=None):
    """[(variante, sesión, día, semilla)] que le tocan a la persona ``k``: todas las pruebas de esas prioridades,
    las de ejercicio solo en sus días con ejercicio y las de sensibilidad solo si ``k % 5 == 0``."""
    world, _ = _world(mundo, k, poblacion, n)
    subject = world.subjects()[k]
    days = world.days(subject, dias or DAYS[mundo], semillas)
    out, seen = [], set()
    for tid, prio, exercise_only, variants in battery(mundo):
        if prio not in prioridades or (tid in SMALL_TESTS and not is_small(k)):
            continue
        for session, day, seed in days:
            if exercise_only and session not in EXERCISE_DAYS:
                continue
            for v in variants:
                if (v.name, seed) not in seen:
                    seen.add((v.name, seed))
                    out.append((v, session, day, seed))
    return out


def simular_persona(mundo, k, semillas, dias=None, prioridades="ABC", poblacion="amplia", hechas=()):
    """Simula lo que le falta a la persona ``k``. ``hechas``: pares (variante, semilla) ya guardados.

    Devuelve ``{"mundo", "k", "paciente", "filas", "errores", "segundos", "cpu_segundos"}``. Un día que falla no
    detiene a la persona: queda en ``errores`` con su excepción."""
    t0, c0 = time.time(), time.process_time()
    done = {(str(v), int(s)) for v, s in hechas}
    tareas = [t for t in plan_persona(mundo, k, semillas, dias, prioridades, poblacion) if (t[0].name, t[3]) not in done]
    world, kw = _world(mundo, k, poblacion)
    subject = world.subjects()[k]
    name = world.label(subject)[0]
    errores = []
    if tareas:
        if hasattr(world, "prep"):              # otro modelo: titulación, historial y gemelo
            world.prep(subject)
        for v in {t[0] for t in tareas}:        # calculadoras de la persona (en memoria; no se escribe el archivo)
            if not world.has_calc(subject, v):
                value = world.calibrate(subject, v)
                if isinstance(world, bench.DeichmannWorld):
                    world.calib[world.calc_key(subject, v)] = value
        if isinstance(world, bench.CohortWorld) and world.poblacion == "amplia":
            world.habitual(subject)              # receta titulada (anclaje), antes de copiar las calibraciones
    calib = dict(world.calib) if isinstance(world, bench.DeichmannWorld) else None
    gemelo = calidad_gemelo(world, subject, name, mundo, k) if tareas else None
    filas = []
    for v, session, day, seed in tareas:
        try:
            filas.append(bench._day_task((mundo, kw, subject, v, session, day, semillas, seed, calib)))
        except Exception as exc:                # noqa: BLE001 — se informa y se sigue
            errores.append({"mundo": mundo, "k": k, "paciente": name, "variante": v.name, "sesion": session,
                            "seed": seed, "error": repr(exc)[:500]})
    return {"mundo": mundo, "k": k, "paciente": name, "filas": filas, "errores": errores, "gemelo": gemelo,
            "segundos": time.time() - t0, "cpu_segundos": time.process_time() - c0}


def calidad_gemelo(world, subject, name, mundo, k):
    """R2 (PLAN.md): qué tan bien imita el gemelo a la persona, para cruzarlo con la ganancia del MPC.

    ICR y CF de la calculadora calibrada en el gemelo, divididos por los de la receta titulada (que se probó en la
    persona): cerca de 1, el gemelo «entiende» la insulina de la persona; muy bajo (como 0,2 en mGIPsim 1), el
    gemelo cree que la insulina es débil y pediría dosis enormes (B1). En los otros mundos, además, el error del
    ajuste a los 28 días de historial."""
    from mpc.poblacion import describe
    try:
        if isinstance(world, bench.ExternalWorld):
            prep = world.prep(subject)
            twin, hab, rmsd = prep.twin.calc, prep.habitual, prep.fit.get("rmsd")
            cov = describe(prep.person)
        else:
            from mpc.calibration import calibrate_calculator
            from mpc.config import SafetyConfig
            key = f"{subject}|calibrada"
            if key not in world.calib:
                c, _ = calibrate_calculator(world.patients[subject], safety=SafetyConfig())
                world.calib[key] = {"icr": c.icr, "cf": c.cf}
            twin, hab, rmsd = type("C", (), world.calib[key])(), world.habitual(subject), None
            cov = describe(world.patients[subject])
        return {"mundo": mundo, "k": k, "paciente": name, "grupo": cov["grupo"], "edad": cov["edad"],
                "peso": cov["peso"], "tdd_kg": round(cov["tdd_kg_efectiva"], 3),
                "icr_gemelo_rel": round(twin.icr / hab.icr, 3), "cf_gemelo_rel": round(twin.cf / hab.cf, 3),
                "rmsd_ajuste": None if rmsd is None else round(float(rmsd), 2)}
    except Exception as exc:              # noqa: BLE001 — una métrica de diagnóstico no detiene a la persona
        return {"mundo": mundo, "k": k, "paciente": name, "error": repr(exc)[:200]}
