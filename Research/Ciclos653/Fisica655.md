# Capilar 655 · Contraste del pulpejo con iluminación espacial corregida

El objetivo es estimar qué parte del cambio conserva la dirección de color de la zona comprimida. La proyección entrega 58 rasgos para la fusión 656. Por sí sola puede fechar cambios de luz que se asemejan a una recuperación. No autoriza una medición.

## Qué se calcula

La entrada de una toma contiene 20 muestras de reposo y 101 muestras desde la retirada, con separación de 0,1 s. Los tres canales de cada parche son contrastes logarítmicos de rojo respecto a verde, azul respecto a verde y verde. Se respeta la escala original de la captura.

1. Se resta el promedio previo de cada punto y cada canal. Después se agrupan los ocho testigos periféricos en cuatro parejas diametralmente opuestas. Si el campo de luz en esas coordenadas es afín, el promedio de cada pareja estima el valor de iluminación central. La mediana por canal entre las cuatro parejas limita el efecto de un reflejo localizado.
2. Se sustrae esa estimación del promedio de las 13 zonas centrales y de dos subconjuntos simétricos, cinco puntos interiores y ocho exteriores. Para cada señal se fija una dirección inicial mediante las tres primeras muestras tras la retirada.
3. Se mide la fracción de contraste que queda en esa dirección. En la versión ponderada se da menos peso a las direcciones más ruidosas durante el reposo, con una matriz de covarianza de tres canales regularizada. La versión ordinaria usa el producto escalar. Se calcula también cuánto cambió el color en direcciones perpendiculares.
4. Se compara el residuo perpendicular tardío con el ruido previo. La variable `orthExcess` es la norma del vector perpendicular medio de 8,6 a 10 s dividida por 0,01 más el valor cuadrático medio de los contrastes previos. Una compensación de luz con otra cromaticidad puede borrar el déficit axial sin borrar este residuo.
5. Se incluyen la correlación con las variaciones de textura y el movimiento angular a 0,5 s. La posición del teléfono aporta evidencia de movimiento. Por sí sola no localiza el tejido en 3D.

No se ajustan pesos con etiquetas ni se usan las demás tomas del lote. La hipótesis física es local. Curvatura de la iluminación, referencias también comprimidas, movimiento del dedo respecto a la cámara o una perturbación paralela a la dirección inicial pueden romperla. Una copia observacionalmente idéntica genera los mismos rasgos.

## Salida

`fisica655.extract(z, q, pos)` usa NumPy y devuelve una matriz finita de forma `(B, 58)`. El orden se publica en `FIELDS`. El código no modifica las entradas y procesa bloques de como máximo 128 tomas.

- Las primeras 36 columnas corresponden a seis curvas de déficit. Se utilizan color ponderado por ruido, color ordinario, rojo respecto a verde, los dos canales cromáticos, núcleo y borde. Para cada una se resume el cruce, el valor a 8 s, la cola de 9 a 10 s, su pendiente respecto de 7 a 8 s, la desviación en la cola y el mayor rebote en medio segundo.
- El cruce interno exige que la fracción residual esté en 0,10 o menos al comienzo de una ventana y en al menos cuatro de sus cinco instantes. Se interpola el frente del cruce después de suavizar con una media centrada de cinco muestras. El símbolo numérico 10,1 representa una señal sin respaldo o sin cruce confirmado dentro de la observación. Es un rasgo interno. El sistema externo conserva el límite de 8 s y su propio criterio para emitir una cifra.
- Las otras 22 columnas describen amplitud, ruido, variación periférica, cambio perpendicular de color, contraste final por canal, divergencia entre núcleo y borde, textura, movimiento, fracción de posición disponible y validez. Un valor no finito en color o textura anula la fila completa. La ausencia del giroscopio se admite. Una entrada finita puede carecer de contraste útil.

## Comprobación descriptiva en e651

Cada exposición de desarrollo repite 2.048 parejas de una llegada y una recuperación parcial que la luz hace parecer completa. Se compararon los valores de la llegada y la mixta dentro de cada familia. Cada empate aporta medio acierto. El contraste sirve para explorar la señal y no reproduce la decisión de un teléfono sobre una toma aislada.

| Exposición | Menor residuo perpendicular normalizado | Menor déficit axial final ponderado | Llegadas con cruce ponderado a menos de 0,5 s | Mixtas con cruce ponderado ≤ 8 s |
| --- | ---: | ---: | ---: | ---: |
| Base | 82,57 % | 53,27 % | 1.682 | 1.731 |
| Tono | 81,54 % | 53,32 % | 1.500 | 1.880 |
| Deriva | 71,48 % | 53,32 % | 1.236 | 1.649 |

El contraste perpendicular discrimina mejor que el déficit final en estas parejas. La frecuencia de cruces aparentes en las mixtas desaconseja usar el cruce físico aislado como criterio de admisión. Su utilidad incremental frente a las redes previas se debe evaluar por separado. Los resultados son simulados.

## Reproducción

Desde la raíz de Capilar, con los archivos de observaciones disponibles en `build/ciclos653`, se pueden ejecutar las cinco pruebas y regenerar las matrices. El extractor lee solo color, textura y posición mediante `banco653.blocks`. Conserva el orden de entrada y publica cada `{banco}_fisica.npy` mediante sustitución atómica tras verificar las 16.384 filas y su finitud.

```sh
export CAPILAR_PYTHON="$PWD/build/r63/verificar/.venv/bin/python3"
cd Research/Ciclos653
. ./entorno.sh
"$P" -B -m unittest pruebas_fisica655
"$P" -B -u extraer655.py
```

Para repetir únicamente los tres bancos de desarrollo del contraste anterior se puede usar `"$P" -B -u extraer655.py e651`. La extracción de los demás bancos es ciega a sus etiquetas y puntuaciones.
