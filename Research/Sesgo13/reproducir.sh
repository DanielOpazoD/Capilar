#!/bin/bash
# Necesita un clon con el historial y una carpeta nueva de salida.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
py=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
mkdir "${1:?Indica una carpeta nueva de salida}"
cd "$1"
base=$PWD
export THREADS="${THREADS:-6}" CAPILAR_AUDIT=1
unset EXPORT SUBSET PULP_DIAG CAPILAR_REFERENCE_215
for v in ref candidato; do
  case "$v" in
    ref) rev=d83b8c7c71ca0031bed2de1fc895ef255b8cb9fd ;;
    candidato) rev=7113db0748f7ea05e719d3392860ad3ec973a531 ;;
  esac
  mkdir -p "src/$v"
  git -C "$root" archive "$rev" | tar -xf - -C "src/$v"
  bash "src/$v/bench21.sh"
done
for series in prueba replica; do
  mkdir "$series"
  cd "$series"
  "$py" "$here/escenas.py" "$series"
  for v in ref candidato; do
    mkdir "$v"
    BENCH="$base/src/$v/build/Pulp.app/Contents/MacOS/Pulp" DEST="$PWD/$v" \
      "$py" "$root/Research/Pulp/runner.py" original original-crf18 original-crf26
  done
  "$py" "$here/evaluar.py" "$PWD" "$series"
  cd "$base"
done
