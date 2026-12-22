# Cómo reproducir Capilar 300–304

## Volver a calcular el informe

Con Python 3.12 y NumPy, desde esta carpeta o desde el ZIP descomprimido, ejecutar los comandos siguientes. El ZIP incluye `metricas287.py`. En el repositorio se importa de `../Ciclos282`. Las aserciones deben estar activas en todos los pasos.

```sh
python3 -B informe305.py
python3 -B auditar305.py
python3 -B atribucion305.py
python3 -B movimiento305.py
python3 -B estabilizar305.py
python3 -B panel305.py
```

Se regeneran cinco JSON de resultados desde los CSV y un panel HTML que funciona sin conexión. Los diagnósticos posteriores al examen no intervienen en la regla sellada. El ZIP no contiene los videos ni las dependencias de toda la serie histórica.

- `Tomas305.csv` reúne cada decisión, incluyendo abstenciones. Una T vacía identifica un control. Las columnas de cada lector quedan vacías si se abstiene. `onset` es la retirada inferida. `at` es el instante de decisión en el reloj del video. `t90` es tiempo transcurrido desde la retirada. El lector solo muestra ≥8 s a partir de 8. Para las copias, `original` es la lectura de 304 en el video anterior a la recodificación. Las columnas de 298 se completan para los tres bancos nuevos y las copias.
- `Historico298.csv` incluye solo cifras de 298. Se contrasta por serie y clave con las 37.824 filas de archivo y se comprueban semillas, T y la decisión de 244 contra `../Ciclos294/Tomas299.csv`. En ese CSV, los tres bancos de 299 aparecen sin el sufijo 299. Una ausencia en el extracto indica abstención.
- `prob`, `event`, `fixedP` y `baseP` son puntuaciones auxiliares. `date`, `fixedT` y `baseT` son tiempos condicionales, también calculados sobre controles para auditar el modelo. No deben confundirse con cifras admitidas. `width` es la semianchura media entre cuantiles del reloj condicional. `304_lo` y `304_hi` son los extremos calibrados de la estimación publicada por el lector experimental.
- `Intercambios305.csv` registra las ocho combinaciones de perfiles quietos y alterados de una misma mano y desenlace. Los bits 1, 2 y 4 sustituyen las referencias, las zonas con su calidad y los gradientes, respectivamente. Se promedian las contribuciones marginales en las seis permutaciones de los tres bloques. El código comprueba la suma y la concordancia de los extremos con las inferencias originales. Las combinaciones intermedias pueden estar fuera de la distribución de entrenamiento.
- `Movimiento305.csv` registra el diagnóstico en 24 manos del examen, seis por grupo de cámara y contraste de las primeras 48. Se eligió después de ver el fallo. `inverso` aplica la transformación inversa de la cámara programada al MP4 movido. `doble` aplica la directa y su inversa al quieto tras decodificarlo. Ambos usan la misma estimación inicial de geometría y retirada de la toma quieta y repiten el registro local. La doble interpolación sirve de control parcial del remuestreo. No reproduce el orden del codificador y el ruido del render original.

- `Estabilizacion305.csv` contiene inferencias de los dos componentes neuronales sobre MP4 movidos. Se procesaron las mismas 24 manos del piloto y 24 del segundo banco, un control y una recuperación por mano. Se estima una transformación de similitud mediante flujo óptico de ida y vuelta sobre el rojo, registro robusto contra el primer cuadro y control de escala y soporte. Se conserva el reloj de retirada inferido de la toma original, se recalculan la trayectoria y los parches y se usa el fotograma original cuando falta soporte. Se evalúan solo pares con ambas lecturas, informando las ausencias. El análisis omite la decisión final del lector.

## Ejecutar el lector en el repositorio completo

Desde `Research/Ciclos300`, cargar el entorno científico de la serie 288 con PyTorch, NumPy, OpenCV, SciPy, scikit-learn y FFmpeg con libx264. Se puede definir `CAPILAR_PYTHON` antes de cargar el entorno. Se necesitan los pesos y módulos de las rondas previas.

```sh
source ./entorno.sh
"$P" -B sello304.py
"$P" -B pruebas304.py -v
"$P" -B lector304.py /ruta/al/video.mp4
```

El sello comprueba los archivos de la política, la calibración, las ocho redes, los árboles de riesgo y la cadena de 298. No se debe regenerar al reproducir el examen. Los módulos de diagnóstico posteriores no afectan a las decisiones.

## Entrenamiento y selección de modelos

La matriz se genera con `"$P" -B nube/preparar270.py --build ../../build --destino /ruta/nueva/banco300.npz`. Se necesitan el banco 265 y las matrices de las rondas 180 y 186 junto a los registros históricos del simulador. El archivo de destino debe ser nuevo. Verificar hashes y formas con [matrices.json](nube/matrices.json). Los perfiles son exclusivamente sintéticos.

La [imagen de Google](https://docs.cloud.google.com/vertex-ai/docs/training/pre-built-containers) usada con PyTorch 2.4 y CUDA 12.4 figura con su digest en [Nube.json](nube/Nube.json). `nube/entrenar300.py` comparte directorio con `train300.py` y `banco300.npz`. Dos grupos de dos tareas usaron `GRUPO` y `CLOUD_RUN_TASK_INDEX` de 0 a 1 y las variables de destino temporal `PILOTO_SALIDA` y `PILOTO_PROYECTO`. Cada tarea entrenó las réplicas i e i+4. El límite por red fue de 2.300 pasos o 285 s. Las fichas en `nube/pesos` identifican las semillas y los pasos seleccionados. Reentrenar puede producir variaciones. Las redes congeladas se cargan sin conexión a la nube.

Para repetir el desarrollo se requiere una copia de trabajo independiente con `build/ciclos282/dev.pkl` de confianza, las retículas, las matrices históricas y `build/ciclos300/nube/banco300.npz`. Ejecutar en orden `senales301.py`, `prueba302.py`, `riesgo303.py` y `regla304.py` con el mismo intérprete. Son scripts de entrenamiento y vuelven a escribir la calibración y los árboles de riesgo.

## Regenerar los bancos y las tablas

El simulador y las extracciones dependen del repositorio completo y las cachés históricas, incluidas las copias de 299. El siguiente recorrido es secuencial. La ejecución original solapó generación con lectura y precálculo de perfiles. Para una réplica se recomienda una carpeta limpia para el banco 305.

```sh
source ./entorno.sh
bash generar.sh --workers 11
bash preparar.sh
"$P" -B optica305.py
"$P" -B archivo305.py
"$P" -B evaluar305.py examen confirmacion frontera
"$P" -B evaluar305.py archivo
"$P" -B evaluar305.py copias299
"$P" -B evaluar305.py copias
"$P" -B releer305.py
"$P" -B informe305.py --exportar
"$P" -B auditar305.py --exportar
"$P" -B atribucion305.py examen
"$P" -B atribucion305.py confirmacion
"$P" -B atribucion305.py --exportar
"$P" -B movimiento305.py --exportar
"$P" -B estabilizar305.py --exportar
"$P" -B estabilizar305.py
"$P" -B panel305.py
```

El lector recibe las matrices sensoriales y el inicio estimado. El evaluador conserva identificación de la mano, escena, etiqueta y fecha real por separado. Las pruebas de intervención usan información adicional del generador solo para diagnóstico. La reserva 2.1.5 no interviene.
