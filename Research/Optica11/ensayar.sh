#!/bin/bash
# Requiere un clon con historial, macOS y una carpeta de salida nueva.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
python=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
out=${1:?Indica una carpeta de salida nueva}
mkdir "$out"
cd "$out"
export THREADS="${THREADS:-5}" CAPILAR_AUDIT=1
unset SUBSET EXPORT CAPILAR_REFERENCE_215 PULP_DIAG
for rev in antes nuevo final cierre; do
  case "$rev" in
    antes) commit=3e53cb1b3e1fed354f0132d876320d4d26fba3ef ;;
    nuevo) commit=7d1d064dd97922e2e9d3ea1a1499fc4be509ed1d ;;
    final) commit=b651fb52edd062f071a1eb81071272b07e9a1cd5 ;;
    cierre) commit=c318c6eed0718272c0b668582e554bee08cb7df6 ;;
  esac
  mkdir -p "src/$rev" "$rev"
  git -C "$root" archive "$commit" | tar -xf - -C "src/$rev"
  bash "src/$rev/bench21.sh"
done
"$python" "$root/Research/Optica11/regresion.py" "$PWD"
for group in prueba replica; do
  "$python" "$root/Research/Optica11/escenas.py" "$group"
  for rev in antes nuevo final cierre; do
    if [[ "$group" == replica && ("$rev" == nuevo || "$rev" == final) ]]; then continue; fi
    BENCH="$PWD/src/$rev/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/$rev" \
      "$python" "$root/Research/Pulp/runner.py" "$group"
  done
  if [[ "$group" == prueba ]]; then
    "$python" "$root/Research/Optica11/evaluar.py" "$PWD" prueba --historico
  fi
  "$python" "$root/Research/Optica11/evaluar.py" "$PWD" "$group" --cierre
done
"$python" "$root/Research/Optica11/recompresion.py" "$PWD"
"$python" "$root/Research/Optica11/recompresion.py" "$PWD" --replica
