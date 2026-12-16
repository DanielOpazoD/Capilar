#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
j="$PWD"
z="${1:-../../build/r27}"
w=../../build/r26
out="${2:-$z/salidas}"
p="${PYTHON:-python3}"
export PYTHONPATH="$j:$w/py:$j/../Temporal26:$j/../Temporal25:$j/../Optica24:$j/../Optica23:$j/../Curva22:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$out"
(cd ../.. && shasum -a 256 -c Research/Temporal26/congelado.sha256)
(cd "$z" && shasum -a 256 -c congelado.sha256 && shasum -a 256 -c congeladoB.sha256)
"$p" -m unittest pruebas27 pruebas27b pruebas27c
"$p" nulos27.py "$out/Control.json"
"$p" evaluar27.py "$z" "$w" "$out"
"$p" veto27.py "$z" "$w" "$out"
"$p" precision27.py "$z" "$out"
"$p" visibilidad27.py "$z" "$w" "$out"
"$p" sincronizacion27.py "$z" "$out"
"$p" gemelos27.py "$z" "$out"
"$p" suave27.py "$z" "$out"
"$p" probar_video27.py "$z" "$w" "$out"
"$p" visor27.py "$z" "$out"
for name in Examen Laboratorio Focos; do
    node --max-old-space-size=4096 test_visor27.js "$out/$name.html"
done
"$p" resumen27.py "$out"
node test_resumen27.js "$out/Capilar.html"
if [[ "${3:-}" != "--replica" ]]; then
    cmp "$z/congelado.sha256" congelado.sha256
    cmp "$z/congeladoB.sha256" congeladoB.sha256
    cmp "$z/mezcla.json" datos/mezcla.json
    cmp "$out/Resultados.json" datos/resultados.json
    cmp "$out/Control.json" datos/control.json
    cmp "$out/Precision.json" datos/precision.json
    cmp "$out/Visibilidad.json" datos/visibilidad.json
    cmp "$out/Sincronia.json" datos/sincronia.json
    cmp "$out/Conjunto.json" datos/conjunto.json
    cmp "$out/Suavizado.json" datos/suavizado.json
    cmp "$out/Focos.json" datos/focos.json
    echo "Coinciden pesos, calibraciones y resultados archivados."
fi
