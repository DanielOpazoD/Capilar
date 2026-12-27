#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=build/ciclos156/iphone
mkdir -p "$out"
swiftc -swift-version 5 -O -parse-as-library -target "$(uname -m)-apple-macos14" \
  iPhone/App/CaptureLab.swift iPhone/App/OpticalTarget.swift iPhone/Tests/OpticalTargetTest.swift -o "$out/Prueba156"
"$out/Prueba156" | tee "$out/resultados.txt"
{
  printf 'ancho\tcondicion\tmovimiento\tnominal_s\tprimer_cruce_rgb_s\tdirecto_s_o_rechazo\tmov_s_o_rechazo\tdelta_s\tpares\tdesfase_centro_px\terror_contraste\n'
  awk -F '\t' '$1 == "ROW"' "$out/resultados.txt" | cut -f2-
} > "$out/Resultados.tsv"
if command -v node >/dev/null; then
  node Research/Ciclos156/captura/comprobar-patron.mjs
else
  echo "Sin Node.js. Queda pendiente la comprobación de la secuencia HTML."
fi
if [[ ${1:-} == --xcode ]]; then
  project=(-project Capilar.xcodeproj -scheme Capilar -derivedDataPath "$out/Derived" -jobs 4)
  xcodebuild "${project[@]}" -configuration Release -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO build
  xcodebuild "${project[@]}" -configuration Debug -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO build-for-testing
fi
