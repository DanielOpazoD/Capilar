#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos282/banco
. ./entorno.sh
for n in 174 180 186 192 198 204 210 216; do
    export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
done
exec "$P" -Bu "$cap336/perfiles339.py"
