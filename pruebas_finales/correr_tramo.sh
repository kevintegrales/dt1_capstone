#!/usr/bin/env bash
# Corre la batería completa (prioridades A, B y C, en ese orden) de un tramo de pacientes de un mundo.
# Uso:  bash pruebas_finales/correr_tramo.sh <mundo> <desde> <hasta> [procesos]
# Ejemplo (desatendido):
#   setsid nohup bash pruebas_finales/correr_tramo.sh mgipsim 0 100 > pruebas_finales/logs/mgipsim_0-100.log 2>&1 &
set -euo pipefail
cd "$(dirname "$0")/.."
MUNDO="$1"; DESDE="$2"; HASTA="$3"; PROCESOS="${4:-$(nproc)}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
# Primero la prioridad A para todo el tramo, después B y C: si el tiempo se acaba, lo esencial ya está.
for P in A B C; do
  python pruebas_finales/correr.py --mundo "$MUNDO" --desde "$DESDE" --hasta "$HASTA" --prioridades "$P" --procesos "$PROCESOS"
done
echo "FIN TRAMO $MUNDO $DESDE-$HASTA"
