#!/bin/bash
# En una copia nueva del laboratorio, con señales y pesos locales hasta 39.
set -eu
cd "$(dirname "$0")"
export PYTHON="${PYTHON:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
if test -e "$work"; then
    echo "Ya existe build/r40. Para comprobar el modelo local ejecuta verificar.sh." >&2
    exit 1
fi
export NCPU="${NCPU:-7}"
mkdir -p "$work"
(cd "$base/r39"; shasum -a 256 -c "$anclaje/congelado39.sha256")
for item in codigo40 codigoB40 codigoC40; do shasum -a 256 -c "$item.sha256"; done
"$p" aprender40.py formar escuela
"$p" datos40.py curso formar escuela
"$p" entrenar40.py
"$p" desarrollo40.py
"$p" inferir40.py ajuste riesgo
./sellar.sh
"$p" extraer40.py examen dificil pares
"$p" inferir40.py examen dificil pares
"$p" evaluar40.py
"$p" comprobar40.py pares relectura
"$p" calibrarB40.py --fijar
(cd "$work"; shasum -a 256 politicaB.json > "$estados/congeladoB40.sha256")
"$p" replica40.py
"$p" inferir40.py replica estres gemelos
"$p" evaluarB40.py
"$p" comprobarB40.py
"$p" atribuir40.py
"$p" fijarC40.py
(cd "$work"; shasum -a 256 politicaC.json > "$estados/congeladoC40.sha256")
"$p" contraste40.py
"$p" evaluarC40.py
"$p" comprobarC40.py
"$p" pruebas40.py
"$p" informe40.py
