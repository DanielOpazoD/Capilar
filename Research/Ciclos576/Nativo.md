# Banco de transferencia 580 · 328 escenas sintéticas de 1080p

Este banco examina si una señal introducida en cuadros de 8 bits se conserva al localizar los parches, medir su color e integrar el movimiento. Las escenas se generaron en el Mac, con el código de captura de la app y un giroscopio simulado. La física de una cámara real y el inicio del movimiento de un operador humano quedan por comprobar.

## Diseño previo a la evaluación

[Generador Swift](Banco580.swift) · [Exportación numérica](nativo580.py) · [Plan del experimento](Plan.md)

Se crearon 32 perfiles con parámetros nuevos de textura, iluminación, color, movimiento, cinética y T90. Cada perfil comparte estos parámetros entre sus condiciones. Hay 82 ensayos en cada combinación de dos factores, iluminación ambiente o luz continua auxiliar y cámara casi inmóvil o cámara en movimiento durante el reposo. Dentro de cada combinación se probaron cuatro intensidades de desfase espacial con dos perfiles por intensidad. Los nombres y el orden de las señales se permutaron de forma determinista. Las condiciones y las referencias están separadas de la matriz del lector.

| Grupo | Ensayos | Intervención simulada |
|---|---:|---|
| Llegada | 32 | Recuperación hasta superar el 90 % |
| Llegada con cambio de luz neutra | 32 | Misma trayectoria con una oscilación de brillo |
| Llegada con testigos contaminados | 32 | Tres de ocho testigos reciben parte del cambio central |
| Sin relleno | 32 | Solo el campo de iluminación basal y el movimiento del perfil |
| Detención | 32 | Media de las zonas estancada entre 87,7 % y 89,9 % |
| Detención con deriva | 32 | Cambio de luz local superpuesto a la detención |
| Sombra | 32 | Cambio cromático local sincronizado con un desplazamiento lateral |
| Reflexión aditiva | 32 | Una fuente añade señal sobre la textura de la piel |
| Giro | 32 | La orientación explica el cambio local tras la retirada |
| Copia exacta | 8 | La señal de llegada completa se atribuye a una modulación óptica sobre tejido invariable |
| Pendiente a los 8 s | 32 | T90 entre 8,21 y 9,39 s, observable únicamente en la extensión |

De las **96 llegadas**, 48 tienen T90 de 6 a 8 s. Entre estas, 24 tienen T90 de 7,5 a 8 s. Las tres condiciones positivas de un perfil comparten una sola duración programada. En los **200 controles** se cuentan las ocho copias. Las **32 pendientes** prueban si el lector confundió la confirmación posterior con una llegada dentro de plazo. Las familias son la unidad de comparación, no 328 observaciones independientes.

La referencia es el primer cruce de la media de las fracciones locales normalizadas. Para el tiempo relativo `z = t / T90`, la fracción global es `y = 1 − 10^(−((1−w) z^p + w z^q))`, con pesos y exponentes positivos. En cada zona se usa `yᵢ = y + aᵢ y (1−y)`. Los coeficientes se obtienen proyectando la posición de cada parche en un eje del pulpejo. Su media es cero por simetría y sus magnitudes no superan 0,57. Así, cada zona puede tener un ritmo distinto y la media cruza el 90 % en el instante predefinido. En 24 perfiles el desfase es distinto de cero. La referencia se fija antes de aplicar la iluminación y cuantizar los píxeles.

Los cuadros llegan a 30 Hz. La serie de 421 cuadros incluye dos segundos de reposo, dos de oclusión y diez tras la retirada. En la modalidad con luz continua se añaden 31 cuadros previos para la calibración. Los ensayos no modelan retirada gradual, compresión anatómica, autoexposición del iPhone ni todos los cambios cutáneos posibles. El patrón de textura procede de la escena de prueba del capturador con un origen distinto por perfil. Se modifican ventanas de 47 × 47 píxeles centradas en los 21 puntos. El procesamiento interno sigue parches de 27 × 27. Un control de giro puede moverse tras la retirada aunque el reposo inicial fuera estable.

La copia exacta impone un límite explícito. Si una llegada recibe una cifra y su copia tiene las mismas entradas, cualquier decisión determinista aislada también dará esa cifra al control. El banco permite observar la consecuencia de esa ambigüedad. La proporción de copias es una elección de diseño, sin interpretación de prevalencia clínica.

## Ventanas de tiempo y controles de integridad

- El lector fija la primera ventana desde el inicio externo de la retirada hasta los 8 s. Conserva el prefijo de 81 instantes al añadir 20 muestras de confirmación. Conservarlo exige congelar también la interpolación del último ángulo, pues el primer dato posterior podría modificarla.
- El tiempo efectivo del giro es `cameraUS + offsetUS`. En 151 de los 328 archivos, la muestra asociada al cuadro de los 8 s correspondía a un instante hasta 4,099 ms posterior. A los 10 s ocurría en 173 archivos con un máximo de 4,056 ms. El lector descarta esas muestras en su respectiva ventana y mantiene la última orientación disponible durante un máximo de 60 ms. Un intervalo mayor invalida el canal inercial. El giro que se recibió después de los 8 s puede contribuir a la extensión, sin alterar el prefijo.
- Las 328 series tuvieron prefijo y extensión completos. Las primeras 81 filas coincidieron exactamente en todas ellas. Se verificó la igualdad byte por byte de los ocho pares de exportaciones idénticas.
- En los 32 perfiles se reprodujeron 192 pruebas de fallo posterior a los 8 s, una por cada combinación de perfil y anomalía. Se recortó la cola o se alteró por separado el giroscopio, una textura, los ajustes, la continuidad de cuadros o el nivel de la luz. En todos los casos se anuló la extensión y se conservó el prefijo. Frente al lector 573 sin la corrección temporal, en los 328 archivos solo cambiaron columnas inerciales o derivadas del giro en la última muestra de la ventana de 8 s. Las [pruebas del lector](pruebasNativo580.py) alteran también las velocidades angulares posteriores al corte para comprobar que no cambian la observación disponible en ese instante.
- Si se pierde la referencia inicial, el generador conserva el archivo mediante codificación de prueba para incluirlo entre los rechazos. La app no cambia. Un fallo de generación detiene la construcción en lugar de eliminar silenciosamente un ensayo.

## Reproducción y uso del lector

En macOS con Apple Silicon, Xcode, Python y NumPy, ejecutar dentro de esta carpeta y sobre un destino nuevo. Si se necesita un intérprete concreto, asignar previamente su ruta a `CAPILAR_PYTHON`.

```bash
source entorno.sh
bash nativo580.sh "$B"
"$P" -B nativo580.py "$B"
"$P" -B -m unittest pruebasNativo580
```

El directorio `nativo/` contiene las series y el plan. El archivo `nativo_x.npz` almacena solo `x` de tamaño 328 × 81 × 60 y `largo` de tamaño 328 × 101 × 60. El archivo `nativo_y.json` guarda la información por fila, incluidas referencias y el comparador histórico. Los campos `grupo`, `reposo`, `luz`, `desfase`, `caso`, `verdad` e `id` son exclusivamente de evaluación. Para analizar un archivo del laboratorio 570 con retirada externa anotada en microsegundos respecto de la fase de medición, utilizar la función siguiente.

```python
from nativo580 import observe580

x, largo, meta = observe580(documento_json, retirada_us)
```

La función requiere el contenido ya leído de `Senal-Capilar-570.json` de la captura directa con testigos y giroscopio opcional. Los resúmenes regionales y los videos no tienen este formato. Usar en `retirada_us` el valor exacto de `cameraUS` del primer cuadro de retirada anotado externamente. Se rechazan tiempos entre cuadros. La detección del origen no se evalúa en este banco. No calcula un T90 nuevo. Si `meta` contiene `fallo`, ambas matrices carecen de datos válidos. Si solo aparece `falloLargo`, la matriz corta permanece disponible. Las matrices inválidas están llenas de NaN y deben causar abstención. La prueba no sustituye una retirada anotada por el momento en que reaparece la yema.
