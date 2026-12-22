#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../..
out="$B/Revision.app/Contents"
mkdir -p "$out"/{Resources,MacOS}
cp Resources/{*.json,*.mlmodel} "$out/Resources/"
core=()
for file in Sources/*.swift; do
    if [[ $file != Sources/App.swift ]]; then core+=("$file");fi
done
swiftc -j 4 -suppress-warnings -O -target arm64-apple-macos14 "${core[@]}" iPhone/App/PhoneAnalysis.swift "$cap336/Leer.swift" -o "$out/MacOS/Revision"
exec "$P" -Bu "$cap336/pantalla340.py"
