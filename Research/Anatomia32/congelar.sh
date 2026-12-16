#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
shasum -a 256 build/r24/pose.joblib build/r30/{directa,local,ritmo,tardia}.pt build/r30/modelo30.json \
  build/r31/{pareado,escala}.pt build/r31/modelo31.json build/r32/{partes32.pt,reloj32.pt,politica32.json} \
  Research/Anatomia32/{Plan.md,banco32.py,escena32.py,seguir32.py,inferir32.py,red32.py,serie32.py,reloj32.py,evaluar32.py} \
  Research/Curva22/{leer,extraer,campo}.py Research/Ritmo30/{observar30,senal30,red30,predecir30}.py \
  Research/Estabilidad31/{reloj31,predecir31,formar31}.py > build/r32/congelado32.sha256
