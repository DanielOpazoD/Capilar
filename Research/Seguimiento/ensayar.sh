#!/bin/bash
# Desde un clon con historial y un entorno activo con NumPy, SciPy y OpenCV.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
mkdir -p build
d=$(mktemp -d "$root/build/seguimiento.XXXXXX")
echo "$d"
mkdir -p "$d"/{antes,nuevo,base,fijo,laboratorio}
git archive ebdfd77 | tar xf - -C "$d/base"
git archive 16206dd | tar xf - -C "$d/fijo"
export THREADS="${THREADS:-5}"
unset CAPILAR_REFERENCE_215 CAPILAR_AUDIT EXPORT SUBSET
cd "$d"
base="$d/base/build/Pulp.app/Contents/MacOS/Pulp"
fijo="$d/fijo/build/Pulp.app/Contents/MacOS/Pulp"
for v in base fijo; do "./$v/bench21.sh"; done
for name in desarrollo detalle prueba pareado; do
  python3 fijo/Research/Seguimiento/escenas.py "$name"
  if [[ "$name" != "pareado" ]]; then
    BENCH="$base" DEST="$d/antes" python3 fijo/Research/Pulp/runner.py "$name"
  fi
  BENCH="$fijo" DEST="$d/nuevo" CAPILAR_AUDIT=1 python3 fijo/Research/Pulp/runner.py "$name"
done
(
  cd fijo
  swiftc -O -whole-module-optimization Sources/{Signal,Stability,Spatial,FollowUp,Context}.swift Research/Seguimiento/Senales.swift -o "$d/laboratorio/lab"
  for mode in cuatro tres menor mayor; do
    "$d/laboratorio/lab" --"$mode" >"$d/laboratorio/$mode.csv"
  done
  ./Research/Estabilidad/laboratorio.sh
  cmp Research/Estabilidad/resultados/laboratorio.csv build/estabilidad/laboratorio.csv
)
# La regresión histórica se reproduce a partir de las ejecuciones del commit 2.1.7.
if [[ "${1:-}" == "--historico" ]]; then
  mkdir -p historico/{build,datos}
  for option in --regresion --nuevos; do
    log="$d/historico/${option}.log"
    ./base/Research/Motores/ensayar.sh "$option" > "$log"
    group=$(head -n 1 "$log")
    if [[ "$option" == --regresion ]]; then
      old="$group/base/build/estabilidad"
      groups=(banco8 sala8 campo8 adversos grabacion confirmacion cortes)
      pred="$group/regresion"
    else
      groups=(banco9 contextos)
      pred="$group/actual"
    fi
    for name in "${groups[@]}"; do
      if [[ "$option" == --nuevos ]]; then sourcePath="$group/build"
      elif [[ "$name" == *8 ]]; then sourcePath="$old/origen/build"
      else sourcePath="$old/build"; fi
      cp "$sourcePath/$name.csv" "$pred/$name.jsonl" historico/datos/
      python3 - "$sourcePath" "$name" <<'PY'
from pathlib import Path
import json,sys
folder,name=sys.argv[1:]
paths=[str(Path(folder)/name/(r['id']+'.mp4')) for r in
       map(json.loads,open('historico/datos/'+name+'.jsonl')) if 'seconds'in r]
Path('historico/build/'+name+'.list').write_text('\n'.join(paths))
PY
      (cd historico; BENCH="$fijo" DEST="$d/nuevo" CAPILAR_AUDIT=1 python3 "$d/fijo/Research/Pulp/runner.py" "$name")
    done
  done
fi
python3 "$root/Research/Seguimiento/evaluar.py" "$d"
python3 "$root/Research/Seguimiento/descomponer.py" "$d"
python3 "$root/Research/Seguimiento/informe.py" "$d/resultados" "$d/Seguimiento-T90.html"
