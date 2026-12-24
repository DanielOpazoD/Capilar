#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../Ciclos366"
. ./entorno.sh
export PYTHONPATH="$PWD/../Ciclos414:$PWD/../Ciclos402:$PWD/../Ciclos390:$PYTHONPATH"
if [ "$1" != "render" ]; then
    cd ../Ciclos402
    . ./entorno.sh
    exec "$P" -Bu ../Ciclos420/velocidad424.py "$@"
fi
lector=$PYTHONPATH
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap366"
exec "$P" -Bu ../Ciclos420/velocidad424.py "$@"
