#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
case "$1" in
    generar)
        lector_path=$PYTHONPATH
        cd ../Ciclos168/simulador
        source ./entorno.sh
        cd "$cap330/../Ciclos168/reto"
        source ./entorno.sh
        export PYTHONPATH="$lector_path:$PWD:$cap330/../Ciclos168/simulador:$PYTHONPATH"
        cd "$cap330"
        exec "$P" -Bu codec330.py "${@:2}"
        ;;
    perfiles)
        cd ../Ciclos282/banco
        . ./entorno.sh
        for n in 174 180 186 192 198 204 210 216; do
            export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
        done
        exec "$P" -Bu "$cap330/codec330Perfiles.py"
        ;;
    matriz) exec "$P" -Bu codec330Matriz.py ;;
    *) echo "Uso: bash codec330.sh generar|perfiles|matriz"; exit 2 ;;
esac
