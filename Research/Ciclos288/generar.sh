#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos168/simulador
. ./entorno.sh
cd "$cap288/../Ciclos168/reto"
. ./entorno.sh
export PYTHONPATH="$PWD:$cap288/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap288"
exec "$P" -Bu banco293.py "$@"
