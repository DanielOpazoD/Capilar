#!/bin/bash
# Se puede ejecutar en Research/Prolongado38 o en outputs/Capilar-38 de este espacio de trabajo.
set -eu
folder="$(cd "$(dirname "$0")" && pwd)"
if ! test -f "$folder/analizar38.py"; then
    folder="$(cd "$folder/../../Capilar/Research/Prolongado38" && pwd)"
fi
export PYTHON="${PYTHON:-$folder/../../../work/env/bin/python}"
echo "Capilar 38 · Confirmación adicional · Experimento local sin validación clínica"
echo "La grabación queda en este equipo. El lector puede abstenerse o equivocarse."
if test "$#" -eq 0; then
    video="$(osascript -e 'POSIX path of (choose file with prompt "Selecciona una grabación del pulpejo para la prueba local")')" || exit 0
else
    case "$1" in
        /*) video="$1" ;;
        *)  video="$PWD/$1" ;;
    esac
fi
cd "$folder"
. ./entorno.sh
"$p" probar38.py "$video"
