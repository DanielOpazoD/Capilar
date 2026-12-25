#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
base="${1:-../../build/ciclos596}"
mkdir -p "$base"
base="$(cd "$base" && pwd)"
P="${CAPILAR_PYTHON:-python3}"
export PYTHONPATH="$root:$root/../Ciclos590:$root/../Ciclos576:$root/../Ciclos570:$root/../Ciclos564:${PYTHONPATH:-}"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
    "$tmp/Escena.swift" "$root/Banco600.swift" -o "$tmp/ensayo"
cd "$root"
for name in piloto swift; do
  mkdir -p "$base/$name"
  mkdir "$base/$name/camara600"
  printf "%s\n" 0 1 2 3 4 5 | xargs -P 6 -I % "$tmp/ensayo" "$base/$name/camara600" % "$name" > "$base/$name/camara600.log"
  "$P" -B nativo600.py "$name" "$base"
done
