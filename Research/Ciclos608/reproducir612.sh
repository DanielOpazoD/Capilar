#!/bin/bash
# Repetición local usando pesos publicados, en una copia limpia. No usa la nube.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
if [[ "${1:-}" = "--pruebas" ]]; then
    "$P" -B -m unittest pruebas_objetivo608 pruebas_red609 pruebas_reconstruir610 pruebas_evaluar612 pruebas612 pruebas612r pruebas_selector607
    exit
fi
if [[ -n "${1:-}" ]]; then
    echo "Uso: bash reproducir612.sh [--pruebas]" >&2
    exit 2
fi
"$P" -Bu generar612.py
"$P" -Bu patron608.py principal612 luces612 copias612
"$P" -Bu auditar610.py principal612 luces612 copias612 swift612
"$P" -Bu examen612.py
"$P" -Bu ejemplos612.py
"$P" -B visor612.py
"$P" -Bu resistencia612.py
"$P" -Bu confirmar612.py
"$P" -Bu replica612r.py
"$P" -B visor612r.py
bash reproducir612.sh --pruebas
