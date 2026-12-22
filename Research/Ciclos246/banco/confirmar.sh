#!/bin/bash
# Requiere el historial local y haber materializado el banco 251 por separado.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
C="$W/../confirmacion"
mkdir -p "$C"
"$P" -Bu generar_extra.py >"$C/generar.log" 2>&1 & generacion=$!
"$P" -Bu bordes_extra.py >"$C/bordes.log" 2>&1 & seguimiento=$!
bash extra_lecturas.sh & perfiles=$!
wait "$generacion"
wait "$seguimiento"
wait "$perfiles"
"$P" -Bu auditar_extra.py
