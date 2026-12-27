#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Solo contenido sintético del repositorio en todos los lanzamientos de CI.
out="$PWD/build/iphone-ios"
mkdir -p "$out"
project=(-project Capilar.xcodeproj -scheme Capilar -derivedDataPath "$out/Derived")
mode="${1:-prueba}"
xcodebuild -version
if [[ $mode == "prueba" || $mode == "dispositivo" ]]; then
  xcodebuild "${project[@]}" -quiet -configuration Release -destination 'generic/platform=iOS' \
  CODE_SIGNING_ALLOWED=NO build
  test -x "$out/Derived/Build/Products/Release-iphoneos/Capilar.app/Capilar"
fi
if [[ "${1:-prueba}" = "dispositivo" ]]; then exit 0; fi
device=$(xcrun simctl list devices available -j | python3 -c '
import json,sys
d=json.load(sys.stdin)["devices"]
phones=[(tuple(int(n) for n in k.split("iOS-")[-1].split("-")),v["name"],v["udid"]) for k,devices in d.items()
    if ".iOS-" in k for v in devices if v["name"].startswith("iPhone ")]
print(max(phones)[-1])')
app="$out/Derived/Build/Products/Debug-iphonesimulator/Capilar.app"
echo "Simulador $device"
if [[ $mode == "preparar" || $mode == "prueba" ]]; then
  xcrun simctl boot "$device" || xcrun simctl bootstatus "$device" -b
fi
if [[ $mode == "preparar" ]]; then exit 0; fi
simulator=("${project[@]}" -configuration Debug -destination "id=$device" -parallel-testing-enabled NO)
if [[ $mode != "pruebas" ]]; then
  xcodebuild "${simulator[@]}" -quiet SWIFT_OPTIMIZATION_LEVEL=-O build-for-testing
fi
if [[ "${1:-prueba}" == "capturas" ]]; then
  xcrun simctl bootstatus "$device" -b
  xcrun simctl install "$device" "$app"
  xcrun simctl launch "$device" org.capilar.pulpejo -AppleLanguages '(es)' -AppleLocale es_CL
  sleep 4
  xcrun simctl io "$device" screenshot "$out/Inicio.png"
  xcrun simctl launch --terminate-running-process "$device" org.capilar.pulpejo -AppleLanguages '(es)' -AppleLocale es_CL -CapilarDemo
  sleep 24
  xcrun simctl io "$device" screenshot "$out/Resultado.png"
  xcrun simctl terminate "$device" org.capilar.pulpejo
  ditto -c -k --keepParent "$app" "$out/Capilar-Simulador.zip"
  exit 0
fi
xcodebuild "${simulator[@]}" test-without-building 2>&1 | tee "$out/prueba.log"
