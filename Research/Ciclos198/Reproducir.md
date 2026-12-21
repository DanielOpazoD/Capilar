# Cómo revisar los ciclos 198–202

[Informe](README.md) · [Protocolo](Protocolo.md) · [Panel](Panel.html)

## Verificar el paquete

Descomprimir y abrir Panel.html. El visor funciona sin conexión. Con Python 3.12 y NumPy, ejecutar sin desactivar las aserciones.

```sh
python3.12 -B sello202.py
python3.12 -B nube/auditar.py
python3.12 -B registro/auditar.py
python3.12 -B comparar203.py
python3.12 -B desglosar203.py
python3.12 -B caso203.py
python3.12 -B exportar203.py
python3.12 -B panel203.py
```

La decisión del protocolo puede ser negativa aunque todas las comprobaciones sean correctas. La igualdad exacta del remuestreo puede depender de la plataforma y de la versión de la biblioteca numérica. El visor se prueba con Chrome y Node con playwright-core mediante `node comprobar.cjs`.

## Analizar una grabación en la copia completa del proyecto

El paquete contiene el código y los pesos nuevos, las distribuciones y las tablas. Se excluyen los videos, los intermediarios grandes y las dependencias de generaciones previas. El lector completo necesita el repositorio de investigación con sus pesos históricos, NumPy, PyTorch, SciPy, OpenCV y FFmpeg. Desde la raíz de Capilar en el entorno local del proyecto.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos198
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export PYTHONPATH="$PWD:$PWD/../Ciclos192:$PWD/../Ciclos186:$PWD/../Ciclos180:$PWD/../Ciclos174:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas202.py
"$P" -B lector202.py /ruta/a/toma.mp4
"$P" -B trayectoria198.py /ruta/a/toma.mp4 /ruta/a/trayectoria.csv
```

El lector retrospectivo usa una película completa. Su salida individual agrupa las estimaciones desde 8 s y admite «Sin cifra». El modo `--diagnostico` conserva las fechas internas. La exportación sigue la vía experimental de 198 y 200. Requiere una ruta CSV nueva. El archivo guarda los instantes de cierre en el reloj del video y desde la retirada, contraste cromático, momento espacial, dispersión y riesgo. La probabilidad acumulada de que haya ocurrido el cruce es distinta de la fracción de color recuperada. La pérdida de geometría puede invalidar la grabación completa.

## Regenerar el experimento

Usar una copia separada, con los modelos y carpetas de construcción de las series 174, 180, 186 y 192. La carpeta de esta serie es build/ciclos198. El sello no se debe reemplazar para reutilizar el examen con parámetros nuevos.

1. El banco local banco201.npz es copia exacta de banco195.npz. [Nube y pesos](nube/README.md) registra la ejecución y los verificadores. Los pesos de este paquete permiten reproducir la inferencia sin conectarse a Google Cloud. hazard200.py entrena la red local y preparar200.py calibra el margen de riesgo y calcula perfiles de desarrollo.
2. Ejecutar inferir201.py y ajustar202.py. La opción `--ensayo` emplea los pesos de la ronda anterior como sustituto para probar la mecánica y no guarda la política. Las huellas y la política definitiva están en [Sello.json](Sello.json) y [Politica.json](Politica.json).
3. Generar el [banco principal](banco/README.md). Para transferencia, desde Ciclos198 usar las siguientes órdenes con el entorno del punto anterior.

```sh
(cd ../Ciclos192/continuo && . ./entorno.sh && cd ../../Ciclos198 && "$P" -B transferencia203.py && "$P" -B validar203.py transferencia)
"$P" -B extra203.py
(cd registro && . ./entorno.sh && "$P" -B transferencia198.py)
"$P" -B previo203.py
```

4. Las pruebas del [registro](registro/README.md) requieren también los videos históricos del 197. La auditoría de la transferencia verifica los tiempos de las curvas y compara el primer fotograma distinto de cada pareja con su momento de separación.
5. En una copia con el sello original y sin salidas del examen, ejecutar evaluar203.py y releer203.py. Estas órdenes requieren los MP4 históricos del 185 y los perfiles del 197. El cálculo y la auditoría de resultados se reproducen después con los comandos del primer apartado. El sello comprueba asimismo las generaciones previas cuando están en el mismo repositorio.
