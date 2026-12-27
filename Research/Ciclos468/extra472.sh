#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
export CAP_CPU=8 CAP_RENDER=10 CAP_COLOR=2
bash simularExtra472.sh render
"$P" -Bu extension472.py optica &
opt=$!
bash simularExtra472.sh capture
"$P" -Bu extension472.py registro &
reg=$!
bash simularExtra472.sh profiles
"$P" -Bu extension472.py medir
wait "$reg"
wait "$opt"
