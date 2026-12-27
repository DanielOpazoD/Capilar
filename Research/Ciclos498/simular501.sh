#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../Ciclos366"
. ./entorno.sh
lector="$PWD/../Ciclos492:$PWD/../Ciclos438:$PWD/../Ciclos390:$PYTHONPATH"
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
export OPENCV_FFMPEG_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd "$cap366"
exec "$P" -Bu ../Ciclos498/contrastes501.py "$@"
