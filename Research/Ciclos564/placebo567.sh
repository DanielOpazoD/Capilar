#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../Ciclos366"
. ./entorno.sh
export PYTHONPATH="$PWD/../Ciclos438:$PWD/../Ciclos390:$PYTHONPATH"
lector=$PYTHONPATH
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap366"
export PYTHONPATH="$cap366/../Ciclos558:$cap366/../Ciclos552:$cap366/../Huella545:$cap366/../Ciclos540:$cap366/../Ciclos516:$PYTHONPATH";exec "$P" -Bu ../Ciclos564/placebo567.py "$@"
