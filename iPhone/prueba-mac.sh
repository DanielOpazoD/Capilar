#!/bin/bash
# Comprueba el mismo código de lectura y los mismos patrones que XCTest en iOS.
set -euo pipefail
cd "$(dirname "$0")/.."
out="build/Paridad.app/Contents"
mkdir -p "$out"/{MacOS,Resources}
cp Resources/{*.json,*.mlmodel,Pulpejo.mp4,Patron.mp4} iPhone/Fixtures/*.mp4 "$out/Resources/"
cp -R iPhone/Tests/RGB "$out/Resources/"
core=()
for f in Sources/*.swift; do
  if [[ $f != Sources/App.swift ]]; then core+=("$f"); fi
done
swiftc -j 5 -suppress-warnings -O -target arm64-apple-macos14 \
  "${core[@]}" iPhone/App/PhoneAnalysis.swift iPhone/Tests/Parity.swift -o "$out/MacOS/Paridad"
"$out/MacOS/Paridad" "$@"
