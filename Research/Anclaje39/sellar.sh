#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work"; shasum -a 256 arboles.npz politica.json > congelado39.sha256)
shasum -a 256 Plan.md prefijos39.py extraer39.py banco39.py observar39.py senales39.py modelo39.py entrenar39.py evidencia39.py historico39.py intermedio39.py politica39.py familias39.py fijar39.py comparador39.py > "$work/codigo39.sha256"
