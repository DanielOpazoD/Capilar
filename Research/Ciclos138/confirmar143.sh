#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
python="${P:-../../build/r63/verificar/.venv/bin/python}"
base=../../build/ciclos138
python3.12 -B ../Ciclos126/sello130.py
python3.12 -B ../Ciclos132/sello136.py
python3.12 -B pruebas143.py
python3.12 -B sello142.py --sellar
git add -f r140/Entrenamiento.json r140/pesos r141/Politica.json r139/Confirmacion.json r141/Relojes.json r141/Pruebas.json r143/Sello.json
git commit -qm 'test(CAP): congelar confirmación, fechas y pesos antes del examen 143'
evaluate(){
    while ! test -s "$base/$1/perfiles.npz" || ! test -s "$base/$1/registros.json"; do sleep 4;done
    "$python" -B ejecutar143.py "$2"
}
evaluate 143 143 &
main=$!
evaluate deriva deriva143 &
second=$!
evaluate estres estres143 &
third=$!
wait "$main"
"$python" -B repetir143.py >"$base/replay.log" 2>&1 &
repeat=$!
wait "$second"
wait "$third"
"$python" -B ejecutar143.py final
while ! test -s simulador/IntegridadGlobal.json; do sleep 3;done
python3.12 -B verificar143.py
wait "$repeat"
python3.12 -B comprobar_relectura.py
