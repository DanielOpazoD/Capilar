#!/bin/bash
set -euo pipefail
M=$(cd "$(dirname "$0")" && pwd)
cd "$M/../../.."
W="$PWD/build/ciclos252/captura"
mkdir -p "$W/rerun"
xcrun swiftc -swift-version 5 -O -warnings-as-errors iPhone/App/RegionalCapture.swift \
  iPhone/Tests/RegionalCaptureTest.swift -o "$W/region"
"$W/region" "$W/rerun"
python3 "$M/auditar256.py" --ensayos "$W/rerun" --guardar
python3 "$M/contraste256.py" "$W/rerun/cruce.json"
xcodebuild -project Capilar.xcodeproj -scheme Capilar -derivedDataPath "$W/Derived" \
  -configuration Release -destination 'generic/platform=iOS' -jobs 3 \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO build
BIN="$W/Derived/Build/Products/Release-iphoneos/Capilar.app/Capilar"
test -x "$BIN"
file "$BIN"
if codesign -dv "$BIN" 2>/dev/null; then
  echo "El binario no debería tener firma" >&2
  exit 1
fi
