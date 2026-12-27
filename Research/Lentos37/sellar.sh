#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work"; shasum -a 256 pesos/*.pt politica.json > congelado37.sha256)
shasum -a 256 Plan.md banco37.py base37.py combinar37.py entrenar37.py pasado37.py reloj37.py inferir37.py politica37.py fijar37.py analizar37.py > "$work/codigo37.sha256"
