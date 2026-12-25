#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
orig=$PWD
mkdir -p ../../../outputs
out=$(cd ../../../outputs && pwd)
name=Capilar-528-532
git -C ../.. archive --prefix="$name/" --format=zip --output="$out/$name.zip" "${1:-HEAD}" Research/Ciclos528
unzip -tq "$out/$name.zip"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos528"
unset PYTHONPATH
"$P" -B evaluar532.py
"$P" -B perdidas532.py
"$P" -B validar532.py
"$P" -B -m unittest pruebas532
"$P" -B panel532.py
for f in Evaluacion532.json Resultados532.json Perdidas532.json Comparacion532.csv Capilar532.html;do cmp "$orig/$f" "$f";done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
