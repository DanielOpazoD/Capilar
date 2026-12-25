#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
base=$PWD
out=$(cd ../../../outputs && pwd)
name=Capilar-545
git -C ../.. archive --prefix="$name/" --format=zip --output="$out/$name.zip" HEAD Research/Huella545 Research/Ciclos540/'*.py' Research/Ciclos540/{Contacto541.npz,Desarrollo544.json,Plan544.md,Criterios544.md,Sello544.json,Rojo542.npy,nube} Research/Ciclos534/{Arboles538.npz,decision538.py,diagnostico538.py,identidad538.py,inferir537.py,lector538.py,malla535.py,metricas538.py,optica538.py,rutas538.py,sensor534.py,train537.py} Research/Ciclos528/{optica528.py,tejido529.py}
unzip -tq "$out/$name.zip"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Huella545"
export PYTHONPATH="../Ciclos540:../Ciclos528:../Ciclos534"
"$P" -B -m unittest pruebas545
"$P" -B evaluar545.py
"$P" -B confirmar545.py
"$P" -B panel545.py
for f in Confirmacion545.csv Confirmacion545.json Mediciones545.csv Resultados545.json Capilar545.html;do cmp "$base/$f" "$f";done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
