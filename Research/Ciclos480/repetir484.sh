#!/bin/bash
set -e
cd "$(dirname "$0")"
source ./entorno.sh
export CAP_RENDER=10 CAP_CPU=12 CAP_COLOR=2
bash simularRepeticion484.sh render
"$P" -Bu repeticion484.py optica &
opt=$!
(
    "$P" -Bu repeticion484.py mapa
    "$P" -Bu lote480.py 484 repeticion
) &
geo=$!
bash simularRepeticion484.sh capture
bash simularRepeticion484.sh profiles
wait "$opt"
"$P" -Bu repeticion484.py preparar
wait "$geo"
"$P" -Bu combinar483.py prepare repeticion
"$P" -Bu combinar483.py infer repeticion
