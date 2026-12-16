#!/bin/bash
# Nueva copia local con artefactos hasta Capilar 37 y sin pesos de Capilar 38.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
if test -e "$work/politica.json" || test -d "$work/pesos"; then
    echo "Hay un lector local. Para comprobarlo use verificar.sh." >&2
    exit 1
fi
mkdir -p "$work"
export NCPU="${NCPU:-6}"
shasum -a 256 -c codigo38.sha256
(cd "$base/r36"; shasum -a 256 -c "$cola/congelado36.sha256")
(cd "$base/r37"; shasum -a 256 -c "$lento/congelado37.sha256")
"$p" banco38.py curso ajuste
"$p" datos38.py
"$p" entrenar38.py
"$p" fase38.py
"$p" comparador38.py ajuste
"$p" lecturas38.py ajuste dev37
"$p" fijar38.py
./sellar.sh
"$p" banco38.py examen reto
"$p" integridad38.py
"$p" comparador38.py examen reto
"$p" lecturas38.py examen reto examen37
"$p" evaluar38.py
"$p" evaluar38.py --historico
"$p" escala38.py
"$p" auditoria38.py
"$p" tiempo38.py
"$p" replica38.py
"$p" horizontes38.py
"$p" pares38.py
"$p" pruebas38.py
"$p" informe38.py "$work/Capilar38.html" --datos "$work"
