#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
b="$base/r30"
d="${1:-$base/r31-replica}"
mkdir "$d"
d="$(cd "$d" && pwd)"
out="${2:-$d/salidas}"
./simular.sh "$d"
"$p" formar31.py "$b" "$d" testigo pareado escala
"$p" elegir31.py "$b" "$d"
./congelar.sh "$d"
"$p" seguimiento31.py "$d"
"$p" ventana31.py "$d"
./ventanas.sh "$d"
for op in entrenar calibrar; do
  "$p" evaluar_adaptacion31.py "$b" "$d" "$op" "$out" "$d"
done
(cd "$d" && shasum -a 256 mezcla31.joblib comparacionL.json ajuste31.json > adaptacion31.sha256)
./verificar.sh "$d" "$out" --replica
"$p" comprobar31.py coste "$b" "$d" "$out"
