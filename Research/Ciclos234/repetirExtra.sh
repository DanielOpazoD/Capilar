#!/bin/bash
# Ejecutar desde Research/Ciclos234 en una copia de trabajo nueva.
set -euo pipefail
test ! -e ../../build/ciclos234/extra || { echo 'Ya existen datos de esta prueba.' >&2; exit 1; }
set +u
. ./entorno.sh
(
    cd banco
    . ./entorno.sh
    export PYTHONPATH="$D:$PYTHONPATH"
    cd ..
    # Replicar el nombre del sello original sin ocultar el módulo homónimo de la serie 81.
    generator=$(mktemp -d ../temporal234.XXXXXX)
    trap 'rm -f "$generator"/{concordancia.py,Concordancia.md,Sello.json,SelloExtra.json}; rmdir "$generator"' EXIT
    cp consenso234.py "$generator/concordancia.py"
    cp Concordancia.md Sello.json SelloExtra.json "$generator/"
    for k in 173 estres; do
        "$P" -B "$generator/concordancia.py" "$k"
        "$P" -B lotes.py "$k"
    done
    "$P" -B separarExtra.py
)
P="${P:-$PWD/../../build/r63/verificar/.venv/bin/python}"
"$P" -B pruebaExtra.py
"$P" -B verExtra.py
