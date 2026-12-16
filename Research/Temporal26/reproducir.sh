#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w="${1:?Se necesita una carpeta de trabajo nueva}"
a="${2:-../../build/r24}"
b="${3:-../../build/r25}"
P="${PYTHON:-python3}"
if [[ -e "$w" ]]; then echo "La carpeta de salida ya existe" >&2; exit 1; fi
export PYTHONPATH="$PWD:$PWD/../Temporal25:$PWD/../Optica24:$PWD/../Optica23:$PWD/../Curva22:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for f in "$a"/{angular.json,mixture.joblib,evidence.joblib,pose.joblib} "$b"/{senal,temporal}.joblib; do
    test -s "$f" || { echo "Falta $f" >&2; exit 1; }
done
"$P" pruebas26.py
mkdir -p "$w"
for s in piloto aprender calibrar prueba externo; do "$P" banco26.py "$w" "$s"; done
"$P" observar26.py "$w" "$a"
"$P" campo26.py "$w" piloto aprender calibrar prueba externo
"$P" referencia26.py "$w" "$b" piloto calibrar prueba externo
for seed in 2601 2602 2603; do "$P" entrenar26.py "$w" "$seed"; done
"$P" entrenar26.py "$w" 2601 --libre
"$P" nulos26.py "$w" "$a"
"$P" lector26.py "$w" train piloto calibrar prueba externo
"$P" replica26.py "$w" "$a" "$b"
"$P" espectral26.py "$w" aprender piloto calibrar prueba externo contraste umbral replica
for seed in 2601 2602 2603; do "$P" entrenar26.py "$w" "$seed" --espectral; done
"$P" luces26.py "$w" "$a"
for seed in 2601 2602 2603; do "$P" duracion26.py "$w" "$seed"; done
"$P" camaras26.py "$w" "$a" "$b"
"$P" espectral26.py "$w" camaras
"$P" evidencia26.py "$w"
"$P" respuesta26.py "$w" "$a" "$b" camaras replica piloto calibrar prueba externo
"$P" sensores26.py "$w" "$a" "$b"
"$P" espectral26.py "$w" sensores
"$P" desafio26.py "$w" "$a" "$b"
"$P" cruzados26.py "$w" "$a" "$b"
for seed in 2601 2602 2603; do "$P" duracion26.py "$w" "$seed" --sin-pares; done
./verificar.sh "$w" "$a" "$w/salidas" --generar
