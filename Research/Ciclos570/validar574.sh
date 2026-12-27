#!/bin/bash
# Segundo banco 1080p. Cambiar la paleta, la sensibilidad, la cinética y el campo de luz.
set -euo pipefail
cd "$(dirname "$0")"
out="${1:?Indica una nueva carpeta de salida}"
mkdir "$out"
out="$(cd "$out" && pwd)"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sed -e 's/3, 4.8, 6, 6.3, 6.8, 7.1, 7.5, 7.8/1.9, 2.7, 3.4, 4.4, 5.2, 5.8, 6.1, 6.4, 6.7, 7.0, 7.4, 7.7/' \
-e 's/Double(id) \* 0.89/Double(id) * 1.37 + 0.57/' \
-e 's/0.026 + 0.006 \* Double(id)/0.034 + 0.004 * Double((id*7+5)%12)/' \
-e 's/0.16 + 0.034 \* Double(id), 1, 0.88 - 0.2/0.13 + 0.016 * Double(id), 1, 0.73 - 0.31/' \
-e 's/0.8 + 0.12 \* Double((id \* 3) % 7)/0.69 + 0.14 * Double((id * 5 + 2) % 9)/' \
-e 's/0.8 + 0.41 \* Double(id)/1.1 + 0.29 * Double(id)/' \
-e 's/0.72 : 1.0/(0.61 + 0.04 * Double(id%6)) : 1.0/' \
-e 's/2.8 \* t/3.43 * t/g' -e 's/0.11 \* sin/0.127 * sin/g' \
-e 's/0.28 \* cos(3.2/0.43 * cos(4.31/' -e 's/0.895, full/0.899, full/' \
-e 's/0.009 \* sin/0.013 * sin/' -e 's/0.4 \* u \* cos/0.28 * u * cos/' \
-e 's/0.004 \* exp/0.006 * exp/' \
-e 's/offset: 0)/offset: 0.004 * sin(time*7))/' \
BancoNativo574.swift > "$tmp/Generalizacion.swift"
grep -q '3.43 \* t' "$tmp/Generalizacion.swift"
grep -q '0.899, full' "$tmp/Generalizacion.swift"
grep -q 'sin(time\*7)' "$tmp/Generalizacion.swift"
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
 "$tmp/Escena.swift" "$tmp/Generalizacion.swift" -o "$tmp/prueba"
printf "%s\n" 0 1 2 3 | xargs -n 1 -P 4 "$tmp/prueba" "$out"
