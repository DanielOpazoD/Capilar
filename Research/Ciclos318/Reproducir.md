# Cómo repetir los análisis

## Desde las tablas, sin GPU

El ZIP incluye los datos tabulados, los parámetros de las ocho redes, seis clips sintéticos del visor y el módulo de métricas de la ronda 282. El archivo HTML se abre localmente. Para recalcular las tablas se probó Python 3.12 con NumPy. Desde la carpeta extraída, mantener activas las aserciones.

```sh
set -e
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for script in informe323.py identidad323.py auditar323.py centro318.py pares320.py perfil323.py contraste323.py balance323.py rgb319.py sinperdida323.py zonas323.py pilotoRGB.py panel323.py
do
    python3 -B "$script"
done
```

- [Tomas323.csv](Tomas323.csv) contiene 48.096 filas. La identidad combina serie, clave y variante. `start` es la retirada programada y `T` el tiempo programado hasta el 90 %, vacío en controles. Cada lector conserva la duración interna `t90`, el inicio estimado `onset`, el momento de decisión `at` y los extremos `lo` y `hi` si existen. Las medidas están en segundos. Se cuenta como falsa alarma emitir una cifra en un control o decidir antes de producirse el cruce real.
- [Resultado323.json](Resultado323.json) reúne el resultado por grupo, las condiciones fijadas antes de abrir el examen y 30.000 reponderaciones de Dirichlet por mano. [Auditoria323.json](Auditoria323.json) recoge discrepancias, intervenciones y paridad de lecturas, y [Balance323.json](Balance323.json) separa las pérdidas en las mediciones anteriores de las nuevas admisiones. Las copias son transformaciones deliberadas sobre videos existentes. El archivo histórico tampoco constituye una prueba prospectiva nueva.
- [Centro318.csv](Centro318.csv) registra comparaciones anatómicas en 125, 131, 137 y 143. [Pares320.csv](Pares320.csv) contiene la respuesta de los relojes internos al cambiar la velocidad en las 24 manos de selección. La respuesta es la mediana del cambio estimado dividido por el programado. [Perfiles323.csv](Perfiles323.csv) permite auditar todas las predicciones internas geométricamente utilizables, también en las abstenciones.
- [Identidad323.csv](Identidad323.csv) compara cada recuperación y su control. Se incluye el material del par idéntico en [Indistinguibles323.json](Indistinguibles323.json). [Contraste323.csv](Contraste323.csv) registra las ocho combinaciones de tres bloques entre ambos miembros de cada par con dos perfiles disponibles. Los bloques son dos referencias, 13 zonas y dos momentos espaciales por zona. Se calcula el aporte de cada bloque promediando su contribución marginal en los seis órdenes posibles de intercambio. Los perfiles mezclados son una prueba de sensibilidad de la puntuación. Se excluyen de las decisiones.
- [RGB319.csv](RGB319.csv) registra diferencias de RGB24, MP4 y segundo pase por par. La primera diferencia se expresa en fotogramas desde la retirada. Se compara con el primer fotograma en o después del T90, redondeado hacia arriba a 30 fps. Se cuentan aparte las parejas idénticas. [SinPerdida323.csv](SinPerdida323.csv) registra la prueba adicional en manos de selección. [PilotoRGB.csv](PilotoRGB.csv) corresponde al [piloto independiente de formato](PilotoRGB.md). El piloto se planteó tras el examen principal. No altera el criterio de sustitución.
- [Ejemplo323.json](Ejemplo323.json), [Visor323.json](Visor323.json) y [Zonas323.json](Zonas323.json) permiten ver los pares sincronizados. Se comprueban las huellas de los MP4. Las marcas muestran el centro de las 13 zonas de la ventana más cercana en una cuadrícula de 144 × 256. La posición de referencia se calcula únicamente para el análisis retrospectivo del par con movimiento.

## Lector y pruebas en el repositorio

La inferencia completa depende de los módulos y pesos históricos del proyecto, FFmpeg, PyTorch, OpenCV y el entorno de investigación. El ZIP aislado permite reproducir las estadísticas. Para leer una película o verificar la cadena de versiones se necesita el repositorio completo. Desde `Research/Ciclos318` en el Mac de desarrollo se ejecuta lo siguiente.

```sh
set -e
source ./entorno.sh
"$P" -B sello322.py
"$P" -B pruebas322.py -v
"$P" -B verificar323.py
"$P" -B ../Ciclos312/pruebas316.py -v
"$P" -B lector322.py /ruta/a/video.mp4
```

El lector de investigación analiza una toma por vez. Supone que se ve el pulpejo en reposo, la presión, la retirada y la fase posterior. No consulta la semilla, el objetivo simulado ni la otra película del par. Solo muestra ≥8 s para duraciones desde ese límite. Este lector se mantiene fuera de las aplicaciones.

## Reconstrucción desde las películas

Usar otra copia del repositorio, con las cachés de la ronda 312 y el material de los estudios anteriores. Los archivos de generación ocupan varios GB. Para recalcular con los pesos congelados se pueden reproducir los siguientes pasos. La ejecución original solapó la generación de las series y su procesado. Una compilación diferente de FFmpeg o de x264 puede alterar las pruebas de igualdad exacta.

```sh
set -e
source ./entorno.sh
bash gemelos.sh
"$P" -B comprimir319.py
"$P" -B sello322.py
bash generar.sh --workers 7
bash preparar.sh
"$P" -B entradas323.py
"$P" -B evaluar323.py examen confirmacion frontera copias archivo
"$P" -B releer323.py
"$P" -B informe323.py --exportar
"$P" -B identidad323.py --exportar
"$P" -B auditar323.py
for k in examen confirmacion frontera
do
    "$P" -B perfil323.py --serie "$k"
done
"$P" -B perfil323.py --juntar
"$P" -B contraste323.py --exportar
"$P" -B balance323.py
"$P" -B visor323.py
"$P" -B ejemplo323.py
"$P" -B zonas323.py --exportar
bash rgb319.sh
"$P" -B conservarRGB.py
"$P" -B sinperdida323.py --exportar
bash pilotoRGB.sh
"$P" -B panel323.py
"$P" -B sello322.py
```

Los 388 flujos RGB originales reconstruidos permanecen agrupados por mano en `build/ciclos318/rgb319/sinperdida` en el Mac. Para recuperar los archivos intermedios desde esa caché se puede ejecutar `"$P" -B conservarRGB.py --restaurar`. El script usa Zstandard y comprueba las 388 huellas. La generación de cada RGB se cotejó recodificando el MP4 y exigiendo el mismo SHA-256. El piloto escribe solo los registros de las manos en su caché una vez leídos ambos formatos y comprobada la decodificación sin pérdida. Las cachés y los videos completos de los bancos quedan fuera del ZIP.

## Entrenamiento y separación de datos

En una copia independiente con un directorio nuevo `build/ciclos318/nube`, ejecutar `nube/preparar318.py` después de generar los cuartetos y su recompresión. El programa lee el banco 312 original y construye `banco318.npz` una sola vez. Consultar [matrices.json](nube/matrices.json) para verificar la procedencia, particiones, dimensiones y huellas. Los resultados de 323 y del piloto quedan fuera de esta etapa.

Para entrenar se colocaron `nube/entrenar318.py`, `train318.py` y `banco318.npz` en una misma carpeta dentro de la imagen identificada por digest en [Nube.json](nube/Nube.json). En Cloud Run, las dos combinaciones de `GRUPO` y los dos índices `CLOUD_RUN_TASK_INDEX` permiten entrenar dos redes por tarea. Cada combinación entrena i e i+4 con i igual a dos veces el grupo más el índice. Los valores de grupo e índice son 0 y 1. Se pasan `PILOTO_PROYECTO` y `PILOTO_SALIDA` para indicar el proyecto y el depósito de resultados. Se usaron una L4, cuatro CPU virtuales y 16 GiB por tarea. Máximo de 2.800 pasos o 320 s por red, lote de 128. Esta etapa consume recursos de pago. Tras descargar los resultados en `build/ciclos318/nube/gpu`, `pesos318.py` verifica las fichas y pesos. El ZIP ya los contiene.

Para estudiar otra regla usar una copia distinta y separar un nuevo examen. `desarrollo320.py` extrae señales y `regla322.py` vuelve a calcular la selección y la calibración. La regla documentada en [Decision.md](Decision.md) quedó fijada por [Sello322.json](Sello322.json) antes de abrir la evaluación. No se retocó con los resultados.
