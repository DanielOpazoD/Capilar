#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
python="${P:-../../build/r63/verificar/.venv/bin/python}"
base=../../build/ciclos120
"$python" -B -c 'from pesos122 import load;from lector124 import Reader;print("Redes",len(load()))'
"$python" -B sello124.py --sellar
git add -f r122/Entrenamiento.json r122/pesos r122/Bandas.json r122/Color.json r123/Contrastes.json r124/Seleccion.json r124/Politica.json r125/Sello.json
git commit -qm 'test(CAP): congelar lector 124 y calibración antes de evaluar las 240 manos'
"$python" -B ejecutar125.py 125 &
main=$!
"$python" -B ejecutar125.py deriva125 estres125 &
second=$!
wait "$main"
"$python" -B repetir125.py --todo >"$base/replay.log" 2>&1 &
again=$!
wait "$second"
"$python" -B ejecutar125.py final
"$python" -B verificar125.py
"$python" -B incertidumbre122.py --final
wait "$again"
"$python" -B comprobar_relectura.py
