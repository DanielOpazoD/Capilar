#!/bin/bash
# Simulaciones y entrenamiento reproducibles en macOS con FFmpeg y Swift.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
py=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
mkdir "${1:?Indica un directorio nuevo}"
cd "$1"
work=$PWD
mkdir base
export THREADS="${THREADS:-6}" CAPILAR_AUDIT=1 CAPILAR_COLOR=1 OPENBLAS_NUM_THREADS=1
unset CAPILAR_REFERENCE_215 CAPILAR_PAUSAS EXPORT PULP_DIAG SUBSET
gzip -dc "$here/historico.jsonl.gz" >archivo.jsonl
"$py" "$here/test_modelo.py"
"$py" "$here/desarrollo.py" archivo.jsonl desarrollo.json
bash "$root/bench21.sh"
ditto "$root/build/Pulp.app" Sin.app
# La copia es nueva y no usa el modelo para obtener las variables.
rm -f Sin.app/Contents/Resources/{ColorEnvelope,PointSupport,PointPolicy}.json
export BENCH="$work/Sin.app/Contents/MacOS/Pulp" DEST="$work/base"
swiftc -O "$root/Sources/ColorEnvelope.swift" "$here/Verificar.swift" -o Verificar
"$py" "$here/refuerzo.py"
"$py" "$here/series.py" calibracion
"$py" "$root/Research/Pulp/runner.py" refuerzo calibracion
"$py" "$here/entrenar.py" "$work"
ditto Sin.app Con.app
cp modelos/color.json Con.app/Contents/Resources/ColorEnvelope.json
for group in prueba replica largas reflejos; do
  "$py" "$here/series.py" "$group"
  "$py" "$root/Research/Pulp/runner.py" "$group"
done
"$py" "$root/Research/Factores15/reloj.py" "$work" calibracion prueba replica largas reflejos refuerzo >pts.log
"$py" "$here/evaluar.py" "$work"
"$py" "$here/comparar.py" "$work" calibracion refuerzo >replay-dev.json
"$py" "$here/comparar.py" "$work" prueba replica largas reflejos >repeticion.json
cp "$here/Plan.md" "$work/"
"$py" "$here/informe.py" "$work"
