#!/bin/bash
# Ejecutar desde la carpeta del experimento con acceso al historial local.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
"$P" -Bu auditar263.py --diseno
(
    . ./rutas_gemelos.sh
    "$P" -B -m unittest pruebas239 pruebas245 pruebas251 pruebas257 pruebas263
)
bash iniciar.sh & generacion=$!
"$P" -Bu bordes.py >"$W/bordes.log" 2>&1 & seguimiento=$!
bash preparacion.sh & perfiles=$!
bash confirmar.sh & confirmacion=$!
wait "$generacion"
wait "$seguimiento"
wait "$perfiles"
"$P" -Bu auditar263.py
"$P" -Bu parejas263.py
wait "$confirmacion"
"$P" -Bu auditar_extra.py
"$P" -Bu escenas263.py
. ./rutas_gemelos.sh
"$P" -Bu gemelos263.py pixeles
"$P" -Bu gemelos263.py comparar
"$P" -Bu movimiento263.py
