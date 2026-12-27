#!/bin/bash
# Ejecutar en el historial de Git del proyecto, con un directorio nuevo para las salidas.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
python=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
mkdir "${1:?Indica una carpeta de salida nueva}"
cd "$1"
export THREADS="${THREADS:-5}" CAPILAR_AUDIT=1
unset SUBSET EXPORT CAPILAR_REFERENCE_215
for rev in antes final; do
  if [[ "$rev" == antes ]]; then
    commit=94be6d8e5c4463eaa547c0abd09f5b0179a6667d
  else
    commit=7ee0a213e21f01b4b4e4b6c5893cc3ff869b8d7e
  fi
  mkdir -p "src/$rev" "$rev"
  git -C "$root" archive "$commit" | tar -xf - -C "src/$rev"
  bash "src/$rev/bench21.sh"
done
for group in ensayo prueba; do
  "$python" "$PWD/src/final/Research/Cobertura/generar.py" "$group"
done
for rev in antes final; do
  BENCH="$PWD/src/$rev/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/$rev" \
    "$python" "$PWD/src/final/Research/Pulp/runner.py" ensayo prueba
done
"$python" "$root/Research/Cobertura/evaluar.py" "$PWD"
if [[ "${2:-}" == --historico ]]; then
  mkdir previo
  for group in detalle pareado prueba; do
    (cd previo && "$python" ../src/final/Research/Seguimiento/escenas.py "$group")
    mv "previo/build/$group" "build/prev$group"
    mv "previo/build/$group.csv" "build/prev$group.csv"
  done
  BENCH="$PWD/src/antes/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/antes" \
    "$python" "$PWD/src/final/Research/Pulp/runner.py" prevdetalle prevpareado prevprueba
  "$python" "$root/Research/Cobertura/historico.py" "$PWD" preparar
  BENCH="$PWD/src/final/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/final" \
    "$python" "$PWD/src/final/Research/Pulp/runner.py" otrosprevdetalle otrosprevpareado otrosprevprueba
  "$python" "$root/Research/Cobertura/historico.py" "$PWD" verificar
fi
