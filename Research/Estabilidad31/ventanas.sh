#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
d="${1:-$base/r31}"
for s in entrenaL calibraL examenL; do
  "$p" prolongar31.py "$d" crear "$s" &
  video=$!
  "$p" prolongar31.py "$d" leer "$s" &
  obs=$!
  wait "$video" || { kill "$obs" 2>/dev/null || true; exit 1; }
  wait "$obs"
  echo "$s terminado"
  date
done
