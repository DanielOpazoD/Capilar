#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
orig=$PWD
out=$(cd ../../../outputs && pwd)
name=Capilar-540-544
git -C ../.. archive --prefix="$name/" --format=zip --output="$out/$name.zip" "${1:-HEAD}" Research/Ciclos540 Research/Ciclos534/{Arboles538.npz,decision538.py,diagnostico538.py,identidad538.py,inferir537.py,lector538.py,malla535.py,metricas538.py,optica538.py,rutas538.py,sensor534.py,train537.py} Research/Ciclos528/{optica528.py,tejido529.py}
unzip -tq "$out/$name.zip"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos540"
export PYTHONPATH="../Ciclos528:../Ciclos534"
"$P" -B sellar544.py
"$P" -B -m unittest pruebas544
"$P" -B evaluar544.py
"$P" -B panel544.py
for f in Comparacion544.csv Resultados544.json Capilar544.html;do cmp "$orig/$f" "$f";done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
