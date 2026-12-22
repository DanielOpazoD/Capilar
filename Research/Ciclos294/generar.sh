#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos168/simulador
. ./entorno.sh
cd "$cap294/../Ciclos168/reto"
. ./entorno.sh
export PYTHONPATH="$PWD:$cap294/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap294"
exec "$P" -Bu banco299.py "$@"
