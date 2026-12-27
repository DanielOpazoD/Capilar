#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
export CAP_RENDER=${CAP_RENDER:-10}
for g in "$@";do
 export SERIE="$g"
 mkdir -p "$B556/$g"
 bash generar555.sh render >"$B556/$g/render.log" 2>&1
 echo "$g render completo"
done
