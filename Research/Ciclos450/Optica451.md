# 451 · ¿Se conserva el detalle de la grabación?

El experimento de 444 mostró que la reconstrucción del color depende de la compresión. Para distinguir dos niveles de pérdida en una toma desconocida se entrenó un clasificador con los mismos 128 pares de H.264, de 32 manos simuladas. Una salida alta indica parecido a la codificación más agresiva de ese conjunto. Se mantiene separada de la decisión de recuperación.

## Lo que ve el clasificador

[La función de lectura](optica451.py) extrae diez imágenes de luminancia de ocho bits. Toma los fotogramas 0, 7, 22, 44 y 66 y sus sucesores inmediatos. En los bancos históricos 436R, 442 y 444, a 30 Hz, estos fotogramas terminan antes de la retirada. Así se estima el riesgo del procesamiento antes de intentar reconocer el color final. La inferencia de una película ignora el nombre, los parámetros del codificador, el tamaño del archivo, la duración, los tiempos de retiro y de recuperación, y cualquier video emparejado. Necesita al menos 68 cuadros legibles. Si faltan datos o las diez imágenes son uniformes o idénticas, devuelve un valor ausente.

Se usa un recorte central de hasta 384 × 384 píxeles alineado a múltiplos de 16 y a resolución nativa. Se calculan ocho rasgos.

1. Tres razones logarítmicas de gradiente en límites de bloques de 4, 8 y 16 píxeles respecto del interior. Se promedian las dos direcciones y se recorta a ocho niveles el módulo del salto.
2. Fracción de vecinos espaciales idénticos y promedio transformado del módulo de la segunda diferencia espacial.
3. Fracción de píxeles repetidos entre cuadros contiguos, fracción de bloques de 8 × 8 idénticos y cambio medio de luminancia limitado y transformado.

Una regresión logística emplea rasgos estandarizados y pérdida media de entropía cruzada más 0,05 veces la suma cuadrática de coeficientes, excluido el intercepto. El índice es el resultado sigmoidal del ajuste. El corte 0,50 se usa para describir la clasificación. Ninguna puntuación se interpreta como probabilidad de acierto del T90.

## Validación separando manos

Cada uno de los 32 ajustes de validación excluye las ocho observaciones de una mano, incluidos ambos niveles de compresión, las variantes con y sin distractor y los dos desenlaces. Se recalculan las medias, escalas y coeficientes en cada partición. Los [resultados de desarrollo](Desarrollo451.json) ordenaron correctamente 128 de 128 pares y clasificaron 254 de 256 archivos. Los dos fallos clasificaron CRF 18 como más comprimido. La separación perfecta al ordenar pares no implica que el corte sea perfecto.

| Banco | CRF 18 correcto | CRF 28 correcto | Total |
|---|---:|---:|---:|
| Desarrollo pareado 444 | 126/128 | 128/128 | 254/256 |
| 444 completo | 258/264 | 264/264 | 522/528 |
| 436R | 470/480 | 480/480 | 950/960 |
| 442 | 470/480 | 480/480 | 950/960 |
| 454 desarrollo | 48/48 | 48/48 | 96/96 |

Los bancos históricos comparten generador y configuración. Algunos archivos de 444 aparecen en más de una fila. No sumar las cantidades. En el [resumen por banco](Historicos451.json) la tabla de 444 aplica los ajustes excluyendo cada mano de entrenamiento también a sus variantes nulas. Para las demás manos se emplean los [pesos finales](Pesos451.json) ajustados en el desarrollo completo. Los 48 archivos RGB sin pérdida de desarrollo 454 quedaron por debajo de 0,50. La distribución de RGB se solapa con la de CRF 18. Esta señal no identifica por sí sola una captura original.

## Límites para el iPhone

Un fondo plano, una imagen quieta, el desenfoque óptico o el filtrado temporal de la cámara pueden parecerse a una compresión fuerte. La escena simulada, su resolución y el flujo de H.264 corresponden a condiciones concretas. El índice mide la señal global del recorte y no certifica que el área del pulpejo sea interpretable. Una cámara distinta, una tasa de cuadros diferente, otro códec o una nueva transformación del color pueden cambiar la puntuación. Antes de usarla para responder o abstenerse en el dispositivo hacen falta comparaciones físicas emparejadas entre el flujo de cámara y su archivo exportado.

## Reproducción

Desde esta carpeta, con los bancos históricos y las parejas de 444 ya generados, ejecutar las órdenes en una copia del entorno de investigación. El entrenamiento local solo requiere la extracción de píxeles de las parejas de desarrollo, NumPy y SciPy. Se emplea OpenCV con FFmpeg al decodificar. Los perfiles de trabajo quedan en `build/ciclos450`.

```bash
source ./entorno.sh
"$P" -B evaluar451.py extraer
"$P" -B evaluar451.py ajustar
"$P" -B evaluar451.py historicos
"$P" -B evaluar451.py 454 desarrollo examen replica
"$P" -B verificar451.py
"$P" -B -m unittest pruebas451
```

Solo una vez fijadas las reglas de decisión, `"$P" -B verificar451.py --evaluar` resume el examen y la réplica frente a las etiquetas del códec. Se evalúa el nivel de compresión de los videos sin suministrar etiquetas al clasificador. El lector independiente se invoca con `optica451.predict(ruta)`.
