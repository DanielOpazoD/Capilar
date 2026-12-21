#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
for n in 174 180 186 192 198 204 210 216;do
    export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
done
"$P" -B pruebas_cortes.py
"$P" -Bu cortes239.py "$@"
if [[ $# -eq 0 ]]; then "$P" -B resumen_cortes.py; fi
