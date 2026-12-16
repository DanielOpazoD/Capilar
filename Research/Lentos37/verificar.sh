#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$base/r36"; shasum -a 256 -c "$cola/congelado36.sha256")
(cd "$work"; shasum -a 256 -c "$lento/congelado37.sha256")
shasum -a 256 -c codigo37.sha256
for kind in politica desarrollo integridad resultado historico auditoria; do
    cmp "datos/$kind.json" "$work/$kind.json"
done
"$p" pruebas37.py
