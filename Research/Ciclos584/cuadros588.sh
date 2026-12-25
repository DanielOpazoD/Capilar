#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$PWD:$PWD/../Ciclos576:$PWD/../Ciclos570:$PWD/../Ciclos564:${PYTHONPATH:-}"
root="$PWD"
base="${1:-../../build/ciclos584}"
mkdir -p "$base"
base="$(cd "$base" && pwd)"
P="${CAPILAR_PYTHON:-python3}"
test ! -e "$base/cuadros_x.npz" && test ! -e "$base/cuadros_y.json" || exit 2
mkdir "$base/camara588"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
# Usar el generador ya probado sin modificar el original. La rotación, la
# geometría y las propiedades del perfil se comparten con el simulador de luz.
"$P" -B - "$tmp" <<'PY'
from pathlib import Path
import sys
s=Path("../Ciclos576/Banco580.swift").read_text()
s=s[:s.index("  static func main() throws")]+"}\n"
for old,new in [
    ("@main struct Banco580","struct Banco580"),
    ("let id = trial.profile - 58000","let id = trial.profile - 58800"),
    ("58_000_000 + 128 * id + key","58_810_000 + 128 * id + key"),
    ("8 * ((id * 7 + 3) % 11 - 5)","4 + 8 * ((id * 5 + 2) % 10 - 5)"),
    ("8 * ((id * 3 + 4) % 9 - 4)","4 + 8 * ((id * 7 + 3) % 8 - 4)"),
    ("0.032 + 0.042 * draw(3)","0.030 + 0.048 * draw(3)"),
    ("0.72 + 1.03 * draw(7)","0.61 + 1.28 * draw(7)"),
    ("0.877 + 0.022 * draw(11)","0.878 + 0.0215 * draw(11)"),
    ("0.7 + 2.1 * draw(12)","0.66 + 2.52 * draw(12)"),
    ("0.0025 + 0.004 * draw(14)","0.0023 + 0.0047 * draw(14)"),
    ("0.19 * (u * sin(b) + v * cos(b))","0.21 * (u * sin(b) + v * cos(b))"),
    ("    // Variar la textura",'''    // Parámetros de la escena para el trazado óptico de las fuentes.
    // Este archivo nunca ingresa al lector de señal.
    let scene = [a,b,amplitude,tint.x,angular,gamma,mix,scale,rate,ceiling,phase,slope]
    try JSONEncoder().encode(scene).write(
      to: output.appendingPathComponent(trial.file + ".scene"), options: .withoutOverwriting)
    // Variar la textura'''),
]:
    if s.count(old)!=1: raise ValueError(old)
    s=s.replace(old,new)
(Path(sys.argv[1])/"Escena580.swift").write_text(s)
PY
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
    "$tmp/Escena.swift" "$tmp/Escena580.swift" "$root/Banco588.swift" -o "$tmp/ensayo"
printf "%s\n" 0 1 2 3 | xargs -n 1 -P 4 "$tmp/ensayo" "$base/camara588"
cd "$root"
"$P" -B cuadros588.py "$base"
