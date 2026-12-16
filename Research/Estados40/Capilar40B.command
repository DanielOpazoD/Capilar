#!/bin/bash
# Se puede ejecutar en Research/Estados40 o en outputs/Capilar-40 de este espacio de trabajo.
set -eu
folder="$(cd "$(dirname "$0")" && pwd)"
if ! test -f "$folder/analizarB40.py"; then
    folder="$(cd "$folder/../../Capilar/Research/Estados40" && pwd)"
fi
export PYTHON="${PYTHON:-$folder/../../../work/env/bin/python}"
echo "Capilar 40B · Estados · Prueba de laboratorio · Sin validación clínica"
echo "La grabación queda en este equipo. El lector puede equivocarse. No indica cuándo dejar de grabar."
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
"$p" analizarB40.py --texto "$video"
