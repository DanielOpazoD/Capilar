#!/bin/bash
# Repetir la evaluación local con los mismos parámetros y los bancos históricos de 40 a 42.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work" && shasum -a 256 -c "$evidencia43/congelado43.sha256")
shasum -a 256 -c codigo43.sha256 replica43.sha256 final43.sha256 informe43.sha256
"$p" banco43.py escuela examen
"$p" preparar43.py
"$p" mapas43.py
"$p" mapas43.py examen43
"$p" suave43.py
"$p" entradas43.py
"$p" entradas43.py examen43 suave
"$p" diferencias43.py
"$p" diferencias43.py examen43 suave
"$p" contrafactual43.py
"$p" examen43.py
"$p" senales43.py
"$p" verificar_video43.py
"$p" replica43.py
"$p" examen43.py replica
"$p" verificar_video43.py replica
"$p" confirmacion43.py
"$p" prueba_final43.py
./verificar.sh
