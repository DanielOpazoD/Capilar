#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
python="${P:-../../build/r63/verificar/.venv/bin/python}"
base=../../build/ciclos126
"$python" -B -c 'from pesos128 import load;from lector130 import Reader;print("Redes",len(load()))'
"$python" -B sello130.py --sellar
git add -f r128/Entrenamiento.json r128/pesos r129/Comparacion.json r130/Politica.json r131/Sello.json
git commit -qm 'test(CAP): congelar lector 130 y calibración antes de evaluar las 240 manos'
"$python" -B ejecutar131.py 131 &
main=$!
"$python" -B ejecutar131.py deriva131 estres131 &
second=$!
wait "$main"
"$python" -B repetir131.py --todo >"$base/replay.log" 2>&1 &
again=$!
wait "$second"
"$python" -B ejecutar131.py final
"$python" -B verificar131.py

wait "$again"
"$python" -B comprobar_relectura.py
