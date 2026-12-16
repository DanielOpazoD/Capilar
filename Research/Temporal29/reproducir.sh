#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
g="${1:-$root/build/r29-replica}"
mkdir "$g"
g="$(cd "$g" && pwd)"
out="${2:-$g/salidas}"
mkdir -p "$out"
sets=(ritmos orientar intervalo lentos camaras29 habitual29)
for op in video cache; do "$p" banco29.py "$g" "$z" "$op" "${sets[@]}"; done
"$p" preparar29.py "$g" "$h" "${sets[@]}"
for op in video cache leer; do "$p" inverso29.py "$g" "$h" "$op"; done
for kind in base pares masa; do
    "$p" aprender29.py "$g" "$h" "$kind" x 2701
    if [[ "$kind" != base ]]; then "$p" aprender29.py "$g" "$h" "$kind" prior 2701; fi
done
"$p" aprender29.py "$g" "$h" pares plain 2702
"$p" doble29.py "$g" "$h"
"$p" cola29.py "$g" "$h" entrenar orientar intervalo lentos camaras29 habitual29 inverso
for s in orientar intervalo lentos camaras29 habitual29 inverso; do "$p" leer29.py "$g" "$s"; done
"$p" calibrar29.py "$g" ajustar
"$p" calibrar29.py "$g" intervalo
./congelar.sh "$g"
"$p" calibrar29.py "$g" predecir lentos camaras29 habitual29 inverso
for op in video cache leer; do "$p" variable29.py "$g" "$h" "$op"; done
for op in video cache leer; do "$p" inicio29.py "$g" "$h" "$op"; done
for op in video cache leer; do "$p" sensor29.py "$g" "$h" "$op"; done
./verificar.sh "$g" "$out" --replica
