#!/bin/bash
# En una copia independiente con los ciclos anteriores montados.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
"$P" -Bu auditar.py --diseno
bash iniciar.sh
PYTHONPATH="$D:$PYTHONPATH" "$P" -Bu bordes.py >"$W/bordes.log"
bash preparar.sh
"$P" -Bu prefijos.py
"$P" -Bu densidad.py
PYTHONPATH="$D/reto:$PYTHONPATH" "$P" -Bu referencia.py >"$W/ref.log"
"$P" -Bu auditar.py
"$P" -Bu prefijos203.py
"$P" -Bu familias.py
