#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work"; shasum -a 256 pesos/*.pt politica.json > congelado38.sha256)
shasum -a 256 Plan.md observar38.py banco38.py comparador38.py datos38.py entrenar38.py fase38.py fraccion38.py inferir38.py lecturas38.py politica38.py fijar38.py analizar38.py > "$work/codigo38.sha256"
