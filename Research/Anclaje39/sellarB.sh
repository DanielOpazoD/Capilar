#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work"; shasum -a 256 sesgo.json > sesgoB39.sha256)
shasum -a 256 PlanB.md replica39.py medirB39.py escalasB39.py politicaB39.py calibrarB39.py desarrolloB39.py evaluarB39.py evaluar39.py analizarB39.py > "$work/codigoB39.sha256"
