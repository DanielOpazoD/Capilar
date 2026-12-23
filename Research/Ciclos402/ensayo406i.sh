#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
dest=../../build/ciclos402/camara406i
mkdir -p "$dest"
# Quitar únicamente la anotación de punto de entrada de 386 en la copia de trabajo.
sed '/^@main$/d' ../Ciclos384/Camara386.swift > "$dest/Camara386.swift"
swiftc -O -target arm64-apple-macos14 ../../iPhone/App/{CaptureLab,DirectCapture}.swift \
    "$dest/Camara386.swift" ensayo406i.swift -o "$dest/ensayo"
"$dest/ensayo" "$dest"
