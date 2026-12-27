#!/bin/bash
# Control exploratorio. Mantener 300 cuadros tras la retirada y variar su fase.
set -euo pipefail
cd "$(dirname "$0")"
dest=../../build/ciclos402/fase406i
mkdir -p "$dest"
sed -e '/^@main$/d' -e 's/Double(i - 60)/Double(i - 68)/' -e 's/let count = 360/let count = 368/' \
  -e 's/30\.\.59/30..67/' -e 's/El 60/El 68/' \
  -e '/    print(name)/i\
    try Data(contentsOf: url).write(to: out.appendingPathComponent(name + ".mov"), options: .atomic)
' ../Ciclos384/Camara386.swift > "$dest/Camara386.swift"
swiftc -O -target arm64-apple-macos14 ../../iPhone/App/{CaptureLab,DirectCapture}.swift \
    "$dest/Camara386.swift" ensayo406i.swift -o "$dest/ensayo"
"$dest/ensayo" "$dest"
