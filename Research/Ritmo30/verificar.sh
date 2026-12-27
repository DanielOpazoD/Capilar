#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
b="${1:-$base/r30}"
v="${2:-$base/r30b}"
out="${3:-$b/verificado}"
manifest="$here"
if [[ "${4:-}" == "--replica" ]]; then manifest="$b"; fi
mkdir -p "$out"
(cd "$root" && shasum -a 256 -c Research/Temporal26/congelado.sha256)
for f in congelado{,B}.sha256; do (cd "$base/r27" && shasum -a 256 -c "$here/../Densidad27/$f"); done
for f in congelado{,B,C}.sha256; do (cd "$base/r28" && shasum -a 256 -c "$here/../Adaptacion28/$f"); done
(cd "$base/r29" && shasum -a 256 -c "$here/../Temporal29/congelado29.sha256")
for f in congelado30.sha256 compacta.sha256 brillo30.sha256; do
  (cd "$b" && shasum -a 256 -c "$manifest/$f")
done
"$p" -m unittest pruebas_plan30 pruebas30
"$p" identidad30.py "$b"
"$p" diagnostico30.py "$base/r29" "$out/diagnostico.json"
"$p" evaluar30.py "$b" "$out" "$manifest"
"$p" auditar30.py "$b" "$out"
"$p" contraste30.py "$v" verificar "$b"
"$p" examenB30.py "$b" "$v" "$out" "$manifest"
"$p" auditar30.py segunda "$out"
"$p" resumen30.py "$out"
"$p" probar_archivo30.py "$b" "$v" "$out"
cp "$b/coste30.json" "$out/Coste.json"
"$p" visor30.py "$b" "$out"
node test_visor30.js "$out"
if [[ "$manifest" == "$here" ]]; then
  for f in diagnostico Resultados Retirada Comprobacion Resumen; do cmp "$out/$f.json" "datos/$f.json"; done
  for f in modelo30 seleccion30 brillo30 integridad30; do cmp "$b/$f.json" "datos/$f.json"; done
  cmp "$v/integridad30.json" datos/integridadB30.json
fi
echo 'Evaluación verificada.'
