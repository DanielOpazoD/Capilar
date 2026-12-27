#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
export CAP_CPU=8 CAP_RENDER=10 CAP_COLOR=2
bash simularExtra466.sh render
"$P" -Bu extension466.py optica &
opt=$!
bash simularExtra466.sh capture
"$P" -Bu extension466.py registro &
reg=$!
bash simularExtra466.sh profiles
"$P" -Bu extension466.py medir
wait "$reg"
wait "$opt"
