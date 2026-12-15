#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
base="$PWD/Research/Segmenta/final"
shasum -a 256 -c Research/Segmenta/integridad.sha256 >build/integridad215.log
python3 Research/Segmenta/verificar.py
if [[ $# == 0 ]];then exit 0;fi
if [[ $# -ne 2 || ( "$1" != "--reserva" && "$1" != "--historico" ) ]];then
 echo 'Indica --reserva y el ZIP de 1740 vídeos o --historico y el ZIP de 23270 vídeos.';exit 1
fi
file=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
work=$(mktemp -d "$PWD/build/motor215.XXXXXX")
echo "$work"
./bench21.sh
root=$PWD
if [[ "$1" == '--reserva' ]]; then
 manifest="$base/reserva.sha256";labels="$base/reserva214";groups=(banco5 sala5 campo5)
else
 manifest="$root/Research/Optica/videos.sha256";labels="$root/Research/Optica/final"
 groups=($(PYTHONPATH=Research/Optica python3 -c 'from balance import BATCH; print(*BATCH)'))
fi
mkdir -p "$work"/{build,actual}
(cd "$work/build";unzip -q "$file";shasum -a 256 -c "$manifest" >huellas.log)
for group in "${groups[@]}";do cp "$labels/$group.csv" "$work/build";done
(cd "$work";export PYTHONPATH="$root/Research/Pulp";CAPILAR_REFERENCE_215=1 BENCH="$root/build/Pulp.app/Contents/MacOS/Pulp" DEST="$work/actual" THREADS="${THREADS:-4}" python3 "$root/Research/Pulp/runner.py" "${groups[@]}")
if [[ "$1" == '--reserva' ]];then
 # Verificar cada predicción, incluidos los rechazos y las coordenadas.
 for group in "${groups[@]}"; do
  cmp "$work/actual/$group.jsonl" "$base/reserva215/$group.jsonl"
 done
 python3 Research/Segmenta/resumen.py "$work/actual" "$labels" "$labels"
 for part in cambios resumen; do cmp "$work/actual/reserva-$part.csv" "$base/reserva215/reserva-$part.csv";done
else
 python3 Research/Segmenta/comparar.py "$work/actual" completo
 for part in cambios resumen;do cmp "$work/actual/historico-$part.csv" "$base/historico-$part.csv";done
fi
echo 'Comparación y recuentos coinciden.'
