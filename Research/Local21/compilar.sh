#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../.."
app="${1:?Directorio absoluto}/Probe.app/Contents"
mkdir -p "$app"/{MacOS,Resources}
cp Resources/{*.json,*.mlmodel} "$app/Resources/"
core=()
for file in Sources/*.swift; do
  if [[ $file != Sources/App.swift ]]; then core+=("$file"); fi
done
swiftc -O -j 5 -D LOCAL21 -suppress-warnings -target arm64-apple-macos14 \
  "${core[@]}" iPhone/App/PhoneAnalysis.swift "$here"/../Cruce20/Probe.swift -o "$app/MacOS/Probe"
