#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
here468="$PWD"
cd ../Ciclos366
. ./entorno.sh
lector="$here468:$PWD/../Ciclos462:$PWD/../Ciclos456:$PWD/../Ciclos444:$PWD/../Ciclos450:$PWD/../Ciclos438:$PWD/../Ciclos432:$PWD/../Ciclos390:$PYTHONPATH"
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$here468"
exec "$P" -Bu verdad468.py "$@"
