#!/bin/bash
# Árbol completo en macOS con Xcode. No instala ni abre la cámara.
set -euo pipefail
cd "$(dirname "$0")/../../.."
M="$PWD/Research/Ciclos282/captura"
W="$PWD/build/ciclos282/captura"
mkdir -p "$W"
W=$(mktemp -d "$W/repeticion.XXXXXX")
echo "Salida local en $W"
python3 -B "$M/auditar286.py"
python3 -B "$M/pruebas286.py"
python3 -B "$M/visor286.py" "$W/Laboratorio286.html"
xcrun swiftc -swift-version 5 -O -warnings-as-errors -j 2 iPhone/App/Regional{Capture,Reference,Photometer,Calibration}.swift iPhone/Tests/RegionalCalibrationTest.swift -o "$W/medir"
"$W/medir" --pruebas
xcrun swiftc -swift-version 5 -warnings-as-errors -O -j 2 -D BEACON280 iPhone/App/Regional{Capture,Reference,Study,Photometer}.swift iPhone/Tests/Regional{Study,Photometer}Test.swift -o "$W/medir280"
"$W/medir280" --pruebas
mkdir -p "$W/sintetico"
xcrun swiftc -swift-version 5 -D BEACON280 -O -warnings-as-errors -j 2 iPhone/App/Regional{Capture,Reference,Study}.swift iPhone/Tests/RegionalStudyTest.swift "$M/Generar286.swift" -o "$W/generar"
"$W/generar" "$W/sintetico"
python3 -B "$M/auditar286.py" --ensayo "$W/sintetico" --swift "$W/medir" --swift280 "$W/medir280"
python3 -B "$M/pruebas286.py" --ensayo "$W/sintetico" --swift "$W/medir"
for pair in "Release build" "Debug build-for-testing"; do
 set -- $pair
 xcodebuild -project Capilar.xcodeproj -scheme Capilar -configuration "$1" -destination 'generic/platform=iOS' -jobs 2 -derivedDataPath "$W/Derived" CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO "$2" > "$W/$1.log" 2>&1
 grep 'BUILD SUCCEEDED' "$W/$1.log"
done
BIN="$W/Derived/Build/Products/Release-iphoneos/Capilar.app/Capilar"
test -x "$BIN"
file "$BIN"
if codesign -dv "$BIN" 2>/dev/null; then exit 1; fi
