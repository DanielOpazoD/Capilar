#!/bin/bash
# Reconstruir en otra copia con los artefactos anteriores hasta 36.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
if test -e "$work/politica.json"; then
    echo "Hay una política local. Puede comprobarla con verificar.sh." >&2
    exit 1
fi
mkdir -p "$work"
export NCPU="${NCPU:-6}"
shasum -a 256 -c codigo37.sha256
(cd "$base/r36"; shasum -a 256 -c "$cola/congelado36.sha256")
"$p" banco37.py desarrollo mesetaDev
"$p" entrenar37.py
"$p" pasado37.py
"$p" base37.py desarrollo mesetaDev
"$p" combinar37.py desarrollo mesetaDev
"$p" fijar37.py
./sellar.sh
"$p" banco37.py examen mesetaTest tension
"$p" integridad37.py
"$p" base37.py examen mesetaTest tension
"$p" combinar37.py examen mesetaTest tension
"$p" evaluar37.py
"$p" historico37.py
"$p" evaluar37.py --historico
"$p" auditoria37.py
"$p" tiempo37.py
"$p" pruebas37.py
