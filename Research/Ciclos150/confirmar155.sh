#!/bin/bash
# Ejecutar una sola vez tras preparar los pesos y la política.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
python="${P:-../../build/r63/verificar/.venv/bin/python}"
base=../../build/ciclos150
for s in ../Ciclos126/sello130.py ../Ciclos132/sello136.py ../Ciclos138/sello142.py ../Ciclos144/sello148.py pruebas155.py; do
  python3.12 -B "$s"
done
python3.12 -B sello154.py --sellar
git add -f r152/Entrenamiento.json r152/pesos r152/Control.json r153/{Politica,Desarrollo}.json r155/Sello.json simulador/sets150.py
git commit -qm 'test(CAP): cerrar 12 redes, decisión y relojes antes del examen 155'
function examinar_banco() {
  while ! test -f "$base/$1/perfiles.npz"; do sleep 5; done
  "$python" -B ejecutar155.py "$2" >"$base/test$1.log" 2>&1
}
examinar_banco 155 155 &
main=$!
examinar_banco deriva deriva155 &
second=$!
examinar_banco estres estres155 &
third=$!
wait "$main"
wait "$second"
wait "$third"
"$python" -B ejecutar155.py final
while ! test -f simulador/IntegridadGlobal.json; do sleep 4; done
python3.12 -B verificar155.py
