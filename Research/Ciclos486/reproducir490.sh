#!/bin/bash
# Requiere el repositorio y los bancos históricos completos. Reutiliza los pesos locales.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
mkdir -p "$Z15"
"$P" -B -c "from lector490 import verify; from verificar490 import verify_revision; verify(); verify_revision()"
tags=(desarrollo examen replica extra)
bash simular490.sh render
: > "$Z15/profiles.log"
for tag in "${tags[@]}";do
    bash simular490.sh capture "$tag"
    bash simular490.sh profiles "$tag" | tee -a "$Z15/profiles.log"
done
"$P" -B auditar490.py
"$P" -B colisiones490.py
"$P" -B huellaBanco490.py
bash lotes490.sh
"$P" -Bu observar490.py zonas "${tags[@]}"
"$P" -Bu observar490.py unir "${tags[@]}"
"$P" -Bu evaluar490.py
"$P" -Bu especificidad490.py
"$P" -Bu verificar490.py
"$P" -Bu limites490.py
"$P" -Bu paridad490.py
"$P" -Bu panel490.py
"$P" -B -m unittest pruebas487 pruebas488 pruebas489 pruebasBanco490 pruebas490
