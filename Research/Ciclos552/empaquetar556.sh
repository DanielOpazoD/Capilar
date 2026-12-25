#!/bin/bash
# Prueba en una carpeta vacía, sin acceder a fotogramas de entrenamiento.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
base="$PWD"
out="$(cd ../../../outputs && pwd)"
name=Capilar-552-556
git -C ../.. archive --prefix="$name/" --format=zip --output="$out/$name.zip" HEAD \
  Research/Ciclos552 Research/Ciclos546 Research/Huella545/'*.py' \
  Research/Ciclos540/'*.py' Research/Ciclos540/{Contacto541.npz,Desarrollo544.json,Plan544.md,Criterios544.md,Sello544.json,Rojo542.npy,nube} \
  Research/Ciclos534/{Arboles538.npz,decision538.py,diagnostico538.py,identidad538.py,inferir537.py,lector538.py,malla535.py,metricas538.py,optica538.py,rutas538.py,sensor534.py,train537.py} \
  Research/Ciclos528/{optica528.py,tejido529.py}
unzip -tq "$out/$name.zip"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos552"
export PYTHONPATH="../Ciclos546:../Huella545:../Ciclos540:../Ciclos528:../Ciclos534"
"$P" -Bu verificacion556.py
"$P" -Bu evaluar556.py
"$P" -Bu balance556.py
"$P" -Bu comparar556.py
"$P" -Bu contraste556.py
"$P" -Bu panel556.py
for f in Resultados556.json Tomas556.csv Balance556.json Replica556.json Replica556.csv Contraste556.json Capilar556.html;do cmp "$base/$f" "$f";done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
