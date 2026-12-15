#!/bin/bash
# Nuevo directorio, sin acceder a películas personales ni a la reserva 2.1.5.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
py=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
export THREADS="${THREADS:-6}" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export CAPILAR_COLOR=1 CAPILAR_AUDIT=1
unset SUBSET EXPORT CAPILAR_PAUSAS PULP_DIAG CAPILAR_REFERENCE_215
mkdir "${1:?Indica un directorio nuevo}"
cd "$1"
work=$PWD
mkdir src base
git -C "$repo" archive 9bfc2d7 | tar -xf - -C src
bash src/bench21.sh
export BENCH="$work/src/build/Pulp.app/Contents/MacOS/Pulp" DEST="$work/base"
swiftc -O "$repo/Sources/ColorEnvelope.swift" "$repo/Sources/PointSupport.swift" "$here/Verificar.swift" -o Verificar

medir_lotes() {
  "$py" "$repo/Research/Pulp/runner.py" "$@"
  "$py" "$repo/Research/Factores15/reloj.py" "$work" "$@" >> reloj.txt
}

"$py" "$here/test_selector.py"
"$py" "$here/series.py" piloto
medir_lotes piloto
"$py" "$here/entrenar.py" "$work"
for group in prueba replica largas cierre;do
  "$py" "$here/series.py" "$group"
  medir_lotes "$group"
done
"$py" "$here/tomas.py"
medir_lotes breve prolongada reposo
"$py" "$here/evaluar.py" "$work"
for group in campo_a campo_b guia lenta;do
  "$py" "$here/confirmacion.py" "$group"
  medir_lotes "$group"
done
"$py" "$here/destellos.py"
medir_lotes destellos
"$py" "$here/confirmar.py" "$work"
"$py" "$here/luz.py" "$work"

bash "$repo/bench21.sh"
ditto "$repo/build/Pulp.app" "$work/Final.app"
cp PointSupport.json PointPolicy.json Final.app/Contents/Resources/
"$py" "$here/repetir.py" "$work" "$work/Final.app/Contents/MacOS/Pulp"
cp "$here"/{Plan,Replica,Luz}.md "$work/"
"$py" "$here/informe.py" "$work"
