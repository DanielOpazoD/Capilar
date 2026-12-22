# Capilar 330 · Confirmación de la frontera de ocho segundos

## Diseño

Se simularon 96 manos nuevas, con semillas de 27800001 a 27800096. Cada mano tiene una única condición de luz y movimiento, una recuperación programada y una detención. Cada escena se codifica en H.264 nativo del simulador y RGB sin pérdida desde los mismos bytes RGB24. Son 384 archivos de 192 escenas, agrupados en 96 manos. Si se compara la precisión entre formatos, la unidad de remuestreo es la mano.

| Tramo de T90 programado | Sin perturbaciones | Luz | Movimiento | Luz y movimiento |
|---|---:|---:|---:|---:|
| 7,50 a menos de 7,75 s | 6 | 6 | 6 | 6 |
| 7,75 a menos de 8,00 s | 6 | 6 | 6 | 6 |
| 8,00 a menos de 8,25 s | 6 | 6 | 6 | 6 |
| 8,25 a menos de 8,50 s | 6 | 6 | 6 | 6 |

En cada celda hay tres manos por cámara simulada, tres por grupo de contraste y dos por momento de inicio del movimiento programado. El segundo bloque de 48 semillas invierte la asignación de cámara y contraste dentro de cada celda. Los efectos conjuntos de esas variables pueden seguir asociados con el brazo. La comparación de los dos formatos se realiza dentro de cada escena.

Esta prueba de compresión cubre el tramo alrededor de ocho segundos. El RGB de origen ya incluye las transformaciones de la cámara simulada y la cuantización a ocho bits. Queda por comprobar la transferencia a la captura del iPhone.

## Reproducción

En la carpeta de este ciclo, con el entorno de investigación instalado y FFmpeg con libx264 y libx264rgb, ejecutar lo siguiente.

```sh
set -e
bash codec330.sh generar --workers 5
bash codec330.sh perfiles
bash codec330.sh matriz
source ./entorno.sh
"$P" -B codecSenal330.py --exportar
```

El directorio local es `build/ciclos330/codec`. Las películas están en `reto/clips` y sus descriptores en `reto.json`. Cada fila de `entradas/Aestres.json` contiene la clave, los metadatos, los lectores históricos y el índice del vector numérico de `entradas/Aestres.npz`. Si el seguimiento falló, se conserva la fila con índice nulo. La inferencia se realiza sin la semilla, el formato, el T90 programado ni la etiqueta de detención.

## Qué diferencias detecta la grabación

El programa [codecSenal330.py](codecSenal330.py) verifica los hashes de los archivos, la frecuencia, los tiempos por fotograma y la igualdad del RGB sin pérdida decodificado con la fuente. Compara toda la imagen de la recuperación con su detención emparejada. Un cambio en un píxel basta para romper la igualdad. Puede ser un efecto del codificador y no demuestra una señal atribuible al tejido.

La columna `firstFrame` cuenta fotogramas desde la retirada programada a 30 fps. `firstWindow` se limita a la ventana desde la retirada hasta 9,9 s inclusive. La sección `timeline` de [codecSenal330.json](codecSenal330.json) cuenta todos los pares sin diferencias hasta cada límite inclusivo, por separado para T90 menor de ocho y de ocho o más. El retraso se calcula solo si se encuentra una primera diferencia y se compara con el primer fotograma igual o posterior al T90 programado. Los pares indistinguibles en toda la ventana se informan en `unresolved`.

Para reconstruir el diagnóstico desde [codecSenal330.csv](codecSenal330.csv) sin las películas ni dependencias de terceros se puede ejecutar `python3 -B codecSenal330.py`.
