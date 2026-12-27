#!/bin/bash
# No volver a entrenar. Comparar contra los resultados y sellos del laboratorio.
set -eu
cd "$(dirname "$0")"
if [ -z "${PYTHON:-}" ] && [ -x "../../../work/env/bin/python" ]; then
    export PYTHON="$PWD/../../../work/env/bin/python"
fi
. ./entorno.sh
(cd "$work" && shasum -a 256 -c "$umbral45/congelado45.sha256" "$umbral45/pausa45.sha256" "$umbral45/doble45.sha256" "$umbral45/consenso45.sha256")
(cd "$tejido44" && shasum -a 256 -c codigo44.sha256)
(cd "$evidencia43" && shasum -a 256 -c codigo43.sha256)
shasum -a 256 -c codigo45.sha256 codigoB45.sha256 examenB45.sha256 codigoD45.sha256 replicaD45.sha256 codigoE45.sha256 informe45.sha256
"$p" resumen45.py
cmp datos/Resultados45.json "$work/Resultados45.json"
"$p" panel45.py
"$p" -m unittest -v pruebas45
./interfaz.sh
"$p" entrega45.py
