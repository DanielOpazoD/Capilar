#!/bin/bash
# Prueba en una carpeta vacía, sin acceder a fotogramas de entrenamiento.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
base="$PWD"
out="$(cd ../../../outputs && pwd)"
name=Capilar-558-562
git -C ../.. archive --prefix="$name/" --format=zip --output="$out/$name.zip" HEAD \
  Research/Ciclos558 Research/Ciclos552 Research/Ciclos546 Research/Huella545/'*.py' \
  Research/Ciclos540/'*.py' Research/Ciclos540/{Contacto541.npz,Desarrollo544.json,Plan544.md,Criterios544.md,Sello544.json,Rojo542.npy,nube} \
  Research/Ciclos534/{Arboles538.npz,decision538.py,diagnostico538.py,identidad538.py,inferir537.py,lector538.py,malla535.py,metricas538.py,optica538.py,rutas538.py,sensor534.py,train537.py} \
  Research/Ciclos528/{optica528.py,tejido529.py}
unzip -tq "$out/$name.zip"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos558"
export PYTHONPATH="../Ciclos552:../Ciclos546:../Huella545:../Ciclos540:../Ciclos528:../Ciclos534"
"$P" -Bu repetir562.py
"$P" -Bu compararR562.py tabla
"$P" -Bu informar562.py
"$P" -Bu exportar562.py
"$P" -Bu separacion562.py
"$P" -B -c 'from compararR562 import manifest,S,C,digest; import json; assert manifest()==json.loads(S.read_text()) and digest(S)==json.loads(C.read_text())["sello"]'
for f in Resultados562.json ResultadosR562.json Informacion562.json Separacion562.json Tomas562.csv Comparacion562.csv; do cmp "$base/$f" "$f"; done
unzip -oq "$out/$name.zip" -d "$out"
for f in Capilar562.html Tomas562.csv Comparacion562.csv;do cp "$f" "$out/$f";done
ls -lh "$out/$name.zip"
