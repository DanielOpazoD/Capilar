#!/bin/bash
# Reproducción con los manifiestos históricos y el manifiesto de frontera montados.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
"$P" -Bu auditar.py --diseno
bash iniciar.sh & generacion=$!
PYTHONPATH="$D:$PYTHONPATH" "$P" -Bu bordes.py >"$W/bordes.log" 2>&1 & bordes=$!
PYTHONPATH="$D/reto:$PYTHONPATH" "$P" -Bu referencia.py >"$W/ref.log" 2>&1 & referencia=$!
bash preparar.sh & perfiles=$!
bash previo.sh >"$W/previo.log" 2>&1 & previos=$!
wait "$generacion"
wait "$bordes"
wait "$referencia"
wait "$perfiles"
"$P" -Bu prefijos.py
"$P" -Bu densidad.py
"$P" -Bu prefijos233.py
"$P" -Bu referencias233.py
"$P" -Bu auditar.py
"$P" -Bu familias.py
wait "$previos"
"$P" -Bu verificar_previos.py
