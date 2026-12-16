#!/bin/bash
# Ejecutar en otra copia del proyecto con los bancos y pesos locales hasta la ronda 38.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
if test -e "$work/politica.json" || test -e "$work/arboles.npz" || test -e "$work/sesgo.json"; then
    echo "Ya hay un modelo. Use verificar.sh para comprobarlo." >&2
    exit 1
fi
mkdir -p "$work"
export NCPU="${NCPU:-6}"
(cd "$base/r36"; shasum -a 256 -c "$cola/congelado36.sha256")
(cd "$base/r37"; shasum -a 256 -c "$lento/congelado37.sha256")
(cd "$base/r38"; shasum -a 256 -c "$prolongado/congelado38.sha256")
for item in codigo39 codigoB39 codigoC39; do shasum -a 256 -c "$item.sha256"; done
"$p" banco39.py formar riesgo
"$p" observar39.py curso formar ajuste riesgo
"$p" entrenar39.py
"$p" historico39.py
"$p" intermedio39.py ajuste riesgo anterior
"$p" fijar39.py
./sellar.sh
"$p" banco39.py prueba borde
"$p" integridad39.py
"$p" comparador39.py prueba borde
"$p" intermedio39.py prueba borde
"$p" evaluar39.py
"$p" ensayar39.py
"$p" calibrarB39.py
"$p" medirB39.py ajuste riesgo
"$p" escalasB39.py ajuste riesgo
"$p" desarrolloB39.py
./sellarB.sh
"$p" replica39.py
"$p" integridadB39.py
"$p" medirB39.py replica estres
"$p" escalasB39.py replica estres
"$p" evaluarB39.py
"$p" ensayarB39.py B
"$p" desarrolloC39.py
./sellarC.sh
"$p" bancoC39.py
"$p" integridadB39.py C
"$p" evaluarC39.py
"$p" ensayarB39.py C
"$p" pruebas39.py
"$p" publicar39.py "$work/informe" --local
