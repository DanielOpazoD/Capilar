#!/bin/bash
# Generar las series de calibración (7) y verificación (8) desde 88ca7d2.
set -euo pipefail
cd "$(dirname "$0")/../.."
base=$PWD/build/estabilidad
mkdir -p "$base"/{origen,antes}
if ! [[ -d "$base/origen/Research" ]]; then
  git archive 88ca7d2 | tar xf - -C "$base/origen"
fi
export THREADS="${THREADS:-5}"
cd "$base/origen"
./bench21.sh
series() {
  python3 Research/Precision/manos.py banco"$1" "$2" 8
  python3 Research/Optica/fondos.py sala"$1" "$3" 8
  python3 Research/Pulp/sim.py campo"$1" "$4" 4
  python3 Research/Palmar/giro.py campo"$1"
  DEST="$base/antes" python3 Research/Pulp/runner.py banco"$1" sala"$1" campo"$1" >"$base/antes/serie$1.log"
}
series 7 107664889 113258121 120816175
series 8 130724643 144503175 159267521
