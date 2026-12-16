#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
d="${1:-$base/r31}"
mkdir -p "$d"
for s in pares31 seleccion31 mezcla31 final31 camara31 habitual31 negativos31; do
  "$p" banco31.py "$d" generar "$s" &
  video=$!
  "$p" banco31.py "$d" observar "$s" &
  obs=$!
  wait "$video" || { kill "$obs" 2>/dev/null || true; exit 1; }
  wait "$obs"
  date
done
