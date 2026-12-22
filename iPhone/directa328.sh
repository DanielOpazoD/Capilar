#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
swiftc -O -target arm64-apple-macos14 iPhone/App/{CaptureLab,DirectCapture}.swift \
  iPhone/Tests/DirectCaptureTest.swift -o "$out/ensayo"
"$out/ensayo" "$@"
