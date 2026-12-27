#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
for bank in examen frontera; do
    (
        cd ../Ciclos282/banco
        . ./entorno.sh
        for n in 174 180 186 192 198 204 210 216; do
            export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
        done
        "$P" -Bu "$cap324/preparar329.py" perfiles "$bank"
    )
    "$P" -Bu preparar329.py matriz "$bank"
done
