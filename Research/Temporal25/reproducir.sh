#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$PWD:$PWD/../Optica24:$PWD/../Optica23:$PWD/../Curva22"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
P="${PYTHON:-python3}"
w="$1"
previous="$2"
mkdir -p "$w"
for file in congelado.sha256 segundo.sha256; do
    grep -v 'joblib$' "$file" | shasum -a 256 -c -
done
"$P" pruebas25.py
for s in aprender piloto calibrar prueba replica; do
    "$P" banco25.py "$w" "$s"
    "$P" observar25.py "$w/$s" "$previous"
done
"$P" entrenar25.py "$w"
for s in piloto prueba; do "$P" leer25.py "$w" "$s" --ablate; done
for s in calibrar replica; do "$P" leer25.py "$w" "$s"; done
"$P" evaluar25.py "$w" "$w/resultados.json"
for s in serie confirmar; do
    "$P" extension25.py "$w" "$s"
    "$P" observar25.py "$w/$s" "$previous"
done
"$P" secuencia25.py "$w"
for s in piloto calibrar confirmar; do "$P" protegido25.py "$w" "$s"; done
"$P" confirmar25.py "$w" "$w/confirmacion.json"
"$P" desafio25.py "$w"
"$P" observar25.py "$w/desafio" "$previous"
"$P" protegido25.py "$w" desafio
"$P" desafio25.py "$w" "$w/desafio.json"
for file in resultados.json confirmacion.json desafio.json; do cmp "$file" "$w/$file"; done
"$P" informe25.py "$w" "$w/visor"
node test_visor25.js "$w/visor/Laboratorio.html"
