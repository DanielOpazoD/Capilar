#!/bin/zsh
# Ejecutar desde el repositorio o desde outputs/Capilar-52 en el mismo proyecto.
set -e
inicio="$PWD"
carpeta="${0:A:h}"
if [[ ! -f "$carpeta/probar52.py" ]]; then
  carpeta="$carpeta/../../Capilar/Research/Espera52"
fi
if [[ ! -f "$carpeta/probar52.py" ]]; then
  echo 'No se encontró el proyecto local de Capilar. Abre el visor Explorar.html para ver las simulaciones.'
  exit 2
fi
if [[ $# -gt 0 && "$1" != /* ]]; then
  set -- "$inicio/$1"
fi
cd "$carpeta"
source ./entorno.sh
exec "$PYTHON" probar52.py "$@"
