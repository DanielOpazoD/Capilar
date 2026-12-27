#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../Ciclos366"
. ./entorno.sh
lector="$PWD/../Ciclos390:$PYTHONPATH"
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap366"
exec "$P" -Bu ../Ciclos402/original406b.py "$@"
