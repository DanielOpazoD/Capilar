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

## Dónde aparecen las primeras diferencias

En el [examen](Gemelos257.csv) se pudieron alinear 662 de 672 parejas. En diez faltaba al menos un perfil. Las 192 parejas de la [confirmación](GemelosConfirmacion.csv) tenían ambos perfiles. En ambos bancos, todas las parejas con perfiles compartían el mismo origen estimado y el mismo registro de reposo. En ningún caso se observó una diferencia en los puntos, el atlas o los canales derivados antes del primer cambio de píxel.

### Parejas todavía idénticas en cada plazo

Cada celda cuenta las parejas que conservaban exactamente la misma señal hasta el plazo, sobre las comparables. Los plazos se anclan en el T90 conocido de la película que cruza. Para los grupos de 89 % se distingue el techo programado del máximo realmente alcanzado en la retícula latente. En los dos casos el límite superior es menor de 90 %.

| Grupo y señal | T90 | +0,25 s | +0,50 s | +1 s |
|---|---:|---:|---:|---:|
| Examen, píxeles | 34/672 | 3/672 | 3/672 | 2/654 |
| Examen, 127 puntos | 91/662 | 11/662 | 3/659 | 2/638 |
| Examen, 92 canales | 90/662 | 11/662 | 3/659 | 2/638 |
| Examen, techo de 89 %, 92 canales | 69/233 | 9/233 | 3/232 | 2/225 |
| Examen, máximo de 89 %, píxeles | 32/163 | 3/163 | 3/163 | 2/161 |
| Examen, máximo de 89 %, 92 canales | 68/156 | 9/156 | 3/155 | 2/153 |
| Confirmación, píxeles | 6/192 | 3/192 | 1/192 | 0/192 |
| Confirmación, 92 canales | 33/192 | 4/192 | 1/192 | 0/192 |
| Confirmación, máximo de 89 %, píxeles | 5/64 | 2/64 | 0/64 | 0/64 |
| Confirmación, máximo de 89 %, 92 canales | 32/64 | 3/64 | 0/64 | 0/64 |

### Cuándo persiste la diferencia de color

Aquí se cuentan las parejas que **ya alcanzaron** dos ventanas consecutivas de diferencia de igual signo en la mediana de verde menos rojo. El análisis se restringe al máximo muestreado de 89 % a menos de 90 %. Agrupa 81 manos para el examen y 16 para la confirmación. Las condiciones de luz y movimiento dentro de cada mano están correlacionadas.

| Grupo y diferencia mínima en unidades RGB | T90 | +0,25 s | +0,50 s | +1 s |
|---|---:|---:|---:|---:|
| Examen, > 0,1 | 15/156 | 42/156 | 81/155 | 139/153 |
| Examen, > 1 | 3/156 | 5/156 | 9/155 | 52/153 |
| Confirmación, > 0,1 | 4/64 | 13/64 | 33/64 | 51/64 |
| Confirmación, > 1 | 0/64 | 0/64 | 2/64 | 18/64 |

Hay una distancia entre distinguir dos archivos y disponer de una señal de color estable. Por ejemplo, a +0,50 s en la confirmación las 64 parejas ya mostraban alguna diferencia en los 92 canales, pero solo 33 superaban 0,1 unidades RGB durante dos cierres y dos superaban una unidad. Se necesitarían nuevas pruebas para trasladar esta observación a un criterio de decisión aplicado a videos individuales.

### Dos casos con imágenes idénticas más de un segundo después del T90

Ambos pertenecen al reto lento, posiciones 0 y 1, sin perturbación añadida y con contraste base. La tabla usa segundos desde la retirada. Las coordenadas indican el píxel con mayor cambio en el primer cuadro divergente. Los dos cambios máximos fueron de −7 unidades de rojo.

| Mano | Máximo del control | T90 | Primera separación latente a 30 fps | Primer cuadro diferente | Píxel (x, y) | Primer cambio de tejido |
|---|---:|---:|---:|---:|---:|---:|
| 17300049 | 89,065 % | 6,575 | 6,200 | 357 a 8,167 | (17, 27) | 8,342 |
| 17300080 | 89,882 % | 6,788 | 6,767 | 355 a 8,100 | (30, 90) | 8,125 |

En la segunda mano cambian inicialmente cinco puntos de los 127, con el cambio mayor en el punto 65. Los 13 puntos centrales tardan una ventana adicional, hasta 8,375 s. En total, 13 de 662 parejas del examen mostraron cambios fuera de los 13 puntos antes que dentro de ellos. En la confirmación ocurrió en 0 de 192. Por sí sola, la densidad de puntos no garantiza una mejor lectura.

Los dos casos de la tabla tienen la misma secuencia de imágenes decodificadas hasta 1,592 y 1,312 s después del cruce, respectivamente, cuando aparece el primer cambio. Un lector que solo reciba esas imágenes previas no dispone de evidencia visual para distinguir los dos desenlaces. Una predicción anticipada seguiría siendo una hipótesis incluso si acertara el tiempo.
