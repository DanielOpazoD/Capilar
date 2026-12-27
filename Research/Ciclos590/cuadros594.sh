#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
base="${1:-../../build/ciclos590/cuadros}"
mkdir -p "$base"
base="$(cd "$base" && pwd)"
P="${CAPILAR_PYTHON:-python3}"
export PYTHONPATH="$root:$root/../Ciclos576:$root/../Ciclos570:$root/../Ciclos564:${PYTHONPATH:-}"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
    "$tmp/Escena.swift" "$root/Banco594.swift" -o "$tmp/ensayo"
mkdir "$base/camara594"
printf "%s\n" 0 1 2 3 | xargs -n 1 -P 4 "$tmp/ensayo" "$base/camara594"
cd "$root"
"$P" -B nativo594.py "$base"
