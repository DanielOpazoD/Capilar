# Primer punto en que cada recuperación se separa de su control

Se contrastan dos películas de una misma mano simulada que coinciden durante el reposo, la compresión y el inicio de la recuperación. Una cruza el 90 % y la otra se detiene antes. La comparación emparejada permite localizar el primer dato diferente. No establece si un algoritmo que recibe un solo video podrá reconocer cuál de las dos trayectorias corresponde a esa diferencia.

## Selección anterior al examen

| Grupo | Posiciones de recuperación y control por mano | Manos | Parejas directas |
|---|---|---:|---:|
| Principal | 0 con 1, 2 con 3 | 96 | 192 |
| Deriva | 0 con 1, 2 con 3 | 48 | 96 |
| Reto lento | 0 con 1, 2 con 3, 4 con 5, 6 con 7 | 96 | 384 |
| Examen 257 | | 240 | 672 |
| Confirmación independiente | 0 con 1, 2 con 3, 4 con 5, 6 con 7 | 48 | 192 |

Solo se emparejan intervenciones equivalentes. En el grupo principal los dos videos de rebote tienen referencias con recuperación completa y los artefactos ópticos parten de una detención. Siguen presentes en el examen general. El reto lento y la confirmación cruzan en cada mano la presencia y ausencia de luz añadida y movimiento de cámara. Las cuatro condiciones comparten anatomía y curva de base.

Se conservan por separado las detenciones con un límite programado de 88 % a menos de 90 % y su subconjunto de 89 % a menos de 90 %. Una detención suave puede quedar por debajo de su límite durante todo el video. Por eso se registra también el máximo observado en la curva latente de 38 muestras bajo iluminación constante. Se calcula como uno menos el menor déficit de color. Las muestras centrales están separadas por 0,25 s entre 0,50 y 9,75 s desde la retirada programada. El máximo de esta retícula puede diferir del máximo de la trayectoria continua.

## Lectura del detalle por pareja

Los archivos `Gemelos257.csv` y `GemelosConfirmacion.csv` tienen una fila por pareja. Los índices de posición, coordenadas, fotogramas y ventanas empiezan en cero. Se calcula primero la diferencia entre la recuperación y el control, conservando el signo. Las comparaciones de igualdad son exactas para los valores almacenados. Una casilla sin instante indica que no apareció una diferencia antes del fin de las observaciones o que el estado de seguimiento no permitió la comparación.

| Columnas | Qué representan |
|---|---|
| `group`, `seed`, `slot`, `control` | Grupo, mano y posiciones en el manifiesto |
| `start`, `positiveOnset`, `controlOnset` | Segundos desde el comienzo de cada película. El primero es la retirada programada y los otros dos son las marcas estimadas |
| `t90` | Tiempo programado de recuperación, medido desde la retirada |
| `limit`, `maxOnGrid` | Fracción límite programada del control y máximo de la curva latente muestreada |
| `forkFrame`, `forkSeconds` | Primer fotograma en que las trayectorias latentes se separan según el simulador y tiempo correspondiente desde la retirada programada |
| `canonicalSeconds` | Primera muestra de color reconstruido bajo iluminación fija con alguna diferencia en las 13 zonas |
| `pixelFrame`, `pixelSeconds` | Primer fotograma con algún píxel distinto después de decodificar el video y tiempo correspondiente desde la retirada programada |
| `width`, `height`, `imageX`, `imageY`, `imageChannel`, `imageDelta`, `changedPixels` | Dimensiones de la imagen nativa, ubicación desde la esquina superior izquierda, componente RGB y diferencia de mayor magnitud en ese primer fotograma. Se cuenta cada píxel cambiado una sola vez |
| `status`, `restEqual` | Disponibilidad y coincidencia del origen temporal. Si es comparable se informa igualdad del reposo registrado en RGB y calidad |
| `tissueWindow`, `tissueSeconds`, `coreSeconds` | Primera ventana cerrada con cambios RGB en los 127 puntos de tejido y momento de cierre. La última columna restringe el cotejo a los 13 puntos originales |
| `point`, `x`, `y`, `channel`, `deltaRGB`, `changedPoints` | Punto con mayor cambio absoluto de canal en la primera ventana divergente, su coordenada nominal en la retícula del 80, canal, cambio y número de puntos del pulpejo afectados |
| `haloSeconds`, `shaftSeconds`, `qualitySeconds` | Primer cierre con cambios en las ocho referencias del halo, los 15 puntos de falange y la calidad de seguimiento de cualquiera de los 150 puntos, respectivamente |
| `atlasSeconds`, `featuresSeconds` | Primer cierre con diferencias en los 192 descriptores del atlas y en los 92 canales físicos derivados |
| `persistent01Seconds`, `persistent1Seconds` | Segundo de dos cierres consecutivos con diferencia del mismo signo entre las medianas espaciales de verde menos rojo de los 127 puntos. Las magnitudes deben superar 0,1 o 1 unidades RGB, respectivamente, en ambos cierres |

Los tiempos con sufijo `Seconds` se refieren a la retirada programada. Para las ventanas de señal se toma el origen estimado común y se suma 0,625 s más 0,25 s por cada incremento de índice. Se expresa ese cierre con respecto a la retirada programada. Al comparar plazos no se imputan valores posteriores al último cierre disponible.

El primer fotograma diferente se obtiene por decodificación consecutiva. Otra lectura busca el fotograma anterior y confirma igualdad exacta, luego vuelve a comprobar la diferencia y localiza el píxel. Cuando todos los cuadros son iguales, el segundo control confirma también la igualdad del último fotograma. La primera diferencia de píxel puede corresponder a la compresión, el reflejo u otra zona. La coordenada de la retícula expresa la posición nominal del tejido rastreado, en un sistema distinto del píxel nativo. En empates se conserva la primera posición del recorrido de la matriz, con los canales en orden RGB.

## Cómo interpretar el resumen

`Divergencias.json` conserva resultados separados para el examen y la confirmación, con recuentos por grupo y subconjuntos de límite y contraste. Para cada plazo, `comparable` incluye solo pares que alcanzan ese instante. `stillEqual` cuenta los que mantienen la igualdad de todas las muestras de la señal evaluada hasta el plazo inclusive, desde el inicio de las muestras posteriores a la retirada. Se usa una tolerancia de 10⁻⁸ s al comparar relojes. Una diferencia que aparece y desaparece ya rompe esa igualdad. `sustained` exige dos cierres consecutivos y no cuenta fluctuaciones aisladas. Los umbrales de persistencia son descriptivos.

`medianDelayIfDifferent` es la mediana de los tiempos de primera diferencia menos el T90 programado, solo en pares que llegan a diferenciarse. Un valor negativo indica que la diferencia aparece antes de ese T90. El seguimiento utiliza la grabación completa. Las comparaciones de ventanas anteriores no acreditan que una aplicación en vivo pudiera tomar la misma decisión en ese momento. No se utiliza ningún dato de estas parejas para calibrar un candidato.
