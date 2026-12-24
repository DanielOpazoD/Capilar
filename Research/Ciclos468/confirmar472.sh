#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
export CAP_CPU=12 CAP_RENDER=10 CAP_COLOR=2
bash simularConfirmacion472.sh render
"$P" -Bu confirmacion472.py optica &
opt=$!
bash simularConfirmacion472.sh capture
"$P" -Bu confirmacion472.py registro &
reg=$!
bash simularConfirmacion472.sh profiles
"$P" -Bu confirmacion472.py medir
wait "$reg"
wait "$opt"
