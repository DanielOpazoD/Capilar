#!/bin/bash
# Nueva serie con lámpara fija y copia compensada. No altera el código de la app.
set -euo pipefail
cd "$(dirname "$0")"
out="${1:?Directorio nuevo}"
mkdir "$out"
out="$(cd "$out" && pwd)"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
# Conservar incluso escenas sin ancla válida en el recuento de rechazos.
sed -e 's/3, 4.8, 6, 6.3, 6.8, 7.1, 7.5, 7.8/2.6, 6.15, 4.9, 7.3, 1.85, 6.75, 5.25, 7.6, 2.8, 6.95, 3.6, 7.2, 1.72, 6.25, 4.7, 7.82, 3.7, 6.5, 5.4, 7.1, 2.1, 6.7, 4.25, 7.55/' \
-e 's/Double(id) \* 0.89/Double(id) * 1.19 + 2.4/' \
-e 's/0.026 + 0.006 \* Double(id)/0.03 + 0.004 * Double((id*7+4)%14)/' \
-e 's/0.16 + 0.034 \* Double(id), 1, 0.88 - 0.2/0.21 + 0.045 * sin(angle), 1, 0.76 - 0.30/' \
-e 's/0.8 + 0.12 \* Double((id \* 3) % 7)/0.77 + 0.12 * Double((id * 7 + 3) % 9)/' \
-e 's/0.8 + 0.41 \* Double(id)/0.9 + 0.25 * Double(id%12)/' \
-e 's/0.72 : 1.0/(0.62 + 0.04 * Double(id%6)) : 1.0/' \
-e 's/2.8 \* t/3.21 * t/g' -e 's/0.11 \* sin/0.16 * sin/g' \
-e 's/0.28 \* cos(3.2/0.42 * cos(4.65/' -e 's/0.895, full/0.892, full/' \
-e 's/0.009 \* sin/0.011 * sin/' -e 's/0.4 \* u \* cos/0.31 * u * cos/' \
-e 's/0.004 \* exp/0.005 * exp/' -e 's/offset: 0)/offset: 0.003 * sin(time*5))/' \
-e 's/\[false, true\]/[true]/' -e 's/"pendiente", "copia",/"pendiente", "copia", "compensada",/' \
-e 's/    try signal.data().write(/    let encoder = JSONEncoder()\
    encoder.outputFormatting = [.sortedKeys]\
    let data = try signal.readyCount > 0 ? signal.data() : encoder.encode(signal)\
    try data.write(/' \
BancoNativo574.swift > "$tmp/Activa.swift"
# La copia compensada pasa por el mismo bloque de color que la llegada. Solo cambia su causa.
grep -q '"compensada"' "$tmp/Activa.swift"
grep -q 'lamp in \[true\]' "$tmp/Activa.swift"
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
 "$tmp/Escena.swift" "$tmp/Activa.swift" -o "$tmp/prueba"
printf "%s\n" 0 1 2 3 | xargs -n 1 -P 4 "$tmp/prueba" "$out"
