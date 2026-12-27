#!/bin/bash
# Ejecutar en el entorno original con todos los resultados locales.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work"; shasum -a 256 -c "$espacio/congelado34.sha256" "$espacio/replica34.sha256")
test -s "$work/replica.json"
"$p" pruebas34.py
