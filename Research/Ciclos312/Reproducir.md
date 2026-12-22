# Cómo reproducir la ronda 312–316

## Auditoría sin nube

Abrir [Capilar316.html](Capilar316.html) en un navegador con H.264. Funciona sin red. El ZIP contiene las tablas, los diagnósticos, las cuatro tomas del visor, el par idéntico y los pesos. El paquete añade `metricas287.py`, que en el repositorio reside en `../Ciclos282`. Para regenerar los resultados desde las tablas, usar Python 3.12 y NumPy con las aserciones activas en esta carpeta.

```sh
set -e
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B informe317.py
python3 -B identidad317.py
python3 -B auditar317.py
python3 -B diagnostico317.py
python3 -B reloj317.py
python3 -B huella317.py
python3 -B transferencia317.py
python3 -B panel317.py
```

- `Tomas317.csv` tiene 45.792 tomas, una fila por serie, clave y variante. Las fechas son segundos. `start` es la retirada programada y `T` el T90 simulado, vacío en controles. Cada lector guarda duración, retirada estimada e instante de decisión. `lo` y `hi` guardan extremos del intervalo cuando están disponibles. Los campos de la decisión y la geometría pueden faltar cuando el registro no se ejecutó. En copias se distingue la transformación con `arm`.
- `Resultado317.json` incluye la comparación por grupo, las reglas de aceptación fijadas antes del examen, diferencias por toma y 30.000 reponderaciones de Dirichlet por mano. `Auditoria317.json` desglosa tiempos, mediciones comunes, discrepancias tras mover la cámara y pares que llegaron a cada filtro. Las 47 lecturas de `Paridad317.json` se generaron directamente con los videos sintéticos.
- `Anatomia317.csv` incluye 144 observaciones preseleccionadas de 36 manos nuevas más cuatro de una mano de la ronda anterior. Se comparan las coordenadas iniciales, la mediana del error de las 13 zonas y la deriva respecto al error inicial. La trayectoria impuesta aproxima los centros de las ventanas a partir del movimiento programado de cámara. En el diagnóstico con esas coordenadas se conserva la calidad previa si existe. La salida neuronal interna precede a la decisión. Los casos de `Incidente317.json`, `Alarma317.json` y `Anticipo317.json` se eligieron después de observar los errores.
- `Elasticidad317.csv` contiene perfiles con registro geométrico apto. El experimento interpola linealmente el perfil completo desplazando la marca de 7 s por ±0,5 s y fijando los extremos en 0,50 y 9,75 s. Se contrasta el cambio de fecha estimado con el cambio teórico del T90 tras la misma transformación. Se usa la mediana de los ocho relojes internos de la retícula anterior. Los controles carecen de fecha de referencia.
- `Huella317.csv` y `Transferencia317.csv` son exploratorios. Una regresión regularizada estima el desplazamiento en radios desde la silueta. La penalización se eligió mediante validación cruzada por campaña dentro de 125, 131 y 137. La campaña 143 se usó para comprobar la posición. La 149 se usó para comparar tres registros sobre las mismas tomas móviles. Solo se comparan las tomas con los tres registros disponibles. Esas campañas habían participado en el desarrollo previo. Este ensayo no modifica el modelo congelado.
- `Identidad317.csv` resume los 1.152 pares. Compara archivos completos, fotogramas decodificados y diferencias entre la retirada programada y 9,9 s. El script verifica la igualdad binaria del par incluido en `Indistinguibles317.json`. `Compresion317.json` guarda la repetición de la codificación. `Visor317.json` incluye cuatro MP4 sintéticos completos en base64 con su huella SHA-256. `Trayecto317.csv` contiene las coordenadas de sus centros en reposo y en 38 ventanas.

## Lectura de video en el repositorio completo

Trabajar desde `Research/Ciclos312` con el entorno de investigación del proyecto. El lector y el simulador dependen de código, pesos, FFmpeg, PyTorch, OpenCV y artefactos históricos externos al ZIP. El lector procesa un archivo por vez. La demostración de investigación supone que se observa la cara palmar, el reposo, la oclusión, la retirada y tiempo suficiente de seguimiento.

```sh
source ./entorno.sh
"$P" -B sello316.py
"$P" -B pruebas316.py -v
"$P" -B lector316.py /ruta/a/video.mp4
```

## Desde las películas

Usar una copia de trabajo con las cachés de las campañas anteriores, incluidos 306, las fuentes del archivo y los datos de entrenamiento y desarrollo. Para generar los bancos desde cero utilizar un directorio nuevo de trabajo para `build/ciclos312`. En la ejecución original se solaparon generación, preparación y evaluación de las series ya disponibles. Se pueden ejecutar en secuencia. La selección de copias contiene las claves necesarias y se verifica una muestra por modo.

```sh
set -e
source ./entorno.sh
bash generar.sh --workers 8
bash preparar.sh
"$P" -B copias317.py --seleccion Seleccion317.json
"$P" -B extraer314.py dev archivo examen confirmacion frontera
"$P" -B evaluar317.py examen confirmacion frontera archivo copias
"$P" -B releer317.py
"$P" -B informe317.py --exportar
"$P" -B identidad317.py --exportar
"$P" -B auditar317.py
"$P" -B diagnostico317.py --exportar
"$P" -B incidente317.py
"$P" -B trayecto317.py
"$P" -B visor317.py
"$P" -B huella317.py --exportar
"$P" -B transferencia317.py --exportar
for k in examen confirmacion frontera; do "$P" -B reloj317.py --serie "$k"; done
"$P" -B reloj317.py --juntar
(
    cd ../Ciclos168/simulador
    source ./entorno.sh
    cd "$cap312/../Ciclos168/reto"
    source ./entorno.sh
    export PYTHONPATH="$PWD:$cap312/../Ciclos168/simulador:$PYTHONPATH"
    cd "$cap312"
    "$P" -B compresion317.py
)
"$P" -B panel317.py
```

La prueba de compresión reconstruye la mano 26606059 en un directorio temporal, captura el RGB que recibe el codificador y varía solo el parámetro CRF de x264. Comprueba que el ajuste 27 reproduce los dos archivos originales byte por byte. Se usó FFmpeg 9.1. Otra versión de FFmpeg o x264 podría cambiar los bytes y activar la comprobación. El lector no consulta la mano, el desenlace, la pareja ni la geometría programada al analizar una toma.

## Entrenamiento

En una copia independiente preparar `build/ciclos312/nube`. Ejecutar `nube/preparar312.py` con las retículas de 264 y el banco `banco306.npz` de la ronda anterior. Se comprueban la etiqueta y la reconstrucción del perfil antes de intercambiar el reposo entre tomas con la misma mano, luz y desenlace y distinto movimiento. Verificar las huellas con [matrices.json](nube/matrices.json).

En Cloud Run se colocaron `nube/entrenar312.py`, `train312.py` y `banco312.npz` en una misma carpeta dentro de la imagen indicada en [Nube.json](nube/Nube.json). Se ejecutaron dos grupos y dos tareas por grupo. Cada combinación de `GRUPO` e índice `CLOUD_RUN_TASK_INDEX` de 0 o 1 entrena las redes i e i+4. Se indicaron el proyecto y depósito temporal con `PILOTO_PROYECTO` y `PILOTO_SALIDA`. La ejecución requiere permisos, GPU y facturación. No es necesaria para auditar el paquete. Límite de 2.200 pasos o 285 s por red, lote de 128. `pesos312.py` comprueba pesos y fichas descargados en `build/ciclos312/nube/gpu`.

Para investigar otras reglas, trabajar en otra copia con `desarrollo315.py` y `regla316.py`. Ejecutar esta última regenera la calibración. Mantener aparte los pesos y la decisión originales para los que se construyó `Sello316.json`. El lector se verificó antes y después del examen. Los diagnósticos de fallos y el piloto de la huella se añadieron después de la congelación.
