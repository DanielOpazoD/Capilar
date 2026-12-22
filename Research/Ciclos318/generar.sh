#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos168/simulador
. ./entorno.sh
cd "$cap318/../Ciclos168/reto"
. ./entorno.sh
export PYTHONPATH="$PWD:$cap318/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap318"
exec "$P" -Bu banco323.py "$@"
