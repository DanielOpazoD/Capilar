#!/bin/bash
# Sólo simulaciones del repositorio. Sin captura, firma ni instalación.
set -euo pipefail
cd "$(dirname "$0")/../../.."
out="$PWD/build/ciclos162/iphone"
mkdir -p "$out"
tmp=$(mktemp -d "$out/prueba.XXXXXX")
cleanup() {
  # Limpiar exclusivamente los archivos sintéticos que crea esta ejecución.
  python3 - "$tmp" <<'CLEAN'
import sys
from pathlib import Path
root = Path(sys.argv[1])
(root / "PairChecks").unlink(missing_ok=True)
for name in ("irregular", "Ejemplo", "Lento", "Destello", "completa", "brusca"):
    folder = root / name
    if folder.is_dir() and not folder.is_symlink():
        for file in ("Toma.mov", "Capilar-162.cap162", "Capilar-162.partial"):
            (folder / file).unlink(missing_ok=True)
        folder.rmdir()
root.rmdir()
CLEAN
}
trap cleanup EXIT
P=${P:-"$PWD/build/r63/verificar/.venv/bin/python"}
src="$PWD/Research/Ciclos162/captura"
export PYTHONPATH="${PYTHONPATH:-}"
xcode=0
more=0
historical=0
args=()
while (( $# )); do
  case "$1" in
    --xcode) xcode=1 ;;
    --ampliar) more=1 ;;
    --historica) historical=1 ;;
    --lector) args=(--lector "${2:?Indicar 160 o 166}"); shift ;;
    *) echo "Opción desconocida" >&2; exit 1 ;;
  esac
  shift
done
swiftc -swift-version 5 -O -target "$(uname -m)-apple-macos14" -parse-as-library \
  iPhone/App/{CaptureLab,PairedCapture}.swift iPhone/Tests/PairedCaptureTest.swift -o "$tmp/PairChecks"
"$tmp/PairChecks" "$tmp/irregular"
"$P" -B "$src/pruebas162.py" "$tmp/irregular/Capilar-162.cap162"
names=(Ejemplo)
if (( more )); then names+=(Destello Lento); fi
if (( historical )); then names+=(completa brusca); fi
for name in "${names[@]}"; do
  source_video="iPhone/Fixtures/$name.mp4"
  filters=fps=30
  case "$name" in
    Ejemplo) count=527 ;;
    Destello) count=421 ;;
    Lento) count=938 ;;
    completa|brusca)
      count=504
      key=a765b48c338dc1d86ca97fa2
      if [[ $name == brusca ]]; then key=e1045a6eaa8f9b522e101642; fi
      source_video="build/ciclos150/codec/rgb0/$key.mp4"
      filters=scale=162:288:flags=area
      ;;
  esac
  echo "Simulación $name"
  ffmpeg -nostdin -v error -i "$source_video" -vf "$filters" -frames:v "$count" -pix_fmt bgra -f rawvideo pipe:1 \
    | "$tmp/PairChecks" "$tmp/$name" "$count"
  (
    cd Research/Ciclos162
    source ./entorno.sh
    "$P" -B captura/importar162.py "$tmp/$name/Capilar-162.cap162" ${args[@]+"${args[@]}"}
  )
done
if (( xcode )); then
  project=(-project Capilar.xcodeproj -scheme Capilar -derivedDataPath "$out/Derived" -jobs 4)
  xcodebuild "${project[@]}" -configuration Release -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO build
  xcodebuild "${project[@]}" -configuration Debug -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO build-for-testing
fi
