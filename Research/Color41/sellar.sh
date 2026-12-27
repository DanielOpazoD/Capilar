#!/bin/bash
# Fijar los pesos y la regla antes del primer examen. No se renueva un sello existente.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
test ! -e congelado41.sha256
mkdir -p datos
cp "$work"/{desarrollo,politica,formacion}.json datos/
(cd "$work"; shasum -a 256 politica.json pesos/color-*.pt) > congelado41.sha256
shasum -a 256 Plan.md entorno.sh Capilar41.command analizar41.py banco41.py cromatico41.py datos41.py \
  entrenar41.py evaluar41.py fijar41.py gemelos41.py incertidumbre41.py inferir41.py perfil41.py \
  politica41.py red41.py referencia41.py registros41.py comprobar41.py > codigo41.sha256
