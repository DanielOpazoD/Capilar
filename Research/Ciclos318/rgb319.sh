#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
cd ../Ciclos168/simulador;source ./entorno.sh
cd "$cap318/../Ciclos168/reto";source ./entorno.sh
export PYTHONPATH="$PWD:$cap318/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap318"
exec "$P" -Bu rgb319.py --exportar "$@"
