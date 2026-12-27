#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
for p in "$@"; do
  export PANEL="$p"
  mkdir -p "$B/$p"
  CAP_RENDER=7 bash generar564.sh render > "$B/$p/render.log" 2>&1
  echo "$p render"
  MASKS=4 bash generar564.sh masks > "$B/$p/masks.log" 2>&1
  echo "$p máscaras"
done
