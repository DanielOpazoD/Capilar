#!/bin/bash
set -e
cd "$(dirname "$0")"
source ./entorno.sh
export CAP_RENDER=9 CAP_CPU=10 CAP_COLOR=2
bash simularExtra478.sh render
"$P" -Bu extension478.py optica &
opt=$!
"$P" -Bu extension478.py mapa &
geo=$!
bash simularExtra478.sh capture
bash simularExtra478.sh profiles
wait "$opt"
wait "$geo"
"$P" -Bu extension478.py preparar
