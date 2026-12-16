#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
z="$1"; w="$2"; out="$3"
p="${PYTHON:-python3}"
mkdir -p "$out"
"$p" combinar27.py "$z" "$w" fit
(cd "$z" && shasum -a 256 *-27*.pt evidencia.joblib mezcla.json > congelado.sha256)
for s in examen interferencia; do "$p" combinar27.py "$z" "$w" "$s"; done
"$p" evaluar27.py "$z" "$w" "$out"
(cd "$z" && shasum -a 256 -c congelado.sha256)
