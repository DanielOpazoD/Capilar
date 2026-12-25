#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
for p in "$@";do
 export PANEL="$p"
 mkdir -p "$B/$p"
 if [[ ${FASE:-render} == masks ]];then
  count=40; if [[ "$p" == b* ]]; then count=64; fi; if [[ "$p" == suave ]];then count=24;fi
  until [[ -f "$B/$p/render.log" && $(wc -l < "$B/$p/render.log") -eq $count ]];do sleep 5;done
  bash generar558.sh masks > "$B/$p/masks.log" 2>&1
 else
  bash generar558.sh render > "$B/$p/render.log" 2>&1
 fi
 echo "$p listo"
done
