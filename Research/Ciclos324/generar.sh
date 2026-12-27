#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos168/simulador
. ./entorno.sh
cd "$cap324/../Ciclos168/reto"
. ./entorno.sh
export PYTHONPATH="$PWD:$cap324/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap324"
exec "$P" -Bu banco329.py "$@"
