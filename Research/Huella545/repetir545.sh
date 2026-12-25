#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
D="$W/replica"
mkdir -p "$D"
cp "$W/spatial.local" "$D/spatial.local"
PREPARE_RENDER=1 SCRIPT545=replica545.py CAP_RENDER=10 bash generar545.sh render > "$D/render.log" 2>&1
PREPARE_RENDER=1 SCRIPT545=replica545.py bash generar545.sh masks > "$D/geo.log" 2>&1 & pmask=$!
"$P" -Bu replica545.py extract > "$D/ext.log" 2>&1
"$P" -Bu replica545.py predict > "$D/pred.log" 2>&1 & ppred=$!
wait "$pmask"
"$P" -Bu replica545.py summary > "$D/summary.log" 2>&1
wait "$ppred"
echo OK
