#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
python="${P:-../../build/r63/verificar/.venv/bin/python}"
base=../../build/ciclos132
python3.12 -B ../Ciclos126/sello130.py
"$python" -B sello136.py --sellar
git add -f r134/Entrenamiento.json r134/pesos r135/Desarrollo.json r135/Pruebas.json r135/Politica.json r137/Sello.json
git commit -qm 'test(CAP): sellar decisiones del 136 antes de leer las 240 manos nuevas'
evaluate(){
    while ! test -s "$base/$1/perfiles.npz" || ! test -s "$base/$1/registros.json"; do sleep 4;done
    "$python" -B ejecutar137.py "$2"
}
evaluate 137 137 &
main=$!
evaluate deriva deriva137 &
second=$!
evaluate estres estres137 &
third=$!
wait "$main"
"$python" -B repetir137.py >"$base/replay.log" 2>&1 &
repeat=$!
wait "$second"
wait "$third"
"$python" -B ejecutar137.py final
while ! test -s simulador/IntegridadGlobal.json; do sleep 3;done
python3.12 -B verificar137.py
wait "$repeat"
python3.12 -B comprobar_relectura.py
