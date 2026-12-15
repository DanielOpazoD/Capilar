#!/bin/bash
# Clon con historial y carpeta de salida nueva. No necesita grabaciones personales.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
python=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
out=${1:?Indica una carpeta nueva fuera del repositorio}
mkdir "$out"
cd "$out"
export THREADS="${THREADS:-6}" CAPILAR_AUDIT=1
unset SUBSET EXPORT CAPILAR_REFERENCE_215 PULP_DIAG
for rev in ref primero entrega; do
  case "$rev" in
    ref) commit=516237ad730eaf4306d25f4acae59310d84593bf ;;
    primero) commit=69c31ade324e1fc09a87e55569448eff1b5bc94d ;;
    entrega) commit=62beced14d35061b55d1f22694f55d095067fa49 ;;
  esac
  mkdir -p "src/$rev" "$rev"
  git -C "$root" archive "$commit" | tar -xf - -C "src/$rev"
  bash "src/$rev/bench21.sh"
done
"$python" "$root/Research/Cruce12/regresion.py" "$PWD"
"$python" "$root/Research/Cruce12/crear.py"
for rev in ref primero; do
  BENCH="$PWD/src/$rev/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/$rev" \
    "$python" "$root/Research/Pulp/runner.py" original original-crf18 original-crf26
done
"$python" "$root/Research/Cruce12/evaluar.py" "$PWD" primero
