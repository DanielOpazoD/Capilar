#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$base/r36"; shasum -a 256 -c "$cola/congelado36.sha256")
(cd "$base/r37"; shasum -a 256 -c "$lento/congelado37.sha256")
(cd "$work"; shasum -a 256 -c "$prolongado/congelado38.sha256")
shasum -a 256 -c codigo38.sha256
for kind in politica desarrollo integridad resultado historico escala auditoria replica pares horizontes; do
    cmp "datos/$kind.json" "$work/$kind.json"
done
"$p" pruebas38.py
