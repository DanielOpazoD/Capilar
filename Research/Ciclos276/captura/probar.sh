#!/bin/bash
# Desde el repositorio completo en macOS con Xcode. Sin cámara ni instalación.
set -euo pipefail
cd "$(dirname "$0")/../../.."
M="$PWD/Research/Ciclos276/captura"
W="$PWD/build/ciclos276/captura"
mkdir -p "$W"
W=$(mktemp -d "$W/repeticion.XXXXXX")
echo "Salida local en $W"
python3 -B "$M/auditar280.py"
python3 -B "$M/pruebas280.py"
xcrun swiftc -swift-version 5 -warnings-as-errors -O -j 2 -D BEACON280 iPhone/App/Regional{Capture,Reference,Study,Photometer}.swift iPhone/Tests/Regional{Study,Photometer}Test.swift -o "$W/medir"
"$W/medir" --pruebas
mkdir -p "$W/sintetico"
xcrun swiftc -swift-version 5 -D BEACON280 -O -warnings-as-errors -j 2 iPhone/App/Regional{Capture,Reference,Study}.swift iPhone/Tests/RegionalStudyTest.swift "$M/Generar280.swift" -o "$W/generar"
"$W/generar" "$W/sintetico"
python3 -B "$M/auditar280.py" --ensayo "$W/sintetico" --swift "$W/medir"
python3 -B "$M/pruebas280.py" --ensayo "$W/sintetico" --swift "$W/medir"
xcrun swiftc -swift-version 5 -O -warnings-as-errors -j 2 iPhone/App/Regional{Capture,Reference}.swift iPhone/Tests/RegionalReferenceTest.swift -o "$W/compatibilidad268"
python3 -B Research/Ciclos264/captura/pruebas268.py "$W/compatibilidad268"
xcrun swiftc -swift-version 5 -O -warnings-as-errors -j 2 iPhone/App/Regional{Capture,Reference,Study}.swift iPhone/Tests/RegionalStudyTest.swift -o "$W/compatibilidad271"
"$W/compatibilidad271" --pruebas
for pair in "Release build" "Debug build-for-testing"; do
 set -- $pair
 xcodebuild -project Capilar.xcodeproj -scheme Capilar -configuration "$1" -destination 'generic/platform=iOS' -jobs 2 -derivedDataPath "$W/Derived" CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO "$2" > "$W/$1.log" 2>&1
 grep 'BUILD SUCCEEDED' "$W/$1.log"
done
BIN="$W/Derived/Build/Products/Release-iphoneos/Capilar.app/Capilar"
test -x "$BIN"
file "$BIN"
if codesign -dv "$BIN" 2>/dev/null; then exit 1; fi
