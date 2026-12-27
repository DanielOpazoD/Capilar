#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
h="${1:-$r/build/r28}"
out="${2:-$h/salidas}"
mkdir -p "$out"
(cd "$r" && shasum -a 256 -c Research/Temporal26/congelado.sha256)
(cd "$z" && shasum -a 256 -c "$j/congelado.sha256" && shasum -a 256 -c "$j/congeladoB.sha256")
for file in congelado{,B,C}.sha256; do
  (cd "$h" && shasum -a 256 -c "$file")
  if [[ "${3:-}" != '--replica' ]]; then cmp "$file" "$h/$file"; fi
done
"$p" pruebas28.py
for script in evaluar28 confirmar28 evaluar_destellos28 validar28; do
  "$p" "$script.py" "$h" "$z" "$out"
done
"$p" resumen28.py "$h" "$out"
"$p" proyeccion28.py "$h" "$out"
"$p" permutar28.py "$h" "$out"
"$p" probar_video28.py "$h" "$z"
if [[ "${3:-}" != '--replica' ]]; then
  for name in modelo modeloB; do cmp "$h/$name.json" "datos/$name.json"; done
  for name in Resultados Confirmacion Destellos Correccion Permutaciones Proyeccion Resumen; do
    file=$(printf '%s' "$name" | tr '[:upper:]' '[:lower:]')
    cmp "$out/$name.json" "datos/$file.json"
  done
fi
"$p" visor28.py "$h" "$out"
node test_visor28.js "$out/Capilar.html"
echo "Verificación finalizada."
