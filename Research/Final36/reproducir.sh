#!/bin/bash
# Ejecutar desde una copia con los artefactos de formación hasta 35.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
if test -e "$work/politica.json"; then
    echo "Política local existente. Para verificarla, ejecute verificar.sh." >&2
    exit 1
fi
export NCPU="${NCPU:-6}" VECLIB_MAXIMUM_THREADS=1
"$p" escenarios36.py elige examen
"$p" preparar36.py elige examen
"$p" integridad36.py
"$p" datos36.py
"$p" entrenar36.py
"$p" entrenar_causal36.py
"$p" banco36.py elige
"$p" fijar36.py
(cd "$work"; shasum -a 256 pesos/*.pt politica.json > congelado36.sha256)
"$p" referencia36.py elige examen
"$p" banco36.py examen
"$p" adicionales36.py estres demora
"$p" contrastes36.py estres demora
"$p" evaluar36.py
"$p" desglose36.py
"$p" probar_secuencia36.py
"$p" revisar_parada36.py
"$p" tiempo36.py
"$p" pruebas36.py
