#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
case "$1" in
    generar)
        lector_path=$PYTHONPATH
        cd ../Ciclos168/simulador
        source ./entorno.sh
        cd "$cap324/../Ciclos168/reto"
        source ./entorno.sh
        export PYTHONPATH="$lector_path:$PWD:$cap324/../Ciclos168/simulador:$PYTHONPATH"
        cd "$cap324"
        exec "$P" -Bu codec324.py "${@:2}"
        ;;
    perfiles)
        cd ../Ciclos282/banco
        . ./entorno.sh
        for n in 174 180 186 192 198 204 210 216; do
            export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
        done
        exec "$P" -Bu "$cap324/codecPerfiles.py"
        ;;
    matriz) exec "$P" -Bu codecMatriz.py ;;
    *) echo "Uso: bash codec324.sh generar|perfiles|matriz"; exit 2 ;;
esac
