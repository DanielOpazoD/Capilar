#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
b="$base/r30"
d="${1:-$base/r31}"
out="${2:-$d/verificado}"
manifest="$here"
if [[ "${3:-}" == "--replica" ]]; then manifest="$d"; fi
mkdir -p "$out"
(cd "$root" && shasum -a 256 -c Research/Temporal26/congelado.sha256)
(cd "$b" && shasum -a 256 -c "$here/../Ritmo30/congelado30.sha256")
for f in congelado31.sha256 adaptacion31.sha256; do (cd "$d" && shasum -a 256 -c "$manifest/$f"); done
"$p" -m unittest pruebas_plan30 pruebas30 pruebas31
"$p" datos31.py "$d" "$b"
"$p" ancla31.py "$b" "$out/ancla.json"
"$p" evaluar31.py "$b" "$d" "$out" "$manifest"
"$p" evaluar_larga31.py "$b" "$d" "$out" "$manifest"
"$p" evaluar_adaptacion31.py "$b" "$d" evaluar "$out" "$manifest"
"$p" comprobar31.py verificar "$b" "$d" "$out"
"$p" visor31.py "$d" "$out"
node probar_visor31.js "$out"
if [[ "$manifest" == "$here" ]]; then
  for f in identidad modelo31 seleccion31 ajuste31 comparacionL; do cmp "$d/$f.json" "datos/$f.json"; done
  for f in ancla Resultados Ventanas Adaptacion; do cmp "$out/$f.json" "datos/$f.json"; done
fi
echo 'Ronda de estabilidad verificada'
