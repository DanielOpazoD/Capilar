#!/bin/bash
# Verificar sin entrenar ni volver a extraer MP4.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work" && shasum -a 256 -c "$tejido44/congelado44.sha256")
(cd "$work/fija" && shasum -a 256 -c "$tejido44/congeladoC44.sha256")
(cd "$evidencia43" && shasum -a 256 -c codigo43.sha256)
shasum -a 256 -c codigo44.sha256 codigoC44.sha256 codigoS44.sha256 informe44.sha256
"$p" resumen44.py
cmp datos/Resultados44.json "$work/Resultados44.json"
"$p" -m unittest -v pruebas44
"$p" informe44.py
./interfaz.sh
