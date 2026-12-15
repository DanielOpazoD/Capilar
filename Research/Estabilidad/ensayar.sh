#!/bin/bash
# Ejecutar una vez después de lotes.sh en un clon con el comparador 88ca7d2.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
d="$root/build/estabilidad"
scripts="$root/Research/Estabilidad"
run="$root/Research/Pulp/runner.py"
export THREADS="${THREADS:-5}"
mkdir -p "$d"/{cal,despues}
./bench21.sh
current="$root/build/Pulp.app/Contents/MacOS/Pulp"
original="$d/origen/build/Pulp.app/Contents/MacOS/Pulp"
test -x "$original"
"$scripts/laboratorio.sh"
(
  cd "$d/origen"
  BENCH="$current" DEST="$d/cal" python3 "$run" banco7 sala7 campo7
)
python3 "$scripts/estudio.py" calibrar
cmp "$d/calibracion.csv" "$scripts/resultados/calibracion.csv"
(
  cd "$d/origen"
  BENCH="$current" DEST="$d/despues" python3 "$run" banco8 sala8 campo8
)
(
  cd "$d"
  python3 "$scripts/adversos.py"
  python3 "$scripts/grabacion.py"
  python3 "$scripts/confirmacion.py"
  python3 "$scripts/cortes.py"
  BENCH="$original" DEST="$d/antes" python3 "$run" adversos grabacion confirmacion cortes
  BENCH="$current" DEST="$d/despues" python3 "$run" adversos grabacion confirmacion cortes
)
python3 "$scripts/estudio.py" evaluar
python3 "$scripts/estudio.py" grabacion
python3 "$scripts/estudio.py" confirmar
python3 "$scripts/estudio.py" cortes
python3 "$scripts/estudio.py" comprobar
