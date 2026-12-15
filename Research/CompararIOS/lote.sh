#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
repo="$PWD"
sourceDir="$repo/Research/CompararIOS"
python=$("${PYTHON:-python3}" -c 'import sys; print(sys.executable)')
export THREADS="${THREADS:-6}" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset CAPILAR_REFERENCE_215 PULP_DIAG CAPILAR_PAUSAS
mkdir "${1:?Se necesita un directorio nuevo}"
where=$(cd "$1" && pwd)
app="$where/Lote.app/Contents"
mkdir -p "$app"/{MacOS,Resources}
cp Resources/{*.json,*.mlmodel} "$app/Resources/"
core=()
for file in Sources/*.swift; do
  if [[ $file != Sources/App.swift ]]; then core+=("$file"); fi
done
swiftc -O -j 5 -suppress-warnings -target arm64-apple-macos14 \
  "${core[@]}" iPhone/App/PhoneAnalysis.swift "$sourceDir/Lote.swift" -o "$app/MacOS/Lote"
cd "$where"
"$python" "$sourceDir/lote.py" generar
"$python" "$sourceDir/lote.py" "$app/MacOS/Lote"
