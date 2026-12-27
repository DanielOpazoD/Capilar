# Repetir la evaluación local

Se usaron Apple Silicon, Swift con Xcode, FFmpeg con x264 y x265, Python 3.12, OpenCV, NumPy 2.5.5, SciPy y scikit-learn 1.10.0. Desde la raíz del repositorio, en bash con el entorno Python activo, los comandos usan directorios nuevos. Los videos no se versionan.

```bash
set -euo pipefail
D="$PWD/Research/Cruce20"
P=$(python3 -c 'import sys;print(sys.executable)')
W=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 THREADS=5
unset CAPILAR_REFERENCE_215 PULP_DIAG CAPILAR_PAUSAS FUENTES_ALTA
PYTHONPATH="$D" "$P" - <<'PY'
import json, entrenar
from regla import FILE
m, X=entrenar.fit()
print(X.shape)
assert entrenar.export(m,X)==json.loads(FILE.read_text())
PY
bash "$D/verificar.sh" "$W"
for seed in 3931000041 3941000041
do
  folder="$W/$seed"
  mkdir "$folder"
  bash "$D/compilar.sh" "$folder"
  (
    cd "$folder"
    "$P" "$D/generar.py" "$seed"
    "$P" "$D/procesar.py" original hevc h264
    "$P" "$D/evaluar.py" "$seed" > resumen.json
    "$P" "$D/verificar.py" "$W/Verificar.app/Contents/MacOS/Verificar" original hevc h264
  )
done
bash iPhone/prueba-mac.sh
```

El entrenamiento utiliza dos archivos históricos de Color16 y Cifras17 y el paquete sintético `historico17.json.gz`. La función `pack()` en `datos.py` solo sirve para regenerar este último si se conservan las corridas originales de Cifras17. La reserva 2.1.5 permanece excluida.

La generación comprueba que las marcas temporales de presentación se mantienen en cada copia. Swift recibe solo los videos. El evaluador Python une los resultados con las referencias después de inferir, comprueba las semillas y exige el mismo orden de filas. El campo `pasa` refleja los criterios numéricos del lote. Se exige aparte que el verificador Swift de la aplicación coincida con la referencia en cada lectura. Una discrepancia interrumpe la prueba.

Los resultados de referencia usan las salidas de la aplicación previa para fijar la línea de base. Al repetir ahora el ensayo, `Probe.swift` invoca explícitamente el selector de Fuentes19 para calcular esa misma columna. `Verificar.swift` vuelve a decodificar cada video con lectura y compara retirada, T90, categoría principal, decisión anterior, concordancia y ampliación. También comprueba que el panel equivale a la unión de ambos selectores. Los rechazos iniciales quedan contabilizados en el evaluador. Las diferencias de codificador o plataforma pueden cambiar el color decodificado.

La tabla interactiva se genera solo con Python y los dos resúmenes guardados en el repositorio. Puede abrirse sin conexión.

```bash
python3 Research/Cruce20/informe.py /tmp/Capilar-Resultados.html
open /tmp/Capilar-Resultados.html
```

## Comprobaciones de esta ejecución

El modelo reentrenado coincidió con el JSON incluido. El verificador reprodujo las 398 lecturas del primer lote y las 437 del segundo, incluidos los intervalos. Coincidieron los cinco controles RGB y los cinco MP4 de paridad ejecutados en Mac. También pasaron los casos unitarios con tres zonas, dos zonas, pausa a cada lado, pausa distante y un vector incompleto. Se probaron las 48 combinaciones de filtros de la tabla. Se verificó la firma local de macOS y se comparó el archivo del modelo con la compilación genérica de iOS sin firma. No se instaló esta versión en un teléfono.
