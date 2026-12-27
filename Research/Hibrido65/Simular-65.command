#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
if [ -f ./crear65.py ]; then
  P="${P:-$PWD/../../../work/env/bin/python}"
else
  cd ../../Capilar/Research/Hibrido65
  P="${P:-$PWD/../../../work/env/bin/python}"
fi
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
. ./entorno.sh
if [ "$#" -eq 0 ]; then set -- --asistente; fi
exec "$P" -B crear65.py "$@"
