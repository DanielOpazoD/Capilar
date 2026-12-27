#!/bin/bash
# Comprobar los artefactos originales de la ejecución.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$base/r34"; shasum -a 256 -c "$espacio/congelado34.sha256" "$espacio/replica34.sha256")
(cd "$work"; shasum -a 256 -c "$tejido/congelado35.sha256" "$tejido/sombra35.sha256" "$tejido/tinte35.sha256")
"$p" pruebas35.py
