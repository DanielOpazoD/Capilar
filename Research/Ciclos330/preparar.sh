#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
for bank in frontera; do
    (
        cd ../Ciclos282/banco
        . ./entorno.sh
        for n in 174 180 186 192 198 204 210 216; do
            export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
        done
        "$P" -Bu "$cap330/preparar335.py" perfiles "$bank"
    )
    "$P" -Bu preparar335.py matriz "$bank"
done
