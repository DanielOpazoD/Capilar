#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$PWD:$PWD/../Optica23:$PWD/../Curva22"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
P="${PYTHON:-python3}"
w="$1"
prior="$2"
mkdir -p "$w"
shasum -a 256 -c protocolo.sha256
shasum -a 256 -c contraste.sha256
"$P" -m unittest pruebas24 test_adicional
"$P" entrenar24.py "$w"
"$P" mezcla24.py "$w"
"$P" pares24.py "$w"
"$P" banco24.py "$w" calibracion
"$P" banco24.py "$w" piloto
"$P" banco24.py "$w" prueba
"$P" confirmar24.py "$w"
for split in calibracion piloto pares prueba confirmacion; do
    "$P" muestreo24.py "$w/pose.joblib" "$w/$split/clips" "$w/$split/cache"
done
"$P" calibrar24.py "$w"
"$P" evidencia24.py "$w"
"$P" muestreo24.py "$w/pose.joblib" "$prior/prueba/clips" "$w/anterior/cache"
for split in piloto prueba anterior; do
    "$P" lector24.py "$w" "$split" "$w/$split.jsonl"
done
"$P" puntuar24.py "$w" "$prior" "$w/resultados.json"
"$P" espectral24.py "$w" confirmacion "$w/confirmacion.jsonl"
"$P" contrastar24.py "$w" "$w/confirmacion.json"
"$P" comprobar24.py "$w" "$w/sensibilidad.json"
"$P" luz24.py "$w" "$w/luz.json"
cmp resultados.json "$w/resultados.json"
cmp confirmacion.json "$w/confirmacion.json"
"$P" explorar24.py "$w" "$w/visor"
node test_visor24.js "$w/visor/Laboratorio.html"
"$P" exportar24.py "$w" "$w/visor/Resultados.csv"
alt="$w/revisionLuz"
mkdir -p "$alt/confirmacion"
cp "$w/mixture.joblib" "$w/evidence.joblib" "$alt/"
"$P" -c 'import json,sys; print(json.dumps(dict(radius=json.load(open(sys.argv[1]))["radius"])))' "$w/luz.json" > "$alt/angular.json"
"$P" muestreo24.py "$w/luz.joblib" "$w/confirmacion/clips" "$alt/confirmacion/cache"
"$P" lector24.py "$alt" confirmacion "$alt/confirmacion.jsonl"
"$P" revisar_luz.py "$w" "$w/revisionLuz.json"
