#!/bin/bash
# Requiere los bancos históricos y pesos locales. No hace consultas externas.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
shasum -a 256 -c codigo42.sha256
"$p" banco42.py
"$p" variantes42.py --preparar
"$p" desarrollo42.py
"$p" variantes42.py
"$p" evaluar42.py
"$p" comprobar42.py
"$p" ruido42.py
"$p" informe42.py
./verificar.sh
