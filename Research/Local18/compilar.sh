#!/bin/bash
set -euo pipefail
bench="$(cd "$(dirname "$0")" && pwd)/Bench.swift"
app="${2:?Directorio de destino absoluto}.app/Contents"
cd "${1:?Raíz del código a medir}"
mkdir -p "$app"/{MacOS,Resources}
cp Resources/{*.json,*.mlmodel} "$app/Resources/"
core=()
for file in Sources/*.swift; do
  if [[ $file != Sources/App.swift ]]; then core+=("$file"); fi
done
swiftc -O -j 5 -suppress-warnings -target arm64-apple-macos14 \
  "${core[@]}" iPhone/App/PhoneAnalysis.swift "$bench" -o "$app/MacOS/Bench"
