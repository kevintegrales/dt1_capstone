"""Corre una fase de las pruebas finales en Modal (https://modal.com): una persona por contenedor, muchas a la vez.

Instrucciones completas: ``archivo/planes_y_bitacoras/pruebas_finales/INSTRUCCIONES.md``. En corto:

    pip install modal && modal token new                  # una vez (abre el navegador para entrar a la cuenta)
    modal run pruebas_finales/modal_app.py --fase 0       # piloto: 3 personas por mundo, días de ajuste
    modal run pruebas_finales/modal_app.py --fase 1       # exploración
    modal run pruebas_finales/modal_app.py --fase 2       # pulido
    modal run pruebas_finales/modal_app.py --fase 3 --limite-usd 15   # opcionales, mientras alcance

Los resultados quedan en este computador, en ``resultados/prueba_final/fase<N>/`` (igual que con
``pruebas_finales/fases.py --local``). Si se corta, se vuelve a lanzar el mismo comando: solo corre lo que falta.
El código que corre en Modal es el de esta carpeta tal como está ahora (no se descarga de GitHub): no lo cambies a
mitad de una fase.
"""

import os
import sys
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "/root/dt1"
THREADS = {v: "1" for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS")}

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("numpy>=1.26", "scipy>=1.11", "pandas>=2.0", "numba>=0.59")
    .env({**THREADS, "NUMBA_CACHE_DIR": "/tmp/numba_cache", "PYTHONPATH": REMOTE})
    .add_local_dir(ROOT, remote_path=REMOTE,
                   ignore=[".git", "**/.git", "datos_locales", "**/__pycache__", "**/*.pdf", "docs", "informe", "archivo",
                           "resultados/prueba_final", "resultados/prueba_final_piloto", "secrets", ".env", "**/.env",
                           "modelos_rl", "resultados/rl", "plataforma", ".venv"])
)
app = modal.App("dt1-pruebas-finales", image=image)


@app.function(cpu=1.0, memory=1536, timeout=6 * 3600, retries=2, max_containers=100)
def simular(tarea):
    """Una persona completa (``pruebas_finales/persona.py``) en un contenedor de 1 núcleo."""
    os.chdir(REMOTE)
    if REMOTE not in sys.path:
        sys.path.insert(0, REMOTE)
    from pruebas_finales.persona import simular_persona
    return simular_persona(**tarea)


@app.local_entrypoint()
def main(fase: str, mundos: str = "cohorte,uva,mgipsim", maximo: int = 0, limite_usd: float = 25.0,
         lote: int = 100, forzar: bool = False):
    """``--limite-usd``: no lanza más personas cuando el costo estimado de esta corrida llega a ese valor."""
    sys.path.insert(0, str(ROOT))
    from pruebas_finales import fases
    lista = mundos.split(",")
    for m in lista:
        fases.revisar_meta(fase, m, forzar)
    tareas = fases.pendientes(fase, lista, maximo or None)
    print(f"Fase {fase} ({fases.FASES[fase]['nombre']}): {len(tareas)} personas pendientes en {lista}. "
          f"Tope de gasto de esta corrida ≈ {limite_usd} USD.", flush=True)
    avance = fases.Avance(len(tareas), 100)
    gastado = 0.0
    for i in range(0, len(tareas), lote):
        if gastado >= limite_usd:
            print(f"Se alcanzó el tope de {limite_usd} USD (≈ {gastado:.2f}). Quedan {len(tareas) - i} personas: "
                  "vuelve a lanzar el mismo comando para seguir.", flush=True)
            break
        for res in simular.map(tareas[i:i + lote], return_exceptions=True, order_outputs=False):
            if isinstance(res, BaseException):
                print(f"  una persona falló entera: {res!r} (se reintenta al relanzar)", flush=True)
                continue
            fases.guardar(fase, res)
            avance(res)
            # costo: CPU usada × precio, más un 25 % por arranque de contenedores y tiempo sin CPU
            gastado = 1.25 * avance.cpu / 3600 * fases.PRECIO_NUCLEO_H
    print(f"FIN FASE {fase} · costo estimado ≈ {gastado:.2f} USD (el real está en modal.com → Usage)", flush=True)
