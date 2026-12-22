#!/bin/bash
set -euo pipefail
M=$(cd "$(dirname "$0")" && pwd)
cd "$M/../../.."
W="$PWD/build/ciclos264/captura"
mkdir -p "$W/sintetico" "$W/sin-baliza"
xcrun swiftc -swift-version 5 -O -warnings-as-errors -j 2 \
  iPhone/App/RegionalCapture.swift iPhone/App/RegionalReference.swift \
  iPhone/Tests/RegionalReferenceTest.swift -o "$W/contrastar"
"$W/contrastar" --sintetico "$W/sintetico"
python3 -B "$M/auditar268.py" --ensayo "$W/sintetico" --guardar
python3 -B "$M/auditar268.py"
python3 -B "$M/pruebas268.py" "$W/contrastar"
if [[ "${1:-}" == "--pantalla" ]]; then
  node "$M/comprobar268.cjs" "$W"
  python3 -B "$M/pruebas268.py" "$W/contrastar" --pantalla "$W/pantalla.json"
fi
xcrun swiftc -swift-version 5 -O -warnings-as-errors -j 2 iPhone/App/RegionalCapture.swift \
  iPhone/Tests/RegionalCaptureTest.swift -o "$W/regression"
"$W/regression" "$W/sin-baliza"
python3 -B Research/Ciclos252/captura/auditar256.py --ensayos "$W/sin-baliza" --guardar
function compilarCapilar268() {
  xcodebuild -project Capilar.xcodeproj -scheme Capilar -derivedDataPath "$W/Derived" \
    -configuration "$1" -destination 'generic/platform=iOS' -jobs 2 \
    CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO "$2"
}
compilarCapilar268 Release build
BIN="$W/Derived/Build/Products/Release-iphoneos/Capilar.app/Capilar"
test -x "$BIN"
file "$BIN"
if codesign -dv "$BIN" 2>/dev/null; then
  echo "Se esperaba un binario sin firma" >&2
  exit 1
fi
compilarCapilar268 Debug build-for-testing
