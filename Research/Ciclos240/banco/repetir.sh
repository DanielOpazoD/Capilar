#!/bin/bash
# Requiere el histórico local y los comparadores congelados del 239.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
"$P" -Bu auditar245.py --diseno
"$P" -B -m unittest pruebas239 pruebas245
bash iniciar.sh & generacion=$!
"$P" -Bu bordes.py >"$W/bordes.log" 2>&1 & seguimiento=$!
bash preparacion.sh & perfiles=$!
wait "$generacion"
wait "$seguimiento"
wait "$perfiles"
"$P" -Bu auditar245.py
"$P" -Bu escenas245.py
