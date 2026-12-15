#!/bin/bash
# Ejecución aislada de los dos lotes independientes de 2.1.7.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
mkdir -p "$root/build"
d=$(mktemp -d "$root/build/motores.XXXXXX")
echo "$d"
mkdir -p "$d"/{base,antes,actual,regresion,build}
git archive b516bfe | tar -xf - -C "$d/base"
"$d/base/bench21.sh"
./bench21.sh
export THREADS="${THREADS:-5}"
if [[ "${1:-}" == "--regresion" ]]; then
  "$d/base/Research/Estabilidad/lotes.sh"
  "$d/base/Research/Estabilidad/ensayar.sh"
  old="$d/base/build/estabilidad"
  export BENCH="$root/build/Pulp.app/Contents/MacOS/Pulp" DEST="$d/regresion"
  (cd "$old/origen"; python3 "$root/Research/Pulp/runner.py" banco8 sala8 campo8)
  (cd "$old"; python3 "$root/Research/Pulp/runner.py" adversos grabacion confirmacion cortes)
  python3 Research/Motores/comparar.py --regresion --base "$d" --old "$old"
  exit 0
fi
(
  cd "$d"
  python3 "$root/Research/Precision/manos.py" banco9 407033279 8
  python3 "$root/Research/Motores/escenas.py"
  BENCH="$d/base/build/Pulp.app/Contents/MacOS/Pulp" DEST="$d/antes" python3 "$root/Research/Pulp/runner.py" banco9 contextos
  BENCH="$root/build/Pulp.app/Contents/MacOS/Pulp" DEST="$d/actual" python3 "$root/Research/Pulp/runner.py" banco9 contextos
)
python3 Research/Motores/comparar.py --base "$d"
