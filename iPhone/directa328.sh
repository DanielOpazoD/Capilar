#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
swiftc -O -target arm64-apple-macos14 iPhone/App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
  iPhone/Tests/{DirectCaptureTest,DirectSignal564Test,StressSignal564,TransferSignal564}.swift -o "$out/ensayo"
"$out/ensayo" "$@"
