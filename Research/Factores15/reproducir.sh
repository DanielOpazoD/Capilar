#!/bin/bash
# Escribir siempre en una carpeta nueva. Requiere macOS, Swift, FFmpeg, Python 3.12,
# NumPy, OpenCV y PyAV 19. El motor no abre las referencias de simulación.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
py=$("${PYTHON:-python3}" -c 'import sys;print(sys.executable)')
export THREADS="${THREADS:-6}" CAPILAR_AUDIT=1
unset EXPORT SUBSET PULP_DIAG CAPILAR_REFERENCE_215 CAPILAR_PAUSAS
mkdir "${1:?Indica una carpeta nueva}"
cd "$1"
work=$PWD
mkdir base src test speed
"$py" "$here/test_simulador.py"
"$py" "$here/test_reloj.py"
git -C "$root" archive d96c64c | tar -xf - -C src
bash src/bench21.sh
bash "$root/bench21.sh"
baseline="$work/src/build/Pulp.app/Contents/MacOS/Pulp"
bench="$root/build/Pulp.app/Contents/MacOS/Pulp"
for batch in pares prueba replica largas largas2 cruces; do
  "$py" "$here/escenas.py" "$batch"
  BENCH="$baseline" DEST="$work/base" "$py" "$root/Research/Pulp/runner.py" "$batch"
  BENCH="$bench" "$py" "$here/medir.py" "$work" base "$work/test" "$batch"
done
"$py" "$here/evaluar.py" "$work"
"$py" "$here/contrastes.py"
BENCH="$baseline" DEST="$work/base" "$py" "$root/Research/Pulp/runner.py" repeticion luces
"$py" "$here/reloj.py" "$work"
"$py" "$here/resumen.py" "$work"
(cd speed && THREADS=2 "$py" "$here/velocidad.py" > tiempos.json)
"$py" "$here/explorar.py" "$work" "$work/visor"
