#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
for p in rA rB;do
 export PANEL="$p"
 mkdir -p "$B/$p"
 if [[ ${FASE:-render} == masks ]];then
   until [[ -f "$B/$p/render.log" && $(wc -l < "$B/$p/render.log") -eq 48 ]];do sleep 4;done
   MASKS=3 bash generarR562.sh masks > "$B/$p/masks.log" 2>&1
 else
   CAP_RENDER=8 bash generarR562.sh render > "$B/$p/render.log" 2>&1
 fi
 echo "$p listo"
done
