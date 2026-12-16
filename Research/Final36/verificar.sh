#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$base/r34"; shasum -a 256 -c "$espacio/congelado34.sha256" "$espacio/replica34.sha256")
(cd "$base/r35"; shasum -a 256 -c "$tejido/congelado35.sha256")
(cd "$work"; shasum -a 256 -c "$cola/congelado36.sha256")
"$p" pruebas36.py
