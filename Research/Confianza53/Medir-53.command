#!/bin/zsh
# Ejecutar desde el repositorio o desde outputs/Capilar-53 en el mismo proyecto.
set -e
inicio="$PWD"
carpeta="${0:A:h}"
if [[ ! -f "$carpeta/probar53.py" ]]; then
  carpeta="$carpeta/../../Capilar/Research/Confianza53"
fi
if [[ ! -f "$carpeta/probar53.py" ]]; then
  echo 'No se encontró el proyecto local de Capilar. Abre el visor Explorar.html para ver las simulaciones.'
  exit 2
fi
if [[ $# -gt 0 && "$1" != /* ]]; then
  set -- "$inicio/$1"
fi
cd "$carpeta"
source ./entorno.sh
exec "$PYTHON" probar53.py "$@"
