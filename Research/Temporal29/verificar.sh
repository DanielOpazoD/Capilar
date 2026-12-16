#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
g="${1:-$root/build/r29}"
out="${2:-$g/salidas}"
mkdir -p "$out"
(cd "$root" && shasum -a 256 -c Research/Temporal26/congelado.sha256)
for file in congelado{,B}.sha256; do (cd "$z" && shasum -a 256 -c "$here/../Densidad27/$file"); done
for file in congelado{,B,C}.sha256; do (cd "$h" && shasum -a 256 -c "$here/../Adaptacion28/$file"); done
(cd "$g" && shasum -a 256 -c congelado29.sha256)
"$p" pruebas29.py
"$p" diagnostico29.py "$h" "$out"
"$p" reloj29.py "$h" "$out"
"$p" evaluar29.py "$g" "$h" "$out"
"$p" gemelos29.py "$out"
"$p" evaluar_variable29.py "$g" "$h" "$out"
"$p" evaluar_inicio29.py "$g" "$h" "$out"
"$p" evaluar_sensor29.py "$g" "$h" "$out"
"$p" auditoria29.py "$out"
"$p" probar_video29.py "$g" "$h"
if [[ "${3:-}" != '--replica' ]]; then
  cmp "$g/congelado29.sha256" congelado29.sha256
  for name in desarrollo selector29 modelo29; do cmp "$g/$name.json" "datos/$name.json"; done
  for name in Diagnostico Reloj Resultados Gemelos DosFases InicioComun Auditoria Sensor; do
    file=$(printf '%s' "$name" | tr '[:upper:]' '[:lower:]')
    cmp "$out/$name.json" "datos/$file.json"
  done
fi
"$p" visor29.py "$g" "$out"
node test_visor29.js "$out/Capilar.html"
echo "Verificación completada."
