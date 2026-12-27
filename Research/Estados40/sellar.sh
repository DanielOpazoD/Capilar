#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
"$p" fijar40.py --fijar
mkdir -p datos
for f in desarrollo politica formacion; do cp "$work/$f.json" datos/; done
(cd "$work"; shasum -a 256 pesos/*.pt politica.json) > congelado40.sha256
shasum -a 256 aprender40.py banco40.py extraer40.py datos40.py desarrollo40.py entrenar40.py red40.py representacion40.py perfil40.py inferir40.py politica40.py fijar40.py analizar40.py metricas40.py evaluar40.py > codigo40.sha256
