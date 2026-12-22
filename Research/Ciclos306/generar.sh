#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos168/simulador
. ./entorno.sh
cd "$cap306/../Ciclos168/reto"
. ./entorno.sh
export PYTHONPATH="$PWD:$cap306/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap306"
exec "$P" -Bu banco311.py "$@"
