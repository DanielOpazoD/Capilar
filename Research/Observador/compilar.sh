#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/../.."
src=Research/Observador
lab=build/observador
bank="$lab/piloto"
app="${1:-$lab/Capilar-Observador.app}"
py="${PYTHON:-python3}"
if [[ ! -d "$bank" ]]; then
    mkdir -p "$lab/fijo"
    git archive 94be6d8e5c4463eaa547c0abd09f5b0179a6667d | tar xf - -C "$lab/fijo"
    bash "$lab/fijo/bench21.sh"
    "$py" "$src/banco.py" "$bank"
fi
"$py" "$src/Tests/auditar.py" "$bank"
swiftc "$src/Programa.swift" "$src/Tests/Sellar.swift" -o "$lab/sellar"
"$lab/sellar" "$bank"
if [[ -e "$app" ]]; then echo "El destino ya existe. Utiliza una ruta nueva para conservarlo." >&2; exit 1; fi
mkdir -p "$app/Contents/"{MacOS,Resources}
swiftc -O -target "$(uname -m)-apple-macos14.0" -parse-as-library "$src/"*.swift -o "$app/Contents/MacOS/CapilarObservador"
cp "$src/Info.plist" "$app/Contents/"
cp Resources/Capilar.icns "$app/Contents/Resources/"
cp -R "$bank/pack/" "$app/Contents/Resources/"
plutil -lint "$app/Contents/Info.plist"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
