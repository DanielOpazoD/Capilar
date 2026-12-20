#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
out="build/ciclos114/captura"
mkdir -p "$out"
swiftc -swift-version 5 -O iPhone/App/PreviewLight.swift iPhone/Tests/PreviewLightTest.swift -o "$out/PreviewLightTest"
"$out/PreviewLightTest"
swiftc -swift-version 5 -O -parse-as-library iPhone/App/PreviewLight.swift Research/Ciclos114/captura/Ensayo.swift -o "$out/Ensayo"
"$out/Ensayo" > "$out/Ensayo.json"
cat "$out/Ensayo.json"
