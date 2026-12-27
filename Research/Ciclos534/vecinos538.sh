#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../Ciclos366"
. ./entorno.sh
export PYTHONPATH="$PWD/../Ciclos438:$PWD/../Ciclos390:$PYTHONPATH"
if [ "$1" != "render" ]; then
    # Un hilo por decodificador para no multiplicarlo por el número de procesos.
    export OPENCV_FFMPEG_THREADS=1
    export PYTHONPATH="$cap366/../Ciclos516:$PYTHONPATH";exec "$P" -Bu ../Ciclos534/vecinos538.py "$@"
fi
lector=$PYTHONPATH
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap366"
export PYTHONPATH="$cap366/../Ciclos516:$PYTHONPATH";exec "$P" -Bu ../Ciclos534/vecinos538.py "$@"
