#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
for g in "$@"; do
 export SERIE="$g"
 case "$g" in
    control|replica) count=48;;
    lentos) count=32;;
    pausa) count=24;;
    *) exit 2;;
 esac
 for k in {1..250};do
   if [[ -e "$B556/$g/render.log" ]] && [[ $(wc -l <"$B556/$g/render.log") -eq "$count" ]];then break;fi
   sleep 10
 done
 (( k<250 ))
 if [[ "$PASO" = 'mascaras' ]]; then
   MASKS=${MASKS:-3} bash generar555.sh masks >"$B556/$g/masks.log" 2>&1
 else
   CPU=${CPU:-4} "$P" -Bu campos552.py "$g" >"$B556/$g/camera.log" 2>&1
   "$P" -Bu matrices552.py "$g" >"$B556/$g/maps.log" 2>&1
 fi
 echo "$g $PASO"
done
