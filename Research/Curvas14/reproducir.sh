#!/bin/bash
# Ejecutar con git, Swift para macOS, FFmpeg y Python 3.12 con NumPy y OpenCV.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
py=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
mkdir "${1:?Indica una carpeta nueva}"
cd "$1"
work=$PWD
mkdir -p base test src/base src/test
export THREADS="${THREADS:-6}" CAPILAR_AUDIT=1
unset EXPORT SUBSET PULP_DIAG CAPILAR_REFERENCE_215
for v in base test; do
  if [[ "$v" == base ]]; then rev=64ae69a; else rev=b5c0447; fi
  git -C "$root" archive "$rev" | tar -xf - -C "src/$v"
  bash "src/$v/bench21.sh"
done
for name in prueba replica cierre; do
  "$py" "$here/escenas.py" "$name"
done
"$py" "$here/pareadas.py"
for v in base test; do
  export BENCH="$work/src/$v/build/Pulp.app/Contents/MacOS/Pulp"
  DEST="$work/$v" "$py" "$root/Research/Pulp/runner.py" prueba replica cierre duracion formas
done
"$py" "$here/evaluar.py" "$work" prueba replica cierre duracion formas
"$py" "$here/perturbar.py" "$work" prueba replica cierre
"$py" "$here/compresion.py" "$work" prueba replica cierre
"$py" "$here/retirada.py" "$work"
CAPILAR_CURVE_FIXTURES="$work/build" bash "$root/pulpejo-test.sh"
