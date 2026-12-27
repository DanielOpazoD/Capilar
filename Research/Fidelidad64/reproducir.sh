#!/bin/bash
# Desde Research/Fidelidad64, con los datos locales y los modelos anteriores.
set -eo pipefail
cd "$(dirname "$0")"
P="${P:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -B bandas64.py
for n in ensayo64 fino64 trama64; do
  "$P" -Bu banco64.py "$n"
  for k in medir64 anatomia64 seguimiento64 procedencia64 motivos64; do
    "$P" -B "$k.py" "$n"
  done
done
"$P" -B detalle64.py
"$P" -B reunir64.py
"$P" -B probar64.py
if [[ -n "${EJEMPLO_LOCAL_64:-}" ]]; then
  "$P" -B caso64.py "$EJEMPLO_LOCAL_64"
  "$P" -B contraste64.py "$EJEMPLO_LOCAL_64"
  "$P" -B informe64.py --local
else
  "$P" -B informe64.py
fi
