#!/bin/bash
# Ejecutar con el entorno del laboratorio y los MP4 / modelos previos disponibles.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export NCPU="${NCPU:-6}"
dev=(forma30 elige30 seleccion31 curso desarrollo)
replay=(mezcla31 final31 camara31 habitual31 negativos31)
mkdir -p "$work"
"$p" extraer33.py "${dev[@]}"
"$p" series33.py extraer "${dev[@]}"
"$p" series33.py base elige30 seleccion31 desarrollo
"$p" simular33.py aprende elige calibra
"$p" preparar33.py aprende elige calibra
"$p" formar33.py
"$p" dilatar33.py formar
predict() {
    "$p" inferir33.py "$@"
    "$p" dilatar33.py "$@"
}
predict elige desarrollo elige30 seleccion31 calibra
"$p" elegir33.py --cerrar
(cd "$work"; shasum -a 256 *.pt politica33.json > ejecucion.sha256)
"$p" simular33.py examen reto lento
"$p" preparar33.py examen reto lento
"$p" extraer33.py "${replay[@]}"
"$p" series33.py extraer "${replay[@]}"
"$p" series33.py base "${replay[@]}"
predict examen reto lento "${replay[@]}"
"$p" auditar33.py examen lento
"$p" evaluar33.py nuevo hist fino
"$p" simular33.py contraste ajuste confirma
"$p" preparar33.py contraste ajuste confirma
"$p" contraste33.py formar
predict ajuste
"$p" contraste33.py elegir
"$p" codec33.py
predict confirma codec
"$p" contraste33.py confirmar
"$p" ruido33.py
"$p" posterior33.py
"$p" coste33.py
