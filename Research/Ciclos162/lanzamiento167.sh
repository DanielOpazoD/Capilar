#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
P="${P:-../../build/r63/verificar/.venv/bin/python}"
W=../../build/ciclos162
for s in ../Ciclos126/sello130.py ../Ciclos132/sello136.py ../Ciclos138/sello142.py ../Ciclos144/sello148.py ../Ciclos150/sello154.py ../Ciclos156/sello160.py pruebas167.py;do
 python3.12 -B "$s"
done
python3.12 -B sello166.py --sellar
git add -f r164/Entrenamiento.json r164/pesos r165/{Politica,Desarrollo}.json r167/Sello.json simulador/sets162.py
git commit -qm 'test(CAP): congelar la red y los dos relojes antes de la evaluación 167'
run_bank(){
 until test -s "$W/$1/perfiles.npz" && test -d "$W/bordes/$3" && test "$(find "$W/bordes/$3" -name '*.json' |wc -l)" -eq "$4";do sleep 4;done
 sleep 1
 "$P" -B ejecutar167.py "$2" >"$W/test$3.log" 2>&1
}
run_bank 167 167 167 960 & x=$!
run_bank deriva deriva167 deriva 192 & y=$!
run_bank estres estres167 estres 768 & z=$!
run_bank codec/rgb0 rgb0 rgb0 192 & r=$!
"$P" -B regresion166.py >"$W/reg.log" 2>&1 & reg=$!
wait $x
wait $y
wait $z
"$P" -B ejecutar167.py final
until test -s simulador/IntegridadGlobal.json;do sleep 4;done
python3.12 -B verificar167.py
wait $r
wait $reg
"$P" -B pares166.py
