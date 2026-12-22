#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
(
    lector_path=$PYTHONPATH
    cd ../Ciclos168/simulador
    source ./entorno.sh
    cd "$cap324/../Ciclos168/reto"
    source ./entorno.sh
    export PYTHONPATH="$lector_path:$PWD:$cap324/../Ciclos168/simulador:$PYTHONPATH"
    cd "$cap324"
    "$P" -Bu fallos329.py --generar
    "$P" -Bu extra329.py --generar
)
"$P" -Bu fallos329.py
"$P" -Bu visor329.py
"$P" -Bu confianza329.py
"$P" -Bu panel329.py
