#!/bin/zsh
# Ejecutar desde el repositorio o desde outputs/Capilar-55 en el mismo proyecto.
set -e
inicio="$PWD"
carpeta="${0:A:h}"
if [[ ! -f "$carpeta/leer55.py" ]]; then
  carpeta="$carpeta/../../Capilar/Research/Propagacion55"
fi
if [[ ! -f "$carpeta/leer55.py" ]]; then
  echo 'No se encontró el proyecto local de Capilar. Abre el visor Explorar.html para ver las simulaciones.'
  exit 2
fi
if [[ "$1" == "--temporal" ]]; then
  if [[ $# -eq 2 && "$2" != /* ]]; then
    set -- "$1" "$inicio/$2"
  fi
elif [[ $# -eq 1 && "$1" != /* ]]; then
  set -- "$inicio/$1"
fi
cd "$carpeta"
source ./entorno.sh
exec "$PYTHON" leer55.py "$@"
