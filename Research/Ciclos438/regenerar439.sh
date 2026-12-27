#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
cap439="$PWD"
cd ../Ciclos366
. ./entorno.sh
lector="$PWD/../Ciclos390:$PWD/../Ciclos432:$cap439:$PYTHONPATH"
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap439"
exec "$P" -Bu regenerar439.py "$@"
