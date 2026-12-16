#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$color41"; shasum -a 256 -c codigo41.sha256 codigoS41.sha256)
(cd "$base/r41"; shasum -a 256 -c "$color41/congelado41.sha256" "$color41/salvaguarda41.sha256")
shasum -a 256 -c codigo42.sha256
for file in datos/*.json;do
    cmp "$file" "$work/$(basename "$file")"
done
"$p" -m unittest -v pruebas42
