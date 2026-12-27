#!/bin/bash
set -e
cd "$(dirname "$0")"
source ./entorno.sh
export CAP_RENDER=6 CAP_CPU=8 CAP_COLOR=2
bash simularExtra484.sh render
"$P" -Bu extension484.py optica &
opt=$!
"$P" -Bu extension484.py mapa &
geo=$!
bash simularExtra484.sh capture
bash simularExtra484.sh profiles
wait "$opt"
wait "$geo"
"$P" -Bu lote480.py 484 extra
"$P" -Bu extension484.py preparar
