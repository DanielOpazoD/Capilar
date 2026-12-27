# Repetir el ensayo local

Se requiere un Mac Apple Silicon, Xcode completo, FFmpeg con libx264 y un Python 3.12 con las dependencias de Factores15 y SciPy. Usar un directorio nuevo. Los videos generados ocupan varios GB. No hay que conectar un teléfono, firmar ni subir archivos.

Desde la raíz del repositorio, en bash o zsh y con el entorno Python activo, ejecutar los bloques en orden.

```bash
set -euo pipefail
R=$PWD
D="$R/Research/Local18"
W=$(mktemp -d)
P=$(python3 -c 'import sys;print(sys.executable)')
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 THREADS=5
unset CAPILAR_TIMING CAPILAR_AUDIT CAPILAR_REFERENCE_215 PULP_DIAG CAPILAR_PAUSAS
mkdir "$W/baseline"
git archive b9945a2 Sources Resources iPhone/App/PhoneAnalysis.swift | tar -x -C "$W/baseline"
bash "$D/compilar.sh" "$W/baseline" "$W/base18"
bash "$D/compilar.sh" "$R" "$W/seguro18"
bash iPhone/prueba-mac.sh
cd "$W"
"$P" "$D/generar.py"
bash "$D/bordes.sh"
swiftc -parse-as-library -O -suppress-warnings "$D/Pistas.swift" -o Pistas
./Pistas build/*/*.mp4 > pistas.csv
./Pistas bordes/*.mp4 > bordes.csv
```

Se comparan 1.600 salidas completas con la referencia congelada. Los otros 2.800 casos amplían la evaluación del selector. El proceso de análisis no recibe las etiquetas. La huella SHA-256 del CSV cubre todos los cuadros de una medición. Si hay veto se compara el CSV interno y se conserva el rechazo. Una excepción distinta de un rechazo conocido interrumpe el lote.

```bash
old="$W/base18.app/Contents/MacOS/Bench"
new="$W/seguro18.app/Contents/MacOS/Bench"
"$P" "$D/lote.py" "$old" antes lenta_a lenta_b general
"$P" "$D/lote.py" "$new" despues lenta_a lenta_b general lenta_{c..i}
"$P" "$D/evaluar.py" > resultados.json
"$old" bordes/*.mp4 > control.jsonl
"$new" bordes/*.mp4 > cambio.jsonl
cmp control.jsonl cambio.jsonl
for name in lenta_d lenta_g; do
  "$P" "$D/reflejos.py" "$new" "$name" > "reflejo-$name.json"
done
CAPILAR_AUDIT=1 "$new" bordes/*.mp4 build/lenta_a/0264.mp4 \
  $(awk -F, 'NR>1 && $5>$6 && i++%20==0 {print "build/"$1"/"$2".mp4"}' pistas.csv) > rutas.jsonl
```

Una vez detenidos los demás ensayos, medir los tiempos y la memoria en seis rondas alternando el orden de ambas versiones. La primera toma de calentamiento de cada ejecución se excluye del tiempo. Se usa la mediana de las medias por ronda. La memoria es el máximo de la huella del proceso que informa `/usr/bin/time -l`. Consultar también los tiempos por video para detectar regresiones concretas.

```bash
"$P" "$D/tiempo.py" > tiempos.json
printf '%s\n' "$W"
```

El modo de auditoría lee la pista y evalúa directamente el clip SDR para registrar la caché y los votos. Los resultados principales y los tiempos usan la misma entrada de análisis que la app. Los ensayos con videos locales adicionales se excluyen de los resultados sintéticos y de los pasos de reproducción.
