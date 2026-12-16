#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
out="${1:-$root/../outputs/Capilar-32}"
(cd "$root" && shasum -a 256 -c Research/Anatomia32/congelado32.sha256 && shasum -a 256 -c Research/Anatomia32/previa32.sha256)
"$p" -W error::RuntimeWarning -m unittest pruebas_plan30 pruebas30 pruebas31 pruebas32
"$p" resultados32.py "$out"
"$p" contraste32.py "$out"
for f in Auditoria31 examen intruso transferencia Contraste Testigo Resumen Soporte; do
  cmp "datos/$f.json" "$out/$f.json"
done
"$p" grafico32.py "$work" "$out"
"$p" visor32.py "$work" "$out"
if node -e 'require.resolve("playwright-core")' 2>/dev/null; then
  node probar_visor32.js "$out/Capilar32.html"
else
  echo 'Visor sin probar en Chrome. Para ejecutar esta parte hace falta playwright-core en NODE_PATH.'
fi
