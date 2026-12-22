#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
cd ../Ciclos168/simulador
. ./entorno.sh
cd "$cap300/../Ciclos168/reto"
. ./entorno.sh
export PYTHONPATH="$PWD:$cap300/../Ciclos168/simulador:$PYTHONPATH"
cd "$cap300"
exec "$P" -Bu banco305.py "$@"
