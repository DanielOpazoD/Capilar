#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
base="$PWD"
out="${1:?Indica una carpeta de salida nueva}"
mkdir "$out"
out="$(cd "$out" && pwd)"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd ../../iPhone
# Reutilizar el generador de textura sin el punto de entrada de las pruebas de macOS.
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
 "$tmp/Escena.swift" "$base/BancoNativo574.swift" -o "$tmp/prueba"
printf "%s\n" 0 1 2 3 | xargs -n 1 -P 4 "$tmp/prueba" "$out"
