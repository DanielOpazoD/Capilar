#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$base/r36"; shasum -a 256 -c "$cola/congelado36.sha256")
(cd "$base/r37"; shasum -a 256 -c "$lento/congelado37.sha256")
(cd "$base/r38"; shasum -a 256 -c "$prolongado/congelado38.sha256")
(cd "$work"; shasum -a 256 -c "$anclaje/congelado39.sha256"; shasum -a 256 -c "$anclaje/sesgoB39.sha256")
for item in codigo39 codigoB39 codigoC39; do
    shasum -a 256 -c "$item.sha256"
done
for item in datos/*.json; do
    cmp "$item" "$work/$(basename "$item")"
done
"$p" pruebas39.py
