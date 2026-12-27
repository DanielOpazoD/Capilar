#!/bin/bash
# Primer examen únicamente. La réplica conserva el sello.
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
P="${P:-../../build/r63/verificar/.venv/bin/python}"
W=../../build/ciclos168
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
test ! -e r173/Sello.json
for p in ../Ciclos126/sello130.py ../Ciclos132/sello136.py ../Ciclos138/sello142.py ../Ciclos144/sello148.py ../Ciclos150/sello154.py ../Ciclos156/sello160.py ../Ciclos162/sello166.py auditoria/pruebas.py pruebas173.py; do
 python3.12 -B "$p"
done
"$P" -B pruebas172.py
"$P" -B pesos170.py
"$P" -B inferir170.py >"$W/hist.log" 2>&1
"$P" -B elegir171.py >"$W/model.log" 2>&1
python3.12 -B sello172.py --sellar
git add -f r170/pesos r170/Entrenamiento.json r171/{Desarrollo,Politica}.json r173/Sello.json
git commit -qm 'test(CAP): fijar los calibradores, relojes y pesos del 172 antes del examen'
run_bank(){
 until test -s "$W/$1/perfiles.npz" && test -d "$W/bordes/$3" && test "$(find "$W/bordes/$3" -name '*.json' |wc -l)" -eq "$4";do sleep 4;done
 "$P" -B ejecutar173.py "$2" >"$W/test$3.log" 2>&1
}
run_bank 173 173 173 960 & x=$!
run_bank deriva deriva173 deriva 192 & y=$!
run_bank estres estres173 estres 768 & z=$!
run_bank codec/rgb0 rgb0 rgb0 192 & r=$!
"$P" -B intervencion168.py >"$W/reg.log" 2>&1 & h=$!
wait "$x"; wait "$y"; wait "$z"
"$P" -B ejecutar173.py final
until test -f simulador/IntegridadGlobal.json;do sleep 4;done
python3.12 -B verificar173.py
wait "$r"; wait "$h"
