#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
for GROUP550 in examen replica; do
export GROUP550
D="$Z/$GROUP550"
mkdir -p "$D"
cp "$W/spatial.local" "$D/spatial.local"
PREPARE_RENDER=1 CAP_RENDER=10 bash generar550.sh render > "$D/render.log" 2>&1
PREPARE_RENDER=1 bash generar550.sh masks > "$D/geo.log" 2>&1 & pmask=$!
"$P" -Bu banco550.py extract > "$D/ext.log" 2>&1
"$P" -Bu banco550.py predict > "$D/pred.log" 2>&1 & ppred=$!
wait "$pmask"
"$P" -Bu banco550.py summary > "$D/summary.log" 2>&1
wait "$ppred"
echo OK $GROUP550
done
