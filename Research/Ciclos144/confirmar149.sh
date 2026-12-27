#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
python="${P:-../../build/r63/verificar/.venv/bin/python}"
base=../../build/ciclos144
python3.12 -B ../Ciclos126/sello130.py
python3.12 -B ../Ciclos132/sello136.py
python3.12 -B ../Ciclos138/sello142.py
python3.12 -B pruebas149.py
"$python" -B pruebas148.py
python3.12 -B sello148.py --sellar
git add -f r146/Entrenamiento.json r146/pesos r147/{Politica,Confirmacion,Relojes}.json r145/Intervenciones.json r149/Sello.json
git commit -qm 'test(CAP): cerrar pesos ópticos, confirmación y reloj antes del examen 149'
"$python" -B ejecutar149.py 149 >"$base/test149.log" 2>&1 &
main=$!
"$python" -B ejecutar149.py deriva149 >"$base/testderiva.log" 2>&1 &
second=$!
"$python" -B ejecutar149.py estres149 >"$base/testestres.log" 2>&1 &
third=$!
wait "$main"
wait "$second"
wait "$third"
"$python" -B ejecutar149.py final
python3.12 -B verificar149.py
