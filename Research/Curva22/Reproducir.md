# Laboratorio local de Capilar 22

Python 3.12 con NumPy, SciPy, scikit-learn, joblib, threadpoolctl y OpenCV con FFmpeg. Para generar películas se utilizaron FFmpeg, FFprobe y los codificadores x264 y x265. La referencia 21 requiere macOS con Apple Silicon y Xcode. Node permite comprobar las 256 vistas. Ejecutar en bash desde la raíz del repositorio con el entorno de Python activo. No cargar modelos serializados de terceros.

## Describir una toma local

La orientación de desarrollo es vertical con las puntas hacia arriba. El descriptor de laboratorio escribe un JSON nuevo con datos derivados del video. No decide la causa ni genera un resultado clínico. El script no transmite imágenes ni almacena el nombre del archivo. Los descriptores deben conservarse de forma privada.

```bash
python3 Research/Curva22/campo.py video.mov descripcion.json
```

## Banco de intervenciones y visualización

```bash
set -euo pipefail
R=$PWD
D="$R/Research/Curva22"
P=$(python3 -c 'import sys;print(sys.executable)')
W=$(mktemp -d)
export THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd "$W"
for seed in 4191000041 4201000041
do
  mkdir "$seed"
  (
    cd "$seed"
    "$P" "$D/pares.py" "$seed"
    "$P" "$D/intervenir.py" --anterior
    "$P" "$D/intervenir.py"
  )
done
"$P" "$D/contrastes.py" 4191000041 4201000041 > efectos.json
"$P" "$D/informe.py" 4201000041 Laboratorio.html
node "$D/test_informe.js" Laboratorio.html
```

La simulación comprueba la igualdad de las huellas SHA-256 del RGB previo a codificación en cada pareja de luz equivalente. Se comprueba también que la descripción óptica obtenida del video codificado coincida en ambos. Los nombres se barajan y se recuperan las etiquetas después de inferir. Para la primera ejecución original se guardaron las coordenadas de referencia de identidad solo en el segundo banco. La versión actual las conserva en ambos.

## Entrenar y repetir la evaluación independiente

Partir de los lotes simulados anteriores en `build/r19`, `build/r20` y `build/r21` con sus CSV. En un repositorio limpio pueden regenerarse con [Fuentes19](../Fuentes19/Reproducir.md), [Cruce20](../Cruce20/Reproducir.md) y [Local21](../Local21/Reproducir.md). Usar los nombres de directorio del bloque siguiente. Para Cruce20, el primer lote se guarda directamente en r20 y el segundo en r20/segunda. Los modelos de la aplicación no se alteran.

```bash
cd "$W"
mkdir curva22
for k in r19 r20 r21
do
  ln -s "$R/build/$k" "$W/$k"
done
cd curva22
"$P" "$D/medir.py" ../r19/build/diversa ../r20/build/original ../r20/segunda/build/original \
  ../r21/build/original ../r21/replica/build/original ../r21/4031000041/build/original ../r21/4041000041/build/original
"$P" "$D/riesgo.py"
bash "$R/Research/Local21/compilar.sh" "$PWD"
for seed in 4121000041 4131000041
do
  mkdir "$seed"
  (cd "$seed" && "$P" "$D/banco.py" "$seed" > gen.log)
done
"$P" "$R/Research/Local21/procesar.py" Probe.app/Contents/MacOS/Probe 4121000041 4131000041
(
  cd 4121000041
  ln -s ../Probe.app Probe.app
  "$P" "$R/Research/Cruce20/procesar.py" hevc h264
)
"$P" "$D/medir.py" 4121000041/build/{original,hevc,h264} 4131000041/build/original
"$P" "$D/evaluar.py" > resultados.json
"$P" "$D/permutar.py" > permutacion.json
```

El estimador 22 y su calibración utilizan las mismas características que en el ensayo congelado. La selección por movimiento del contorno está limitada al módulo campo. El entrenamiento repetido localmente produjo los mismos conteos con diferencias de menos de 4 × 10⁻¹⁶ en los resúmenes numéricos. Pueden existir diferencias de decodificación entre equipos. Los resultados de la tabla final del HTML corresponden al ensayo documentado de esta ronda.
