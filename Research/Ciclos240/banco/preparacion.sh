#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
"$P" -Bu -m referencia >"$W/ref.log" 2>&1 &
pids=$!
for k in 173 deriva estres; do
    "$P" -Bu -m preparar "$k" >"$W/preparar-$k.log" 2>&1 &
    pids="$pids $!"
done
for n in 174 180 186 192 198 204 210 216; do
    export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
done
"$P" -Bu previos245.py >"$W/previo.log" 2>&1 &
pids="$pids $!"
for pid in $pids; do wait "$pid"; done
