#!/bin/bash
# Verificar la ronda registrada sin volver a entrenar ni abrir material personal.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$color41" && shasum -a 256 -c codigo41.sha256 codigoS41.sha256)
(cd "$base/r41" && shasum -a 256 -c "$color41/congelado41.sha256" "$color41/salvaguarda41.sha256")
(cd "$pausas42" && shasum -a 256 -c codigo42.sha256)
(cd "$work" && shasum -a 256 -c "$evidencia43/congelado43.sha256")
shasum -a 256 -c codigo43.sha256 replica43.sha256 final43.sha256 informe43.sha256
"$p" -m unittest -v pruebas43
"$p" exploracion43.py
cmp datos/Exploracion43.json "$work/Exploracion43.json"
"$p" resumen43.py
cmp datos/Resultados43.json "$work/Resultados43.json"
"$p" informe43.py
./interfaz.sh
