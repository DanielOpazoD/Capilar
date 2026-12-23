#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
lector=$PYTHONPATH
cd ../Ciclos168/simulador
. ./entorno.sh
cd ../reto
. ./entorno.sh
export PYTHONPATH="$lector:$PWD:$cap336/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap360"
exec "$P" -Bu extremos364.py "$@"
