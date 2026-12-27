#!/bin/bash
# El entrenamiento ya se efectuó. Ejecutar con pesos locales, sin usar servicios externos.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
if [[ "${1:-}" = "--pruebas" ]]; then
    bash reproducir627.sh --pruebas
    exit
fi
if [[ -n "${1:-}" ]]; then
    echo "Uso: bash reproducir629.sh [--pruebas]" >&2
    exit 2
fi
"$P" -Bu banco629.py
series=(general629 luz629 par629 swift629 tono629)
"$P" -Bu referencia625.py "${series[@]}"
"$P" -Bu inferir625.py "${series[@]}"
"$P" -Bu evaluar629.py
"$P" -Bu seleccion629.py
"$P" -Bu estabilidad629.py 629
"$P" -Bu visor629.py --salida "$B/Capilar629.html"
"$P" -Bu estres629.py
bash reproducir629.sh --pruebas
