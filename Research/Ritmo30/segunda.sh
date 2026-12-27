#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
b="${1:-$base/r30b}"
a="${2:-$base/r30}"
mkdir -p "$b"
"$p" contraste30.py "$b" plan
prev=""
for s in mezcla30 habitual30 final30 camara30 negativos30; do
  "$p" contraste30.py "$b" crear "$s" &
  gen=$!
  "$p" contraste30.py "$b" observar "$s" &
  obs=$!
  wait "$gen" || { kill "$obs" 2>/dev/null || true; exit 1; }
  wait "$obs"
  if [[ -n "$prev" ]]; then wait "$prev"; fi
  "$p" contraste30.py "$b" leer "$s" > "$b/$s.log" 2>&1 &
  prev=$!
  date
done
"$p" contraste30.py "$b" verificar "$a"
wait "$prev"
