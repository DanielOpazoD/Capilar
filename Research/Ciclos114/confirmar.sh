#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
base=../../build/ciclos114
python="${P:-../../build/r63/verificar/.venv/bin/python}"
while ! test -s r116/Entrenamiento.json; do sleep 4; done
"$python" -B -c 'from redlocal import load;print("Redes",len(load()))'
python3 -B cierre.py --sellar
git add -f r116/Entrenamiento.json r116/pesos r119/Sello.json
git commit -qm 'test(CAP): cerrar el lector 117 antes de calcular los tres exámenes'
for k in 119 deriva estres;do
  while ! test -s "$base/$k/perfiles.npz";do sleep 5;done
  "$python" -B evaluar.py "$k"
  if test "$k" = 119;then
    "$python" -B repetir.py >"$base/relectura.log" 2>&1 &
    replay=$!
  fi
done
"$python" -B evaluar.py final
wait "$replay"
while ! test -s simulador/IntegridadGlobal.json;do sleep 5;done
"$python" -B verificar.py
