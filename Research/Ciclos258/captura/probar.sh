#!/bin/bash
set -euo pipefail
M=$(cd "$(dirname "$0")" && pwd)
cd "$M/../../.."
W="$PWD/build/ciclos258/captura"
mkdir -p "$W/sintetico"
P=${PYTHON:-"$PWD/build/r63/verificar/.venv/bin/python"}
"$P" -B -W error "$M/pruebas262.py"
xcrun swiftc -swift-version 5 -O -warnings-as-errors iPhone/App/RegionalCapture.swift \
  iPhone/Tests/RegionalCaptureTest.swift -o "$W/regional"
"$W/regional" "$W/sintetico"
"$P" -B Research/Ciclos252/captura/auditar256.py --ensayos "$W/sintetico" --guardar
"$P" -B "$M/parejas262.py" "$W/sintetico/debil.json"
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
