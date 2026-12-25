#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
base="${1:-../../build/ciclos576}"
mkdir -p "$base"
base="$(cd "$base" && pwd)"
mkdir "$base/nativo"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
 "$tmp/Escena.swift" "$root/Banco580.swift" -o "$tmp/ensayo"
printf "%s\n" 0 1 2 3 | xargs -n 1 -P 4 "$tmp/ensayo" "$base/nativo"
test "$(find "$base/nativo" -name "*.json" | wc -l | tr -d ' ')" = 329
