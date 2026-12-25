#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
orig=$PWD
out=$(cd ../../../outputs && pwd)
name=Capilar-534-538
git -C ../.. archive --prefix="$name/" --format=zip --output="$out/$name.zip" "${1:-HEAD}" Research/Ciclos534 Research/Ciclos528/{optica528.py,tejido529.py}
unzip -tq "$out/$name.zip"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos534"
export PYTHONPATH="../Ciclos528"
for n in 0 1 2 3; do test -s "ejemplo/error$n.png"; done
"$P" -B -m unittest pruebas538
"$P" -B evaluar538.py &
mainpid=$!
"$P" -B confirmar538.py &
secondpid=$!
"$P" -B reto538.py &
thirdpid=$!
wait "$mainpid"
wait "$secondpid"
wait "$thirdpid"
"$P" -B panel538.py
for f in Decisiones538.json Resultados538.json Confirmacion538.json VetoVecinos538.json Comparacion538.csv Capilar538.html;do cmp "$orig/$f" "$f";done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
