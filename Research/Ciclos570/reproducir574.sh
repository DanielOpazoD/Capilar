#!/bin/bash
# Uso local en una copia nueva, en macOS Apple Silicon con Xcode. No usa red ni cobra servicios.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for d in swift574 retos574 luz574; do
  if [ -e "$B/$d" ]; then
    echo "El banco $d ya existe. Usa otra copia del proyecto para no sobrescribirlo."
    exit 1
  fi
done
mkdir -p "$B"
"$P" -B -c 'from inferir573 import load; [load(i) for i in range(16)]'
"$P" -B entradas573.py
bash nativo574.sh "$B/swift574"
"$P" -B directa573.py --banco
"$P" -B producir573.py ensayo cambio swift
"$P" -B cerrar573.py
bash validar574.sh "$B/retos574"
"$P" -B replica574.py replica adversa nativa
bash luz574.sh "$B/luz574"
"$P" -B luz574.py
"$P" -B diferencial574.py
"$P" -B evaluar574.py
"$P" -B visor574.py
"$P" -B -m unittest pruebas572 pruebas574
