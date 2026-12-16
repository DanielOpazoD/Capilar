#!/bin/bash
# Verificar los artefactos de la ejecución original sin volver a entrenar.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work"; shasum -a 256 -c "$piloto/congelado33.sha256")
"$p" pruebas33.py
