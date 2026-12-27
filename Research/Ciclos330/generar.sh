#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos168/simulador
. ./entorno.sh
cd "$cap330/../Ciclos168/reto"
. ./entorno.sh
export PYTHONPATH="$PWD:$cap330/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap330"
exec "$P" -Bu banco335.py "$@"
