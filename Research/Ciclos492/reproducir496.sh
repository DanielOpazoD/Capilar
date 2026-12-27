#!/bin/bash
# Requiere el repositorio completo y las cachés indicadas en Reproducir.md.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
mkdir -p "$Z16"
export OPENCV_FFMPEG_THREADS=1
"$P" -B -c 'from lector496 import verify; verify()'
tags=(desarrollo examen replica extra)
bash simular496.sh render
: > "$Z16/profiles.log"
for tag in "${tags[@]}"; do
    bash simular496.sh capture "$tag"
    bash simular496.sh profiles "$tag" | tee -a "$Z16/profiles.log"
done
"$P" -B auditar496.py
"$P" -B colisiones496.py
bash lotes496.sh
# La calibración incluida se mantiene congelada para repetir la evaluación.
"$P" -Bu evidencia495.py "${tags[@]}"
"$P" -Bu evaluar496.py
"$P" -Bu verificar496.py
"$P" -Bu retardo496.py
"$P" -Bu casos496.py
"$P" -Bu referencia496.py
"$P" -Bu actualizar496.py
"$P" -Bu paridad496.py
"$P" -Bu panel496.py
"$P" -B -m unittest pruebas492 pruebas493 pruebas494 pruebas495 pruebasPersistencia496 pruebasBanco496 pruebas496
