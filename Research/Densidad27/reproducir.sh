#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
z="${1:-../../build/r27-replica}"
w=../../build/r26
a=../../build/r24
b=../../build/r25
out="${2:-$z/salidas}"
p="${PYTHON:-python3}"
export PYTHON="$p" PYTHONPATH="$PWD:$w/py:$PWD/../Temporal26:$PWD/../Temporal25:$PWD/../Optica24:$PWD/../Optica23:$PWD/../Curva22:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
(cd ../.. && shasum -a 256 -c Research/Temporal26/congelado.sha256)
mkdir "$z"
mkdir -p "$z/rgb" "$out"
"$p" escenas27.py "$z" "$a" estudio margen examen
"$p" interferencia27.py "$z" "$a"
"$p" extraer27.py "$z" "$w" aprender luces contraste cruzados auditoria
"$p" extraer27.py "$z" "$z" estudio
"$p" -c 'import campo26,sys; from pathlib import Path; a=Path(sys.argv[1]); campo26.cache(a/"rgb","estudio",a)' "$z"
"$p" auditor27.py "$z" "$w" cruzados auditoria
for s in margen examen interferencia; do ./preparar.sh "$z" "$w" "$b" "$s"; done
"$p" evidencia27.py "$z" "$w"
for v in x plain prior; do "$p" entrenar27.py "$z" "$w" "$v"; done
./puntuar.sh "$z" "$w" "$out"
"$p" focos27.py "$z" "$a" focos umbral reto
"$p" preparar27b.py "$z" "$w" "$b" umbral reto
"$p" fuente27.py "$z" estudio focos umbral reto examen interferencia
"$p" veto27.py "$z" fit
(cd "$z" && shasum -a 256 fuente.joblib > congeladoB.sha256)
"$p" testigo27.py "$z" "$a" "$b" "$w"
"$p" conjunto27.py "$z" examen interferencia reto visibilidad
./verificar.sh "$z" "$out" --replica
