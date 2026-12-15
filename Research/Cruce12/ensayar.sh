#!/bin/bash
# Clon con historial y carpeta de salida nueva. Todos los vídeos son sintéticos.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
python=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
out=${1:?Indica una carpeta nueva fuera del repositorio}
mkdir "$out"
cd "$out"
base=$PWD
export THREADS="${THREADS:-6}" CAPILAR_AUDIT=1
unset SUBSET EXPORT CAPILAR_REFERENCE_215 PULP_DIAG
for rev in ref primero interfaz entrega; do
  case "$rev" in
    ref) commit=516237ad730eaf4306d25f4acae59310d84593bf ;;
    primero) commit=69c31ade324e1fc09a87e55569448eff1b5bc94d ;;
    interfaz) commit=62beced14d35061b55d1f22694f55d095067fa49 ;;
    entrega) commit=407c9e16a9ce009c4c88a29d534980bb103bfefe ;;
  esac
  mkdir -p "src/$rev"
  git -C "$root" archive "$commit" | tar -xf - -C "src/$rev"
  bash "src/$rev/bench21.sh"
done
bench_series() {
  local rev="$1"
  mkdir -p "$rev"
  BENCH="$base/src/$rev/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/$rev" \
    "$python" "$root/Research/Pulp/runner.py" original original-crf18 original-crf26
}
suite="$root/Research/Cruce12"
"$python" "$suite/regresion.py" "$base"
"$python" "$suite/crear.py"
for rev in ref primero entrega; do bench_series "$rev"; done
"$python" "$suite/evaluar.py" "$PWD" primero
"$python" "$suite/evaluar.py" "$PWD" entrega
"$python" "$suite/extremo.py" "$PWD"
mkdir conf
cd conf
"$python" "$suite/confirmar.py"
for rev in ref entrega; do bench_series "$rev"; done
"$python" "$suite/evaluar.py" "$PWD" entrega --confirmar
"$python" "$suite/sensibilidad.py" "$PWD" "$base/src/entrega/build/Pulp.app/Contents/MacOS/Pulp"
"$python" "$suite/extremo.py" "$PWD"
