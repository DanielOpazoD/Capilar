#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
export CAP_CPU=8 CAP_RENDER=10 CAP_COLOR=2
bash simularExtra460.sh render
"$P" -Bu adicional460.py optica &
opt=$!
bash simularExtra460.sh capture
"$P" -Bu adicional460.py registro &
reg=$!
bash simularExtra460.sh profiles
"$P" -Bu adicional460.py medir
wait "$reg"
wait "$opt"
