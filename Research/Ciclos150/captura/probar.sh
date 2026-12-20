#!/bin/bash
# Sólo patrones sintéticos. No solicita acceso al dispositivo ni abre la cámara.
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=build/ciclos150/iphone
mkdir -p "$out"
swiftc -swift-version 5 -O -parse-as-library -target "$(uname -m)-apple-macos14" \
  iPhone/App/CaptureLab.swift iPhone/Tests/CaptureLabTest.swift -o "$out/CaptureLabTest"
"$out/CaptureLabTest" | tee "$out/resultados.txt"
swiftc -swift-version 5 -O -parse-as-library -target "$(uname -m)-apple-macos14" \
  iPhone/App/CaptureLab.swift Research/Ciclos150/captura/CentroFijo.swift -o "$out/CentroFijo"
"$out/CentroFijo" --fondo-fijo | tee -a "$out/resultados.txt"
"$out/CentroFijo" | tee -a "$out/resultados.txt"
swiftc -swift-version 5 -O iPhone/App/PreviewLight.swift iPhone/Tests/PreviewLightTest.swift -o "$out/PreviewLightTest"
"$out/PreviewLightTest"
if [[ ${1:-} == --xcode ]]; then
  project=(-project Capilar.xcodeproj -scheme Capilar -derivedDataPath "$out/Derived" -jobs 3)
  xcodebuild "${project[@]}" -configuration Release -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO build
  xcodebuild "${project[@]}" -configuration Debug -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO build-for-testing
fi
