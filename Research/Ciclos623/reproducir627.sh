#!/bin/bash
# Repetición local con pesos guardados. No activa la nube.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
if [[ "${1:-}" = "--pruebas" ]]; then
    "$P" -B -m unittest pruebas624 pruebas_banco627 pruebas_optica627 pruebas_luz627 pruebas627
    bash ../Ciclos614/reproducir618.sh --pruebas
    exit
fi
if [[ -n "${1:-}" ]]; then
    echo "Uso: bash reproducir627.sh [--pruebas]" >&2
    exit 2
fi
"$P" -Bu banco627.py
"$P" -Bu swift627.py
series=(general627 luz627 par627 swift627 tono627)
"$P" -Bu referencia625.py "${series[@]}"
"$P" -Bu inferir625.py "${series[@]}"
"$P" -Bu evaluar627.py
"$P" -Bu seleccion627.py
"$P" -Bu estabilidad629.py 627
"$P" -Bu visor627.py --salida "$B/Capilar627.html"
"$P" -Bu optica627.py
"$P" -Bu luz627.py
"$P" -Bu componentes627.py
"$P" -Bu ejemplo628.py
"$P" -Bu visorOptico627.py --salida "$B/Capilar627-Optica.html"
bash reproducir627.sh --pruebas
