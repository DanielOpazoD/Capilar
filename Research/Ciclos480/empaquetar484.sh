#!/bin/bash
# Exportar únicamente programas, pesos, informes y observaciones simuladas.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
out=$(cd ../../../outputs && pwd)
name=Capilar-480-484
git -C ../.. archive --format=zip --prefix="$name/" --output="$out/$name.zip" "${1:-HEAD}" \
 Research/Ciclos480 Research/Ciclos444/metricas448.py Research/Ciclos456/metricas460.py \
 Research/Ciclos456/datos458.py Research/Ciclos456/rastreo459.py Research/Ciclos462/reposo463.py \
 Research/Ciclos468/metricas472.py Research/Ciclos468/datos470.py Research/Ciclos474/metricas478.py \
 Research/Ciclos474/Sello478.json Research/Ciclos474/SelloRevision478.sha256 Research/Ciclos474/datos476.py \
 Research/Ciclos474/revision478.py Research/Ciclos474/verificar478.py Research/Ciclos474/politica478.py \
 Research/Ciclos474/contacto474.py Research/Ciclos474/oculto475.py
unzip -tq "$out/$name.zip"
orig=$PWD
tmp=$(mktemp -d)
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos480"
export PYTHONPATH=../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474
"$P" -B metricas484.py > "$Z14/replay.log"
"$P" -B verificar484.py >> "$Z14/replay.log"
"$P" -B fijo484.py >> "$Z14/replay.log"
"$P" -B pruebas484.py
"$P" -B panel484.py
for f in Resultados484.json Confirmacion484.json Verificacion484.json Seguimiento484.csv Capilar484.html SoloTiempo484.json; do
    cmp "$orig/$f" "$f"
done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
