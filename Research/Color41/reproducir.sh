#!/bin/bash
# Se requieren los bancos y pesos históricos locales de 32 a 40.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export NCPU="${NCPU:-6}"
if test -e "$work/politica.json"; then
    echo 'Se conserva el modelo congelado. Ejecutando la verificación local.'
    exec ./verificar.sh
fi
mkdir -p "$work"
"$p" banco41.py
"$p" gemelos41.py
"$p" datos41.py
"$p" entrenar41.py
"$p" referencia41.py examen dificil replica estres nuevo limite
"$p" "$estados/inferir40.py" "$work/nuevo" "$work/limite" "$work/pausa"
"$p" inferir41.py preparar examen dificil pares replica estres gemelos nuevo limite pausa
"$p" inferir41.py inferir examen dificil pares replica estres gemelos nuevo limite pausa
"$p" fijar41.py elegir
"$p" fijar41.py calibrar
if test -e congelado41.sha256; then
    (cd "$work"; shasum -a 256 -c "$color41/congelado41.sha256") || {
        echo 'Entrenamiento distinto del registrado. No se abre el examen bajo el sello original.'
        exit 1
    }
else
    ./sellar.sh
fi
"$p" salvaguarda41.py
if test -e salvaguarda41.sha256; then
    (cd "$work"; shasum -a 256 -c "$color41/salvaguarda41.sha256")
else
    ./sellarS.sh
fi
"$p" evaluar41.py
"$p" evaluarS41.py 41S 41C
"$p" comprobar41.py pares relectura
"$p" comprobarS41.py
"$p" causa41.py
"$p" informe41.py
"$p" exportar41.py
