#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w="${1:-../../build/r26}"
a="${2:-../../build/r24}"
o="${3:-$w/salidas}"
P="${PYTHON:-python3}"
export PYTHONPATH="$w/py:$PWD:$PWD/../Temporal25:$PWD/../Optica24:$PWD/../Optica23:$PWD/../Curva22:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$o"
"$P" pruebas26.py
"$P" resultados26.py "$w" "$o"
"$P" confirmar26.py "$w" "$o" "${4:-}"
"$P" diagnostico26.py "$w" "$a" "$o"
"$P" contraste26.py "$w" "$o" "${4:-}"
"$P" tonos26.py "$w" "$o" "${4:-}"
"$P" auditoria26.py "$w" "$o" "${4:-}"
"$P" relojes26.py "$w" "$o" "${4:-}"
"$P" ablacion26.py "$w" "$o"
"$P" integridad26.py "$w" "$o/Integridad.json"
"$P" informe26.py "$w" "$o"
"$P" visor_relojes26.py "$w" "$o"
node test_visor26.js "$o/Relojes.html"
node test_visor26.js "$o/Laboratorio.html"
node test_visor26.js "$o/Replica.html"
for pair in Metricas:ensayo Replica:replica Diagnostico:diagnostico Camaras:camaras Sensores:sensores Auditoria:auditoria Relojes:relojes Ablacion:ablacion Integridad:integridad; do
    cmp "$o/${pair%:*}.json" "datos/${pair#*:}.json"
done
