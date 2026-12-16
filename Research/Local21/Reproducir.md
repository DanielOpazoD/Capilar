# Repetir la ronda 21

Entorno de referencia en Apple Silicon con Xcode, FFmpeg con x264 y x265, FFprobe, Python 3.12 con NumPy, SciPy, OpenCV y scikit-learn, y Node para probar la tabla. El motor de producción no necesita Python. Los datos son sintéticos. No se necesita material privado, la reserva 2.1.5 ni acceso a internet.

Desde la raíz del repositorio con el entorno de Python activo, usar bash y un directorio vacío. El primer lector usa la columna histórica de Fuentes19. El evaluador reconstruye la revisión 20 sumando su regla congelada y verifica luego las adiciones de la 21.

```bash
set -euo pipefail
R=$PWD
D="$R/Research/Local21"
P=$(python3 -c 'import sys;print(sys.executable)')
W=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 THREADS=5
unset CAPILAR_REFERENCE_215 PULP_DIAG CAPILAR_PAUSAS FUENTES_ALTA
bash "$R/Research/Cruce20/compilar.sh" "$W"
bash "$D/verificar.sh" "$W"
cd "$W"
"$P" "$D/generar.py"
"$P" "$R/Research/Cruce20/procesar.py" original hevc h264
mkdir replica
(
  cd replica
  ln -s ../Probe.app Probe.app
  "$P" "$D/replica.py"
  "$P" "$R/Research/Cruce20/procesar.py" original
)
"$P" "$D/evaluar.py" "$W" > ensayo.json
"$P" "$D/verificar.py" "$W/Verificar.app/Contents/MacOS/Verificar" salida/*.jsonl.gz replica/salida/original.jsonl.gz
```

Para la confirmación, cada lectura Swift guarda también la decisión del candidato. La aplicación recibe una ruta de video y desconoce el T90 de referencia. Cuando se evalúa la salida se exige concordancia entre la implementación Swift y la regla Python. Los archivos se pueden analizar en lotes de cien una vez que el generador informa de su cierre. El ejemplo espera a tener todos los videos.

```bash
bash "$D/compilar.sh" "$W/confirmar"
for seed in 4031000041 4041000041
do
  mkdir "$seed"
  (cd "$seed" && "$P" "$D/confirmar.py" "$seed" > gen.log)
done
"$P" "$D/procesar.py" "$W/confirmar/Probe.app/Contents/MacOS/Probe" 4031000041 4041000041
"$P" "$D/evaluar.py" "$W" --confirmar > confirmacion.json
cd "$R"
bash iPhone/prueba-mac.sh
```

Para generar la tabla sin repetir el cálculo, usar los dos resúmenes conservados en el repositorio.

```bash
python3 Research/Local21/informe.py /tmp/Capilar-21.html
node Research/Local21/probar_informe.js /tmp/Capilar-21.html
open /tmp/Capilar-21.html
```

El evaluador exige que la clase, la semilla, la escena y el operador concuerden con el diseño y que se mantenga el orden de los archivos. La exactitud del valor se compara con el tiempo que transcurre desde el primer fotograma de retirada hasta el T90 conocido del simulador. El error de duración es la diferencia entre el error al detectar el final y el error de inicio. En los informes se muestran sus magnitudes absolutas. El criterio de 0,50 s se aplica a la peor diferencia entre el valor interno y el redondeado frente a esa referencia. El error absoluto medio usa el valor interno. Las variaciones de códec o de plataforma pueden cambiar la señal recuperada.
