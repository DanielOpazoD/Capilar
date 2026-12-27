#!/bin/bash
# Ejecutar en un clon con la etiqueta v2.1.5 y Python con NumPy y OpenCV.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
mkdir -p build
d=$(mktemp -d "$root/build/serie6.XXXXXX")
echo "$d"
mkdir -p "$d"/{original,despues,antes,escenas/build}
git archive v2.1.5 | tar xf - -C "$d/original"
cp -R "$d/original/Research" "$d/escenas/"
export THREADS="${THREADS:-4}"
"$d/original/bench21.sh"
./bench21.sh
(
  cd "$d/escenas"
  python3 Research/Precision/manos.py banco6 74213937 8
  python3 Research/Optica/fondos.py sala6 83152539 8
  python3 Research/Pulp/sim.py campo6 91656859 4
  python3 Research/Palmar/giro.py campo6
  run_engine() {
    BENCH="$1/build/Pulp.app/Contents/MacOS/Pulp" DEST="$2" \
      python3 Research/Pulp/runner.py banco6 sala6 campo6 >"$2/progreso.log"
  }
  run_engine "$d/original" "$d/antes"
  run_engine "$root" "$d/despues"
)
python3 Research/T90/validar.py "$d/escenas/build" "$d/antes" "$d/despues"
