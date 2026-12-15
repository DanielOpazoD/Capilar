#!/bin/bash
# Se necesitan el historial del proyecto y un directorio de salida nuevo.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
python=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
out=${1:?Indica una carpeta de salida nueva}
mkdir "$out"
cd "$out"
export THREADS="${THREADS:-5}" CAPILAR_AUDIT=1
unset SUBSET EXPORT CAPILAR_REFERENCE_215 PULP_DIAG
for rev in antes cierre; do
  if [[ "$rev" == antes ]]; then
    commit=19c0f552c1846fbafbecaabbf3c4f15d89ddf2e3
  else
    commit=0a1597cb1610688232e7caee7af34e2adb28e8e4
  fi
  mkdir -p "src/$rev" "$rev"
  git -C "$root" archive "$commit" | tar -xf - -C "src/$rev"
  bash "src/$rev/bench21.sh"
done
for group in desarrollo prueba; do
  "$python" "$PWD/src/cierre/Research/Identidad/generar.py" "$group"
done
for rev in antes cierre; do
  BENCH="$PWD/src/$rev/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/$rev" \
    "$python" "$PWD/src/cierre/Research/Pulp/runner.py" desarrollo prueba
done
"$python" "$root/Research/Identidad/evaluar.py" "$PWD"
"$python" "$root/Research/Identidad/regresion.py" "$PWD"
