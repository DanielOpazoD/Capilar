#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
lector_path=$PYTHONPATH
cd ../Ciclos168/simulador;source ./entorno.sh
cd "$cap318/../Ciclos168/reto";source ./entorno.sh
export PYTHONPATH="$lector_path:$PWD:$cap318/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap318"
exec "$P" -Bu pilotoRGB.py --exportar "$@"
