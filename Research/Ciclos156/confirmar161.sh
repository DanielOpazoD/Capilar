#!/bin/bash
# Una vez concluida la selección. No abrir ningún banco antes del sello.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
python="${P:-../../build/r63/verificar/.venv/bin/python}"
base=../../build/ciclos156
for s in ../Ciclos126/sello130.py ../Ciclos132/sello136.py ../Ciclos138/sello142.py ../Ciclos144/sello148.py ../Ciclos150/sello154.py pruebas161.py; do
  python3.12 -B "$s"
done
python3.12 -B sello160.py --sellar
git add -f r157/Entrenamiento.json r157/pesos r159/{Politica,Desarrollo}.json r161/Sello.json simulador/sets156.py
git commit -qm 'test(CAP): sellar restaurador, corroboración y reloj antes del examen 161'
function examinar_banco() {
  while ! test -s "$base/$1/perfiles.npz"; do sleep 5; done
  sleep 2
  "$python" -B ejecutar161.py "$2" >"$base/test$1.log" 2>&1
}
examinar_banco 161 161 &
main=$!
examinar_banco deriva deriva161 &
second=$!
examinar_banco estres estres161 &
third=$!
wait "$main"
wait "$second"
wait "$third"
"$python" -B ejecutar161.py final
while ! test -s simulador/IntegridadGlobal.json; do sleep 4; done
python3.12 -B verificar161.py
