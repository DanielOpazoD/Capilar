#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$base/r36"; shasum -a 256 -c "$cola/congelado36.sha256")
(cd "$base/r37"; shasum -a 256 -c "$lento/congelado37.sha256")
(cd "$base/r38"; shasum -a 256 -c "$prolongado/congelado38.sha256")
(cd "$base/r39"; shasum -a 256 -c "$anclaje/congelado39.sha256")
(cd "$base/r40"; shasum -a 256 -c "$estados/congelado40.sha256"; shasum -a 256 -c "$estados/congeladoC40.sha256")
(cd "$work"; shasum -a 256 -c "$color41/congelado41.sha256")
(cd "$work"; shasum -a 256 -c "$color41/salvaguarda41.sha256")
shasum -a 256 -c codigo41.sha256 codigoS41.sha256
for item in datos/*.json;do
    cmp "$item" "$work/$(basename "$item")"
done
"$p" -m unittest -v pruebas41 pruebasS41
