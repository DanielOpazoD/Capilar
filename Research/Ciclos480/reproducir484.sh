#!/bin/bash
# Requiere las dependencias históricas del repositorio y espacio para vídeos y cachés.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
mkdir -p "$Z14"
bash simular484.sh render
: > "$Z14/profiles.log"
for tag in desarrollo examen replica; do
    bash simular484.sh capture "$tag"
    bash simular484.sh profiles "$tag" | tee -a "$Z14/profiles.log"
done
bash lotes484.sh
"$P" -Bu lote480.py 484 desarrollo examen replica
for tag in desarrollo examen replica; do
    "$P" -Bu historico484.py "$tag"
done
"$P" -Bu combinar483.py prepare desarrollo examen replica
"$P" -Bu combinar483.py infer desarrollo examen replica
"$P" -Bu evaluar484.py
bash extra484.sh
"$P" -Bu combinar483.py prepare extra
"$P" -Bu combinar483.py infer extra
"$P" -Bu verificar484.py extra
bash repetir484.sh
"$P" -Bu verificar484.py repeticion
"$P" -Bu paridad484.py
"$P" -Bu paridad484r.py
"$P" -Bu fijo484.py
"$P" -Bu panel484.py
"$P" -B -m unittest pruebas480 pruebas482 pruebas483 pruebasBanco484 pruebas484
