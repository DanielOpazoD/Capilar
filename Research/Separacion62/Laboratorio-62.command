#!/bin/zsh
set -e
inicio="$PWD"
lector=lector62.py
if [[ "$1" == "--consenso" ]]; then
  lector=consenso62.py
  shift
fi
carpeta="${0:A:h}"
if [[ ! -f "$carpeta/lector62.py" ]]; then
  carpeta="$carpeta/../../Capilar/Research/Separacion62"
fi
if [[ ! -f "$carpeta/lector62.py" ]]; then
  echo 'Falta la carpeta de código. Extrae el ZIP completo o abre Informe.html para revisar las simulaciones.'
  exit 2
fi
if [[ $# -eq 1 && "$1" != /* ]]; then
  set -- "$inicio/$1"
fi
cd "$carpeta"
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
if [[ -z "$PYTHON" && ! -x "../../../work/env/bin/python" ]]; then
  if [[ -x "../../../.venv/bin/python" ]]; then
    export PYTHON="$PWD/../../../.venv/bin/python"
  else
    export PYTHON="$(command -v python3)"
  fi
fi
source ./entorno.sh
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  echo 'Se necesita FFmpeg con ffprobe. Consulta README.md.'
  exit 2
fi
if ! "$PYTHON" -c 'from importlib.util import find_spec
import sys
sys.exit(any(find_spec(lib) is None for lib in ("cv2","torch","scipy","numpy","sklearn")))'; then
  echo 'Faltan bibliotecas de Python. Consulta README.md para preparar el entorno.'
  exit 2
fi
echo 'Capilar 62 · Cargando el motor local. La primera apertura puede tardar un minuto.'
exec "$PYTHON" -u "$lector" "$@"
