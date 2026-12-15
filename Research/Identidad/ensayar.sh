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
for rev in antes cierre final entrega26; do
  case "$rev" in
    antes) commit=19c0f552c1846fbafbecaabbf3c4f15d89ddf2e3 ;;
    cierre) commit=0a1597cb1610688232e7caee7af34e2adb28e8e4 ;;
    final) commit=593f4a05f4517b35a7a0c8dc787749767e6556f4 ;;
    entrega26) commit=6e839e1b74c336c9c7615f724798797248dacc80 ;;
  esac
  mkdir -p "src/$rev" "$rev"
  git -C "$root" archive "$commit" | tar -xf - -C "src/$rev"
  bash "src/$rev/bench21.sh"
done
run_bench() {
  local version="$1"
  shift
  BENCH="$PWD/src/$version/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/$version" \
    "$python" "$PWD/src/final/Research/Pulp/runner.py" "$@"
}
for group in desarrollo prueba replica; do
  "$python" "$PWD/src/final/Research/Identidad/generar.py" "$group"
done
"$python" "$PWD/src/final/Research/Identidad/contraste.py"
run_bench antes desarrollo prueba replica contraste
run_bench cierre desarrollo prueba
"$python" "$root/Research/Identidad/evaluar.py" "$PWD" --seleccionar
run_bench final replica contraste comprobar
"$python" "$root/Research/Identidad/regresion.py" "$PWD"
"$python" "$PWD/src/entrega26/Research/Identidad/confirmacion.py"
run_bench antes confirmacion
run_bench entrega26 confirmacion
shift
if [[ " $* " == *" --historico "* ]]; then
  # El grupo prueba de 2.1.9 ya se usó en desarrollo. Evaluarlo por separado.
  mkdir anterior
  (cd anterior && "$python" ../src/antes/Research/Cobertura/generar.py prueba)
  mv anterior/build/prueba build/historico
  mv anterior/build/prueba.csv build/historico.csv
  run_bench antes historico
  run_bench final historico
fi
if [[ " $* " == *" --dirigida "* ]]; then
  "$python" "$root/Research/Identidad/dirigida.py"
  run_bench antes dirigida
  run_bench final dirigida
fi
BENCH="$PWD/src/entrega26/build/Pulp.app/Contents/MacOS/Pulp" \
  "$python" "$root/Research/Identidad/repetir.py" "$PWD" "$@"
"$python" "$root/Research/Identidad/evaluar.py" "$PWD" --confirmacion "$@"
