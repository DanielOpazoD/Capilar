#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export THREADS=4
exe="$1"
"$exe" Research/Precision/manos.py banco5 27743037 8
"$exe" Research/Optica/fondos.py sala5 33051091 8
"$exe" Research/Pulp/sim.py campo5 63571299 4
"$exe" Research/Palmar/giro.py campo5
