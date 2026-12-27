#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos168/simulador
. ./entorno.sh
cd "$cap312/../Ciclos168/reto"
. ./entorno.sh
export PYTHONPATH="$PWD:$cap312/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap312"
exec "$P" -Bu banco317.py "$@"
