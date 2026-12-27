# Capilar 324–328 · ¿Qué información se pierde al grabar?

**Se mantiene el lector 244 como referencia de investigación.** Al conservar el color previo a la compresión, 244 acertó 32 de 96 recuperaciones frente a 22 al leer el archivo H.264 de las mismas escenas. También subió el error medio. El lector experimental 328 produjo una falsa alarma nueva en la frontera de 8 segundos. La aplicación conserva el motor habitual de Swift y añade un laboratorio independiente de captura.

[Visor de videos y resúmenes locales](Capilar328.html) · [Protocolo previo](Protocolo.md) · [Decisión antes del examen](Decision.md) · [Auditoría](Resultado329.json) · [Reproducción](Reproducir.md)

## Lo que ve el lector

La medición es el tiempo desde el primer movimiento sostenido de retirada del operador hasta recuperar el 90 % del cambio de color del pulpejo. La verdad de referencia es la del simulador. La decisión se toma a los 9,9 s de la retirada estimada. La salida experimental informa **≥8 s** a partir de ese límite. Para evaluar errores se conserva el tiempo interno. Si a la hora de decidir todavía no hubo cruce, cualquier cifra es una falsa alarma. Una lectura válida puede ser imprecisa. El acierto exige error absoluto estrictamente inferior a 0,5 s.

### La captura importa incluso con el lector congelado

En 96 manos distintas del examen principal comparamos exactamente las mismas escenas tras cuatro rutas de codificación. Cada fila contiene 96 recuperaciones de 6 a menos de 8 s y 96 detenciones. Las cuatro filas son dependientes. El RGB se conservó sin pérdida a la entrada del codificador del simulador. El teléfono entrega una señal que ya pasó por su propia cámara y procesamiento de imagen.

| Entrada a 244 | Cifras válidas | Cobertura | Aciertos | Acierto entre válidas | Error medio absoluto | Alarmas |
|---|---:|---:|---:|---:|---:|---:|
| H.264 4:2:0 | 23 | 24,0 % | 22 | 95,7 % | 0,215 s | 0 |
| RGB sin pérdida | 35 | 36,5 % | 32 | 91,4 % | 0,241 s | 0 |
| HEVC 4:2:0 | 25 | 26,0 % | 22 | 88,0 % | 0,228 s | 0 |
| H.264 4:4:4 | 18 | 18,8 % | 13 | 72,2 % | 0,392 s | 0 |

Con RGB, 11 abstenciones pasaron a aciertos, dos a errores y se perdió un acierto previo. El aumento neto de aciertos sobre todas las recuperaciones fue de 10,4 puntos porcentuales, con intervalo percentil de 4,2 a 17,7 al remuestrear manos. La cobertura subió 12,5 puntos, intervalo de 5,2 a 19,8. En las 22 escenas medidas en ambos formatos el error de 244 subió de 0,202 a 0,209 s. El cambio de entrada incrementó el número útil de lecturas, aunque también aumentó el riesgo de error entre las admitidas. Con 316 los aciertos pasaron de 23 a 34 y con 328 de 23 a 33. [Comparación por escena](Efecto329.json).

En 4 de 96 pares H.264 4:2:0, 1 HEVC y 2 H.264 4:4:4 la primera diferencia entre películas se retrasó más de medio segundo después del primer fotograma posible del T90. En RGB ocurrió en 0 de 96. Una diferencia en cualquier píxel puede proceder del propio codificador. Las tasas de bits de los códecs fueron distintas. [Diseño](codec324.md) y [señal](CodecSenal.json).

### Cambiar el modelo con el formato fijo

| Grupo | Lector | Cifras / recuperaciones | Cobertura | Aciertos | Acierto entre válidas | Error medio absoluto | Alarmas / controles |
|---|---|---:|---:|---:|---:|---:|---:|
| Principal H.264 | 244 | 95/384 | 24,7 % | 82 | 86,3 % | 0,214 s | 0/384 |
| Principal H.264 | 316 | 97/384 | 25,3 % | 84 | 86,6 % | 0,214 s | 0/384 |
| Principal H.264 | 328 | 97/384 | 25,3 % | 83 | 85,6 % | 0,219 s | 0/384 |
| Confirmación RGB | 244 | 35/96 | 36,5 % | 32 | 91,4 % | 0,241 s | 0/96 |
| Confirmación RGB | 328 | 36/96 | 37,5 % | 33 | 91,7 % | 0,243 s | 0/96 |
| Frontera de 7,5 a <8,5 s | 244 | 53/384 | 13,8 % | 50 | 94,3 % | 0,239 s | 0/384 |
| Frontera de 7,5 a <8,5 s | 328 | 53/384 | 13,8 % | 50 | 94,3 % | 0,239 s | 1/384 |

En el examen principal se añadieron tres cifras, dos correctas. Se perdió una correcta por el veto de iluminación. Con guante se pasó de 24 a 26 aciertos en 200 recuperaciones, sin guante de 58 a 57 en 184. El intervalo de cambio en aciertos sobre todas las recuperaciones va de −0,60 a +1,26 puntos porcentuales al reponderar por mano. Es compatible con pérdida o ganancia. Los intervalos de 328 contuvieron el tiempo real en 90/97 lecturas del examen y en 35/36 de la confirmación RGB. Sus anchuras medianas fueron 1,17 y 1,21 s. Un intervalo que incluye la fecha real no garantiza un error menor de medio segundo.

Se mantuvieron 14 ausencias en las 2.304 filas de 288 manos. Contando las diferentes versiones de los archivos, 244 y 328 suman 249 cifras válidas y 221 aciertos cada uno. 328 añade una alarma. En las 48.096 filas históricas hubo 5.173 → 5.217 cifras, 4.713 → 4.765 aciertos, 38 → 9 alarmas y 68 → 44 errores ≥1 s. **Una de esas nueve alarmas y tres errores grandes son nuevos**. El control histórico nuevo es la mano 19300030. Los errores grandes se distribuyeron entre un destello en una copia y dos vistas de la mano 20200042 con T90 de 8,61 s, estimadas por debajo de 8 s. El archivo incluye 1.056 copias deliberadas y constituye una prueba retrospectiva. Se conservaron todos los aciertos históricos de menos de 3 s. Las comparaciones por video impidieron aprobar 328 pese a la reducción de errores totales.

## Comprobación adicional con otras 96 manos de 7,5 a menos de 8,5 s

Después de observar la falsa alarma se generó una serie secundaria con semillas 27500001 a 27500096, incluidas 45 manos con guante. Se aplicaron los lectores congelados. Cada mano aporta un cruce y una detención, en H.264 nativo y RGB sin pérdida. Son 384 archivos adicionales separados del examen. [Resultados secundarios](Frontera329.json).

| Entrada a 244 | Cifras / 96 | Cobertura | Aciertos | Acierto entre válidas | Error medio | Alarmas / 96 |
|---|---:|---:|---:|---:|---:|---:|
| H.264 4:2:0 | 13 | 13,5 % | 12 | 92,3 % | 0,248 s | 0 |
| RGB sin pérdida | 29 | 30,2 % | 25 | 86,2 % | 0,325 s | 0 |

RGB conservó los 12 aciertos y sumó 13. Añadió también tres errores de al menos 0,5 s. El aumento neto de aciertos fue de 13,5 puntos porcentuales, con intervalo percentil de 7,3 a 20,8. En los 13 casos comunes el error medio subió de 0,248 a 0,272 s. 328 produjo los mismos recuentos que 244 en esta prueba.

**El límite de 8 s sigue siendo un problema.** Entre las 48 recuperaciones de al menos 8 s, 244 midió 5 con H.264 y situó 3 por debajo del límite. Con RGB midió 11 y situó 8 por debajo. Puede haber un error de clasificación incluso si la cifra cumple la tolerancia de medio segundo. Las cero alarmas en este grupo solo indican que no se emitió una cifra en una detención o antes del cruce. El resultado respalda investigar un intervalo explícito cuando hay incertidumbre alrededor del límite.

## Qué enseñaron los fallos

Se recuperó el RGB de seis pares seleccionados después del examen y se verificó que el H.264 regenerado coincidiera byte por byte con el original. Estos ejemplos explican errores y no son otra muestra de validación. [Datos originales y reconstruidos](Fallos329.json).

* **Alarma en 27400068.** En la toma limpia, la detención al 89,07 % obtuvo 7,30 s. La puntuación de cruce alcanzó 0,984 y la de la cola 0,987. Al congelar artificialmente el color también cayó la confianza. Esa prueba era insuficiente para distinguir una evolución hacia un nivel cercano al 90 % de una que sí lo cruzó. En RGB la puntuación de cruce cayó a 0,037 y se rechazó el control, manteniendo 7,41 s para la recuperación verdadera de 7,64 s. El cambio de formato afecta también al registro y al preprocesamiento. La prueba no aísla un único mecanismo óptico.
* **Señal inaccesible en 27200022.** La recuperación de 6,88 s y la detención al 89,80 % entregaron exactamente la misma matriz de 38 × 92 valores hasta decidir. Solo cambiaban los tres últimos fotogramas del archivo, desde 9,93 s. 328 se abstuvo en ambos. Con RGB midió 6,85 s y se abstuvo en la detención.
* **Caso contrario en 27200003.** La cifra de 6,34 s fue correcta para un T90 de 6,47 s en H.264 y se perdió con RGB. Conservar el color ayuda en promedio y no resuelve todos los casos.

Entre las 289 recuperaciones que 244 omitió en el examen, 153 quedaron fuera del filtro de elegibilidad, 114 fallaron el criterio de cruce, 19 el temporal y 3 se admitieron. La primera categoría combina calidad óptica y límites del modelo. La rama de detención artificial no vetó ninguna de estas 289. La puntuación de 0,98 por sí sola dejó pasar un control tanto en examen como en frontera. El error de Brier de la puntuación de cruce fue de 0,105 en el grupo de formatos H.264 nativo y de 0,053 en RGB, restringido a perfiles disponibles. [Auditoría de confianza](Confianza329.json).

## Qué cambió en los cinco ciclos

1. **324.** Se conservaron las entradas RGB previas al codificador, se verificaron huellas de los fotogramas y se compararon cuatro formatos. Se inició la instrumentación de cámara del iPhone.
2. **325.** Se entrenaron ocho redes temporales en cuatro familias con dos réplicas. Se compararon el entrenamiento con archivos comprimidos, el agregado de RGB, la evidencia cromática tardía y la penalización de detenciones difíciles. Hay 5.709 perfiles para entrenamiento y 1.915 para elegir paso. Se agregaron 71 y 24 manos con cuartetos completos respectivamente. Se excluyó la mano incompleta 27000018.
3. **326.** Se estimó la evidencia de las últimas 12 ventanas de 250 ms en 13 zonas respecto a dos referencias. Se midió cómo cambia la predicción al interrumpir la tendencia respecto a la falange cerca de medio segundo antes de la fecha candidata.
4. **327.** Se separó la puntuación de cruce de la probabilidad estimada de acertar el tiempo si hubo cruce. Se evaluaron dispersión, riesgo de exceder los 8 s y un cuantil del error. En las 379 recuperaciones con geometría utilizable del examen, el reloj interno de comparación acertó 259 fechas y la mediana de los seis relojes expuestos a RGB acertó 244. No se justificó reemplazar las fechas aceptadas.
5. **328.** Se congelaron el lector y las reglas. Se calibraron intervalos en una serie distinta y se evaluaron nuevas admisiones y vetos por caso. El laboratorio **Directa 328** del iPhone compara el mismo tramo de cámara y del MOV usando 13 zonas con una traslación común estimada por textura. Conserva únicamente un resumen al exportar. Este laboratorio no cambia el T90 del teléfono.

El ensayo sintético de 40 s en el Mac emparejó 1.200/1.200 cuadros a 1080p, con desfase máximo de 0 µs y una oclusión excluida. El error medio absoluto del cambio de R−G fue de 0,718 niveles en 15.405 ventanas de 250 ms y 0,627 en 15.080 ventanas de 1 s. Son ventanas superpuestas y unidades de color, no errores de tiempo. Falta medir en el sensor del teléfono y comprobar el retorno de la trayectoria tras ocluir el pulpejo. El visor admite el resumen JSON de Directa 328 sin transmitirlo.

## Ejecución y límites

Cuatro NVIDIA L4 de Google Cloud Run en dos regiones, con 169,5 s de solapamiento de las cuatro. Se completaron 24.000 pasos y 3.072.000 presentaciones de perfiles y 192.000 de cuartetos, con repeticiones. Solo se subieron los perfiles sintéticos y el código de entrenamiento. El costo estimado de cómputo con arranque fue de US$0,416 y el acumulado estimado de US$32,165 sobre US$100, sujeto a facturación efectiva. Se retiraron dos trabajos, un depósito temporal y una cuenta. Se comprobaron los mismos servicios y permisos que al inicio. [Registro de ejecución](nube/Nube.json) y [tarifas de Cloud Run](https://cloud.google.com/run/pricing).

Se solicitó revisión de la [consulta técnica](Consulta.md) a Gemini Neon con esfuerzo xhigh y a Claude con Opus 5.6 y esfuerzo máximo. El informe de uso de Claude indicó el modelo solicitado, pero el cliente emitió un aviso de modelo desconocido. No se pudo verificar su identidad de forma independiente. Se incorporaron la separación de cruce y error condicional, la inclusión de controles y la prueba de detención artificial. El denominador de la consulta anterior se aclara como 562 omisiones, de las cuales 542 carecían de propuesta y 20 tenían alguna propuesta. El análisis y la decisión final se basan en los resultados congelados.

Los resultados son técnicos y sintéticos. No hay validación clínica ni comparación nueva con personas. El siguiente estudio debe medir si los cambios débiles observados en las mismas zonas del iPhone sobreviven al MOV y obtener una referencia de retirada y recuperación independiente del clasificador. La reserva 2.1.5 permanece intacta.
