#!/bin/bash
# Archivar únicamente los fuentes y resultados de investigación de la serie.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
mkdir -p ../../../outputs
out=$(cd ../../../outputs && pwd)
name=Capilar-498-502
git -C ../.. archive --format=zip --prefix="$name/" --output="$out/$name.zip" "${1:-HEAD}" \
 Research/Ciclos498 Research/Ciclos492 Research/Ciclos486/{Sello490.json,SelloControl490.sha256,correccion486.py,especificidad490.py,politica490.py,metricas490.py,rutas490.py} \
 Research/Ciclos444/metricas448.py Research/Ciclos456/metricas460.py \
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
cd "$tmp/$name/Research/Ciclos498"
export PYTHONPATH=../Ciclos492:../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480:../Ciclos486
mkdir -p "$Z17"
"$P" -B evaluar502.py --recalcular --red > "$Z17/replay.log"
"$P" -B auditoriaFinal502.py >> "$Z17/replay.log"
"$P" -B errores499.py >> "$Z17/replay.log"
"$P" -B -m unittest pruebasResidual498 pruebas502 pruebasContrastes501
"$P" -B panel502.py
"$P" -B separacion502.py >> "$Z17/replay.log"
for f in Resultados502.json Comparacion502.csv Revision502.csv Separacion502.json Referencia502.json Errores499.json Errores499.csv Capilar502.html;do
    cmp "$orig/$f" "$f"
done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
