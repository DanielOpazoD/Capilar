#!/bin/bash
# Reentrenamiento completo en un clon con los pesos previos. No sustituir el examen guardado.
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
out="${1:-$root/../outputs/Replica-32}"
if [[ -e "$work" || -e "$out" ]]; then
  echo 'Usa un clon con build/r24, r26, r30 y r31 disponibles y sin build/r32, o verifica la corrida existente con verificar.sh.' >&2
  exit 1
fi
mkdir -p "$work" "$out"
"$p" escena32.py "$work" entrenar
"$p" red32.py "$work"
"$p" banco32.py "$work" desarrollo curso
"$p" inferir32.py "$work" desarrollo
"$p" serie32.py "$work" desarrollo curso
"$p" reloj32.py "$work"
bash congelar.sh
"$p" escena32.py "$work" examinar
"$p" banco32.py "$work" examen intruso transferencia factorial solo_vecino
"$p" inferir32.py "$work" desarrollo examen intruso transferencia factorial solo_vecino
"$p" evaluar32.py "$work" "$out" desarrollo examen intruso transferencia factorial solo_vecino
"$p" contraste32.py "$out"
"$p" movimiento32.py "$out"
"$p" testigo32.py "$work"
"$p" banco_b32.py "$work"
"$p" verificar_b32.py "$work" "$out"
"$p" resultados32.py "$out"
"$p" soporte32.py "$work" "$out"
if [[ -f "$root/../outputs/Capilar-31/Mediciones.csv" ]]; then
  "$p" auditar32.py "$base/r31" "$root/../outputs/Capilar-31/Mediciones.csv" "$out"
fi
