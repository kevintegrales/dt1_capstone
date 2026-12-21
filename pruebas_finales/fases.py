"""Fases de las pruebas finales (``archivo/planes_y_bitacoras/pruebas_finales/INSTRUCCIONES.md``): qué personas corre cada una, qué falta y
dónde se guarda. Corre una fase en este computador (``--local``); en Modal se usa ``pruebas_finales/modal_app.py``,
que llama a las mismas funciones.

    python pruebas_finales/fases.py --listar                      # las fases y cuánto llevan
    python pruebas_finales/fases.py --fase 0 --local --procesos 4 # piloto en este computador
    modal run pruebas_finales/modal_app.py --fase 1               # una fase en Modal

Cada fase y mundo guarda en ``resultados/prueba_final/fase<N>/<mundo>_<desde>-<hasta>/``:
``runs.csv`` (un día por fila), ``errores.csv`` (días que fallaron), ``personas.csv`` (tiempo por persona) y
``meta.json`` (versión del código y de la batería). Si se corta, se vuelve a lanzar el mismo comando: solo corre lo
que falta. Si el código o la batería cambiaron desde que empezó la fase, se detiene (``--forzar`` para seguir).
"""

import argparse
import csv
import hashlib
import json
import multiprocessing
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

if __name__ in ("__main__", "__mp_main__"):   # un hilo por proceso (solo al correr, no al importar: pytest)
    for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ.setdefault(_v, "1")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mpc import bench  # noqa: E402
from mpc.bench import EVAL, TUNE  # noqa: E402
from pruebas_finales.correr import DAYS, battery  # noqa: E402

MUNDOS = ("cohorte", "uva", "mgipsim")
# Cada fase es un bloque nuevo de personas de la población amplia. Los bloques seguidos están equilibrados en edad
# y ejercicio (mpc/poblacion.py), así que cada fase explora todos los perfiles y las siguientes los «pulen». Las
# personas 0–29 quedan fuera de la prueba: con ellas se eligió el tope de dosis y la noche (S0, días de ajuste).
FASES = {
    "0": {"nombre": "piloto", "semillas": TUNE, "personas": (0, 3), "opcional": False,
          "para": "medir el costo real y revisar que todo corra"},
    "1": {"nombre": "exploración", "semillas": EVAL, "personas": (30, 130), "opcional": False,
          "para": "primer resultado de todas las pruebas en 100 personas por mundo"},
    "2": {"nombre": "pulido", "semillas": EVAL, "personas": (130, 330), "opcional": False,
          "para": "300 personas por mundo: el resultado principal (METAS.md)"},
    "3": {"nombre": "pulido extra 1", "semillas": EVAL, "personas": (330, 530), "opcional": True,
          "para": "500 por mundo: intervalos más angostos y subgrupos más grandes"},
    "4": {"nombre": "pulido extra 2", "semillas": EVAL, "personas": (530, 730), "opcional": True,
          "para": "700 por mundo"},
    "5": {"nombre": "pulido extra 3", "semillas": EVAL, "personas": (730, 930), "opcional": True,
          "para": "900 por mundo"},
}
PRECIO_NUCLEO_H = 0.055   # USD por núcleo·h en Modal (CPU 0,047 + 1 GiB de memoria 0,008), plan Starter


def carpeta(fase, mundo):
    a, b = FASES[fase]["personas"]
    raiz = "prueba_final_piloto" if FASES[fase]["semillas"] == TUNE else "prueba_final"
    return f"{raiz}/fase{fase}/{mundo}_{a}-{b}"


def _git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:          # noqa: BLE001 — sin git (p. ej. dentro de Modal)
        return "desconocido"


def huella_bateria(mundo):
    """Hash de las estrategias de la batería (nombres y cambios): si cambia, no se mezclan resultados."""
    items = [(tid, prio, ex, [(v.name, v.preset, v.cfg, v.safety, v.calc, v.world) for v in vs])
             for tid, prio, ex, vs in battery(mundo)]
    return hashlib.sha1(json.dumps(items, default=str).encode()).hexdigest()[:12]


def meta(fase, mundo):
    f = FASES[fase]
    return {"fase": fase, "nombre": f["nombre"], "mundo": mundo, "personas": list(f["personas"]),
            "semillas": f["semillas"], "dias": DAYS[mundo], "poblacion": "amplia", "bateria": huella_bateria(mundo),
            "commit": _git("rev-parse", "HEAD")}


def revisar_meta(fase, mundo, forzar=False):
    """Escribe meta.json la primera vez; después exige que la batería y la población sean las mismas."""
    path = bench.OUT / carpeta(fase, mundo) / "meta.json"
    now = meta(fase, mundo)
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        changed = [k for k in ("bateria", "poblacion", "dias", "semillas") if old.get(k) != now[k]]
        if old.get("commit") != now["commit"]:
            print(f"aviso: la fase empezó con el commit {old.get('commit')} y ahora es {now['commit']}", flush=True)
        if changed and not forzar:
            sys.exit(f"{path}: cambió {changed} desde que empezó la fase. No se mezclan resultados; "
                     "revisa la bitácora o usa --forzar si sabes lo que haces.")
        return old
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(now, indent=1, ensure_ascii=False), encoding="utf-8")
    return now


def hechas_por_persona(fase, mundo):
    """{paciente: {(variante, semilla)}} ya guardados en la fase."""
    out = {}
    for r in bench.load_runs(carpeta(fase, mundo)):
        out.setdefault(r["paciente"], set()).add((r["variante"], int(r["seed"])))
    return out


def pendientes(fase, mundos=MUNDOS, maximo=None):
    """Tareas (dicts para ``simular_persona``) de las personas a las que les falta algo."""
    from pruebas_finales.persona import _world, plan_persona
    f = FASES[fase]
    tareas = []
    for mundo in mundos:
        hechas = hechas_por_persona(fase, mundo)
        for k in range(*f["personas"]):
            world, _ = _world(mundo, k, "amplia", f["personas"][1])
            name = world.label(world.subjects()[k])[0]
            plan = plan_persona(mundo, k, f["semillas"], n=f["personas"][1])
            ya = hechas.get(name, set())
            if any((v.name, seed) not in ya for v, _, _, seed in plan):
                tareas.append({"mundo": mundo, "k": k, "semillas": f["semillas"], "hechas": sorted(ya)})
    return tareas[:maximo] if maximo else tareas


def _append_csv(path, rows, fields):
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerows(rows)


def guardar(fase, res):
    """Agrega al CSV de la fase lo que devolvió ``simular_persona`` (y sus errores y su tiempo)."""
    exp = carpeta(fase, res["mundo"])
    for row in res["filas"]:
        bench._append(exp, row)
    base = bench.OUT / exp
    _append_csv(base / "errores.csv", res["errores"], ["mundo", "k", "paciente", "variante", "sesion", "seed", "error"])
    if res.get("gemelo"):
        _append_csv(base / "gemelo.csv", [res["gemelo"]], ["mundo", "k", "paciente", "grupo", "edad", "peso", "tdd_kg",
                                                             "icr_gemelo_rel", "cf_gemelo_rel", "rmsd_ajuste", "error"])
    _append_csv(base / "personas.csv", [{"k": res["k"], "paciente": res["paciente"], "dias": len(res["filas"]),
                                         "errores": len(res["errores"]), "segundos": round(res["segundos"], 1),
                                         "cpu_segundos": round(res["cpu_segundos"], 1),
                                         "hora": time.strftime("%Y-%m-%d %H:%M:%S")}],
                ["k", "paciente", "dias", "errores", "segundos", "cpu_segundos", "hora"])


class Avance:
    """Muestra el avance, el tiempo estimado y el costo estimado en Modal."""

    def __init__(self, total, paralelo):
        self.total, self.paralelo, self.n, self.cpu, self.t0 = total, paralelo, 0, 0.0, time.time()

    def __call__(self, res):
        self.n += 1
        self.cpu += res["cpu_segundos"]
        h = (time.time() - self.t0) / 3600
        falta = h / self.n * (self.total - self.n)
        print(f"[{h:5.2f} h] {self.n}/{self.total} · {res['mundo']} {res['paciente']}: {len(res['filas'])} días, "
              f"{len(res['errores'])} errores, {res['segundos'] / 60:.1f} min · faltan ≈ {falta:.1f} h · "
              f"CPU {self.cpu / 3600:.1f} núcleo·h ≈ {self.cpu / 3600 * PRECIO_NUCLEO_H:.2f} USD en Modal", flush=True)


def _run(task):
    from pruebas_finales.persona import simular_persona
    return simular_persona(**task)


def listar():
    for fase, f in FASES.items():
        print(f"Fase {fase} · {f['nombre']}{' (opcional)' if f['opcional'] else ''}: personas {f['personas'][0]}–"
              f"{f['personas'][1] - 1} de cada mundo, días de {'ajuste' if f['semillas'] == TUNE else 'evaluación'}. "
              f"{f['para']}.")
        for mundo in MUNDOS:
            hechas = hechas_por_persona(fase, mundo)
            a, b = f["personas"]
            print(f"    {mundo}: {len(hechas)} de {b - a} personas con resultados → resultados/{carpeta(fase, mundo)}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fase", choices=list(FASES))
    ap.add_argument("--mundos", default=",".join(MUNDOS))
    ap.add_argument("--local", action="store_true", help="correr en este computador")
    ap.add_argument("--procesos", type=int, default=os.cpu_count())
    ap.add_argument("--maximo", type=int, default=None, help="solo las primeras N personas pendientes (prueba)")
    ap.add_argument("--forzar", action="store_true", help="seguir aunque la batería haya cambiado (no recomendado)")
    ap.add_argument("--listar", action="store_true")
    args = ap.parse_args()
    if args.listar or not args.fase:
        return listar()
    if not args.local:
        sys.exit("Para Modal: modal run pruebas_finales/modal_app.py --fase N. Para este computador: agrega --local.")
    mundos = args.mundos.split(",")
    for m in mundos:
        revisar_meta(args.fase, m, args.forzar)
    tareas = pendientes(args.fase, mundos, args.maximo)
    print(f"Fase {args.fase} ({FASES[args.fase]['nombre']}): {len(tareas)} personas pendientes en {mundos}", flush=True)
    avance = Avance(len(tareas), args.procesos)
    with ProcessPoolExecutor(args.procesos, mp_context=multiprocessing.get_context("spawn")) as pool:
        futs = [pool.submit(_run, t) for t in tareas]
        for f in as_completed(futs):
            try:
                res = f.result()
            except Exception as exc:   # noqa: BLE001
                print(f"  una persona falló entera: {exc!r} (se reintenta al relanzar)", flush=True)
                continue
            guardar(args.fase, res)
            avance(res)
    print(f"FIN FASE {args.fase}", flush=True)


if __name__ == "__main__":
    main()
