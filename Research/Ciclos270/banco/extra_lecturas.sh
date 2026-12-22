#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
C="$W/../confirmacion"
PYTHONPATH="$D/reto:$PYTHONPATH" "$P" -Bu referencia_extra.py >"$C/ref.log" 2>&1 &
ref_pid=$!
for n in 174 180 186 192 198 204 210 216;do
    export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
done
"$P" -Bu preparar_extra.py > "$C/perfiles.log" 2>&1
wait "$ref_pid"
