#!/bin/bash
set -eo pipefail
. ./entorno.sh
export PYTHONPATH="$D:$PYTHONPATH"
# El registro puede solaparse con la generación de MP4.
if ! mkdir "$W/inferencia.lock" 2>/dev/null; then
  for i in {1..1440}; do
    if [[ -e "$W/173/Lecturas.json" && -e "$W/deriva/Lecturas.json" && -e "$W/estres/Lecturas.json" ]]; then exit 0; fi
    sleep 5
  done
  exit 1
fi
trap 'rmdir "$W/inferencia.lock"' EXIT
for t in 173 deriva estres;do
 "$P" -Bu preparar.py "$t" >"$W/preparar-$t.log" 2>&1 &
 jobs215="$jobs215 $!"
done
for j in $jobs215;do wait $j;done
