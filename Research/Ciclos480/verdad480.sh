#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
here480="$PWD"
cd ../Ciclos366
. ./entorno.sh
lector="$here480:$PWD/../Ciclos474:$PWD/../Ciclos468:$PWD/../Ciclos462:$PWD/../Ciclos456:$PWD/../Ciclos444:$PWD/../Ciclos450:$PWD/../Ciclos438:$PWD/../Ciclos432:$PWD/../Ciclos390:$PYTHONPATH"
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$here480"
exec "$P" -Bu verdad480.py "$@"
