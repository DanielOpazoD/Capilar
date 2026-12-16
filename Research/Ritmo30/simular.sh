#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
b="${1:-$base/r30}"
mkdir -p "$b"
b="$(cd "$b" && pwd)"
"$p" identidad30.py "$b" plan
for s in forma30 elige30 cal30 mezcla30 habitual30 final30 camara30 negativos30; do
  "$p" banco30.py "$b" "$s" &
  video=$!
  "$p" observar30.py "$b" seguir "$s" &
  obs=$!
  wait "$video" || { kill "$obs" 2>/dev/null || true; exit 1; }
  wait "$obs"
  date
done
"$p" identidad30.py "$b"
