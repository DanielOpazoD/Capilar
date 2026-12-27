#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../Ciclos366"
. ./entorno.sh
lector="$PWD/../Ciclos384:$PWD/../Ciclos378:$PYTHONPATH"
export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap366"
exec "$P" -Bu ../Ciclos390/captura391.py "$@"
