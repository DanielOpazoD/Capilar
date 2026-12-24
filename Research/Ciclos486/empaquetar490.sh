#!/bin/bash
# Archivar únicamente los fuentes y resultados de investigación de la serie.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
mkdir -p ../../../outputs
out=$(cd ../../../outputs && pwd)
name=Capilar-486-490
git -C ../.. archive --format=zip --prefix="$name/" --output="$out/$name.zip" "${1:-HEAD}" \
 Research/Ciclos486 Research/Ciclos444/metricas448.py Research/Ciclos456/metricas460.py \
 Research/Ciclos456/datos458.py Research/Ciclos456/rastreo459.py Research/Ciclos462/reposo463.py \
 Research/Ciclos468/metricas472.py Research/Ciclos468/datos470.py Research/Ciclos474/metricas478.py \
 Research/Ciclos474/Sello478.json Research/Ciclos474/SelloRevision478.sha256 Research/Ciclos474/datos476.py \
 Research/Ciclos474/revision478.py Research/Ciclos474/verificar478.py Research/Ciclos474/politica478.py \
 Research/Ciclos474/contacto474.py Research/Ciclos474/oculto475.py \
 Research/Ciclos480/{HuellaBanco484.json,Sello484.json,SelloRevision484.sha256,lector484r.py,recentrar481.py,revision484.py,politica484.py,datos483.py,metricas484.py,fijo484.py}
unzip -tq "$out/$name.zip"
orig=$PWD
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos486"
export PYTHONPATH=../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480
mkdir -p "$Z15"
"$P" -B evaluar490.py --recalcular > "$Z15/replay.log"
"$P" -B especificidad490.py >> "$Z15/replay.log"
"$P" -B verificar490.py >> "$Z15/replay.log"
"$P" -B limites490.py >> "$Z15/replay.log"
"$P" -B pruebas490.py
"$P" -B panel490.py
for f in Resultados490.json Especificidad490.json Comparacion490.csv Revision490.json Revision490.csv Limites490.json Capilar490.html;do
    cmp "$orig/$f" "$f"
done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
