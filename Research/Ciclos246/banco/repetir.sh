#!/bin/bash
# Requiere los comparadores históricos, sus manifiestos y el entorno de Capilar.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
"$P" -Bu auditar251.py --diseno
"$P" -B -m unittest pruebas239 pruebas245 pruebas251
bash iniciar.sh & generacion=$!
"$P" -Bu bordes.py >"$W/bordes.log" 2>&1 & seguimiento=$!
bash preparacion.sh & perfiles=$!
wait "$generacion"
wait "$seguimiento"
wait "$perfiles"
"$P" -Bu auditar251.py
"$P" -Bu escenas251.py
"$P" -Bu parejas251.py
