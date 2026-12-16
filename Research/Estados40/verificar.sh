#!/bin/bash
# Comprueba el lector ya formado y los resultados locales. No entrena ni modifica el banco.
set -eu
cd "$(dirname "$0")"
export PYTHON="${PYTHON:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
(cd "$base/r36"; shasum -a 256 -c "$cola/congelado36.sha256")
(cd "$base/r37"; shasum -a 256 -c "$lento/congelado37.sha256")
(cd "$base/r38"; shasum -a 256 -c "$prolongado/congelado38.sha256")
(cd "$base/r39"; shasum -a 256 -c "$anclaje/congelado39.sha256")
(cd "$work"; shasum -a 256 -c "$estados/congelado40.sha256"; shasum -a 256 -c "$estados/congeladoB40.sha256"; shasum -a 256 -c "$estados/congeladoC40.sha256")
for item in codigo40 codigoB40 codigoC40; do
    shasum -a 256 -c "$item.sha256"
done
for item in datos/*.json; do
    cmp "$item" "$work/$(basename "$item")"
done
"$p" pruebas40.py -v
