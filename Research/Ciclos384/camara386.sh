#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
folder=../../build/ciclos384/camara386
mkdir -p "$folder"
swiftc -O -target arm64-apple-macos14 ../../iPhone/App/{CaptureLab,DirectCapture}.swift Camara386.swift -o "$folder/ejecutar"
"$folder/ejecutar" "$folder"
swiftc -O -target arm64-apple-macos14 Perfil386.swift Ensayo386.swift -o "$folder/perfil"
"$folder/perfil" "$folder"
