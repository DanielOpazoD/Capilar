#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
h="${1:-$r/build/r28-replica}"
mkdir "$h"
h="$(cd "$h" && pwd)"
out="${2:-$h/salidas}"
mkdir -p "$out"
all=(aprende ajuste escala ciego cambio general)
for mode in video cache; do
  "$p" banco28.py "$h" "$r/build/r24" "$mode" "${all[@]}"
done
"$p" lectores28.py "$h" "$z" "${all[@]}"
for source in transferir28.py iluminacion28.py; do
  "$p" "$source" "$h" "$h" "${all[@]}"
  "$p" "$source" "$h" "$z" visibilidad reto
  "$p" "$source" "$h" "$w" cruzados auditoria
done
"$p" transferir28.py "$h" "$z" examen interferencia umbral
"$p" "$j/fuente27.py" "$h" aprende escala ciego cambio general
for view in plain x; do
  for seed in 2701 2702; do "$p" expertos28.py "$h" "$z" "$view" "$seed"; done
done
"$p" detector28.py "$h"
"$p" datos28.py "$h" "$z" ajuste visibilidad reto cruzados auditoria escala
for region in 0 1; do
  for seed in 2817 2818; do "$p" relojes28.py "$h" "$region" "$seed"; done
done
"$p" veto28.py "$h" "$z"
"$p" selector28.py "$h" "$z"
./congelar.sh "$h"
"$p" puntuar28.py "$h" "$z" ciego cambio general

for mode in video cache leer; do "$p" replica28.py "$h" "$z" "$mode" recalibrar contraste28 habitual; done
"$p" contexto28.py "$h" "$z" entrenar
(cd "$h" && shasum -a 256 contexto.joblib modeloB.json > congeladoB.sha256)
"$p" contexto28.py "$h" "$z" predecir
for mode in video cache leer; do "$p" destellos28.py "$h" "$z" "$mode" destellos repuntes; done
"$p" transitorios28.py "$h" "$z" entrenar
(cd "$h" && shasum -a 256 pulso.joblib > congeladoC.sha256)
"$p" transitorios28.py "$h" "$z" predecir
for mode in video cache leer; do "$p" recuperacion28.py "$h" "$z" "$mode"; done
"$p" limpiar28.py "$h" "$z"
"$p" replicar_final28.py "$h" "$z"
./verificar.sh "$h" "$out" --replica
