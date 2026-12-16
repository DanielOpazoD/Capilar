#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
b="${1:-$base/r30-replica}"
v="${2:-$base/r30b-replica}"
mkdir "$b"
mkdir "$v"
b="$(cd "$b" && pwd)"
v="$(cd "$v" && pwd)"
out="${3:-$b/salidas}"
train=(estudio aprende destellos ritmos orientar forma30)
test=(mezcla30 habitual30 final30 camara30 negativos30)
./simular.sh "$b"
"$p" senal30.py "$b" "${train[@]}" elige30 cal30 "${test[@]}"
"$p" referencia30.py "$b" elige30 "${test[@]}"
"$p" perfil30.py "$b" "${train[@]}" entrenar elige30 cal30 "${test[@]}"
"$p" nulos30.py "$b"
for k in directa tardia local ritmo; do "$p" formar30.py "$b" "$k"; done
"$p" elegir30.py "$b" elegir
"$p" elegir30.py "$b" calibrar
./congelar.sh "$b"
"$p" compacta30.py "$b"
(cd "$b" && shasum -a 256 compacta.pt > compacta.sha256)
"$p" brillo30.py "$b"
(cd "$b" && shasum -a 256 brillo30.joblib brillo30.json > brillo30.sha256)
./segunda.sh "$v" "$b"
"$p" coste30.py "$b" "$b/coste30.json"
./verificar.sh "$b" "$v" "$out" --replica
