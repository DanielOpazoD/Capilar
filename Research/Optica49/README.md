# Capilar 49 · Cuánto de lo que cambia es luz

**En el examen principal, la versión 49 añadió 31 mediciones y 26 aciertos con menos de medio segundo de error. Los 38 falsos positivos fueron los mismos que en 48T.** La corrección de los reflejos redujo cerca de dos tercios de la diferencia en la curva de color. El avance al medir el tiempo fue menor.

Este es un lector de investigación en Python con datos sintéticos. Las aplicaciones de Mac y iPhone conservan su algoritmo. El estudio no demuestra rendimiento en pacientes, equivalencia con el ojo humano ni beneficio clínico.

## Qué se logró medir

Se mantuvo el T90 del pulpejo presionado desde el primer movimiento de retirada. Solo se observaron los primeros 10 s. De 3.696 escenarios de 1.032 manos, 2.040 alcanzaron el 90 % en esa ventana y 1.656 quedaron sin cruce. Se necesitaba emitir una vez ocurrido el cruce para que una cifra contara como válida. Además se exigió error absoluto inferior a 0,50 s para contarla como acierto.

| Motor | Mediciones válidas | Cobertura de los 2.040 cruces | Aciertos | Error absoluto medio | Aciertos antes de 5 s adicionales | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 48T, referencia principal | 524 | 25,7 % | 317 | 0,590 s | 281 | 38 |
| 48C, referencia secundaria | 529 | 25,9 % | 320 | 0,590 s | 282 | 38 |
| 49T, solo ajuste de la hora | 524 | 25,7 % | 324 | 0,529 s | 301 | 38 |
| 49 sin la red de reflejos | 546 | 26,8 % | 338 | 0,532 s | 307 | 38 |
| **49 completo** | **555** | **27,2 %** | **343** | **0,533 s** | **311** | **38** |

El error medio se calcula sobre las respuestas válidas de cada fila. En las **524 respuestas comunes** de 48T y 49 bajó de 0,590 a 0,524 s. Mejoró en 315, empeoró en 201 y quedó igual en 8. La reducción media fue de 0,066 s, con intervalo del 95 % de 0,046 a 0,087 s. Los 5.000 remuestreos por mano sitúan la ganancia de cobertura entre 20 y 44 casos y la de aciertos entre 8 y 45. Frente a 48C se ganaron 29 mediciones y se perdieron tres.

De las 31 mediciones recuperadas, 18 acertaron y el error medio fue 0,682 s. La versión 49 acertó en el 61,8 % de las mediciones válidas, equivalente al **16,8 % de todos los cruces**. Emitió 593 cifras en total y se abstuvo en los otros 3.103 escenarios. De los 1.485 cruces sin medición válida, uno tuvo una emisión prematura y 1.484 quedaron sin cifra. Entre estos últimos hubo 1.129 con recuperación ambigua, 217 sin mapa a tiempo, 104 de bajo contraste, 13 con relojes discordantes, 13 sensibles al color de reposo y 8 sin reposo.

### Dónde funcionó y dónde retrocedió

| T90 del simulador | Cruces | Cifras 48T → 49 | Aciertos 48T → 49 |
|---|---:|---:|---:|
| Menos de 2 s | 235 | 104 → 104 | 76 → 71 |
| 2 a <3 s | 297 | 127 → 130 | 102 → 100 |
| 3 a <4 s | 321 | 124 → 128 | 79 → 78 |
| 4 a <5 s | 333 | 96 → 105 | 35 → 53 |
| 5 a <6 s | 355 | 56 → 70 | 18 → 32 |
| 6 a <8 s | 369 | 17 → 18 | 7 → 9 |
| 8 a 10 s | 130 | 0 → 0 | 0 → 0 |

- En las escenas con guantes hubo 286 cifras y 183 aciertos en 1.026 cruces, frente a 264 y 166. Con tres dedos hubo 108 cifras y 67 aciertos en 577 cruces, frente a 101 y 65.
- El punto de contacto cayó en el dedo objetivo en las 593 emisiones. Esto comprueba el sitio estimado, con un error medio de inicio de 0,027 s. Identificar el dedo no resuelve por sí solo el final. Tras una pausa hubo 42 cifras válidas y 7 aciertos en 336 cruces.
- Se mantuvieron 37 falsos en los 1.656 casos sin cruce (2,23 %) y una emisión prematura. De los 37, 32 pertenecen a 600 detenciones difíciles al 89 %. No hubo falsos entre las 384 tomas sin blanqueamiento. La prueba comprueba cada caso para impedir compensar un falso nuevo con otro eliminado.
- Los 593 cierres se reprodujeron a partir de MP4 cortados físicamente en la emisión. La rama óptica tardía intervino 34 veces. En 31 recuperó una medición y en tres se adelantó a una emisión válida posterior de 48T. En estas 34 tomas, retirar el reposo bloqueó la rama. Las 27 combinaciones de banco y vía probadas con el lector individual coincidieron con el examen.

## Qué logró la red óptica por sí sola

En 192 manos, se grabó la misma recuperación con luz de base y con un reflejo añadido. Se repitió el experimento con una cámara de respuesta automática. Cada video se leyó de manera independiente. Para la evaluación se compararon 31 instantes de contraste del pulpejo respecto a la falange con la toma sin reflejo de la misma mano. Las unidades de la tabla son de contraste logarítmico, no segundos.

| Cámara | Pares con mapas en ambas tomas | Diferencia sin corregir | Tras corregir | Mejoraron | Alteración al corregir una toma limpia |
|---|---:|---:|---:|---:|---:|
| Sin ajuste automático añadido | 155/192 | 4,684 | 1,610 | 141/155 | 0,248 |
| Con ajuste automático | 159/192 | 4,553 | 1,564 | 149/159 | 0,208 |

**Con luz de base, 49 midió 95/192 recuperaciones. Al añadir brillo midió 25/192.** Solo se pudieron comparar dos tiempos válidos en 20 pares, con una diferencia mediana de 0,255 s. Con ajuste automático la cobertura pasó de 86 a 21 y solo quedaron 17 pares comparables. En el banco completo con reflejos hubo 119 cifras y 57 aciertos en 1.124 cruces, frente a 111 y 54 de 48T.

Frente al mismo sistema reentrenado sin la red de reflejos, la versión completa ganó nueve mediciones netas (intervalo de 1 a 18) y cinco aciertos (de −5 a 14). En los 543 casos comunes el cambio de error fue −0,006 s (de −0,016 a +0,004 s). La mejora de la señal está mejor sustentada que una ventaja de precisión atribuible solo a esta red. En la tabla general también interviene la corrección temporal.

## Qué se pierde al grabar

Una pareja de la mano 1504028 tiene exactamente los mismos bytes en dos historias. En una, la señal se detiene en el 89 %. La otra se reanuda y alcanza el 90 % a los 9,884 s. Antes de codificar, las historias diferían desde 9,567 s en 14 de los 427 cuadros y por un máximo de un nivel RGB sobre 255. Con H.264 a CRF 28 se perdió esa diferencia. Al bifurcar el flujo original y usar CRF 12 se distinguieron los 14 cuadros. El lector se abstuvo en ambos casos y con ambas calidades. La última muestra central del corrector es a los 9,6 s y la segunda oportunidad empieza a los 9,8 s. El límite temporal también restringe la medición.

En la [exploración de compresión](datos/Compresion49.json) se tomaron cinco escenarios de cada una de las mismas 192 manos de cámara. Se verificó que el primer codificador recreaba los archivos originales exactamente. El segundo recibió los mismos píxeles antes de comprimir. En las 960 escenas, la cobertura pasó de 121 a 149 sobre 576 cruces, los aciertos de 68 a 101 y los falsos de 3 a 0. Se ganaron 54 cifras y se perdieron 26. De los 33 aciertos netos, 29 procedían de recuperaciones continuas sin reflejo añadido. Es una exploración sobre datos ya vistos.

### ¿Se repite el efecto en otras manos?

La [réplica fijada de antemano](PlanCompresion.md) utilizó 144 manos nuevas. Cada mano aportó cinco escenas con dos codificaciones. Se ensayaron 1.440 MP4 de 720 historias, con 432 cruces y 288 controles por calidad.

| Lector y codificación | Cifras válidas | Aciertos | Error medio | Cierres falsos |
|---|---:|---:|---:|---:|
| 48T, original | 84 | 49 | 0,644 s | 3 |
| 49, original | 93 | 51 | 0,605 s | 3 |
| 48T, menor compresión | 98 | 65 | 0,578 s | 1 |
| 49, menor compresión | 116 | 78 | 0,512 s | 1 |

Con 49 se recuperaron 40 cifras y se perdieron 17. No aparecieron falsos nuevos. Se evitaron dos, pero quedó uno en un control detenido. En las 76 mediciones comunes el error bajó de 0,550 a 0,406 s. El intervalo del 95 % de la reducción abarca 0,045 a 0,248 s. Las ganancias netas fueron 23 cifras (7 a 39) y 27 aciertos (aproximadamente 12 a 43). El volumen de archivos subió de 272 MB a 1.780 MB. La comparación cambia la codificación de los fotogramas originales. Recodificar un archivo que ya perdió la información no reproduce el experimento.

En la [ampliación factorial](datos/Factorial49.json) se completaron las ocho combinaciones de exposición, reflejo y compresión de las mismas 192 manos del examen. Las cuatro tomas adicionales por mano en menor compresión incluyen dos de la exploración y dos nuevas. Sin automatismo, los aciertos pasaron de 56 a 87 sin reflejo y de 14 a 19 con reflejo. Con automatismo pasaron de 55 a 84 sin reflejo y se mantuvieron en 12 con reflejo. El contraste de interacción triple fue −3 con intervalo de −21 a 16. Estos tres factores deben estudiarse juntos y la evidencia para una interacción triple específica sigue siendo insuficiente.

## Decisión

49 satisface las reglas de ampliación respecto de 48T en el examen principal. Se conserva como candidato de investigación, con 48T reproducible como control. En los videos sintéticos vale la pena conservar el original con menos pérdida cuando sea posible. La cantidad de archivos, las pérdidas individuales, la sensibilidad al brillo y la ausencia de una referencia externa impiden extrapolar esta elección a un ajuste concreto de iPhone. Se mantiene el T90 y se reserva el extremo de la ventana para reconocer incertidumbre.

Gemini Neon recomendó aislar las muestras afectadas mientras pasa el brillo, contrastar respuestas de cámara, usar controles sin blanqueamiento y evaluar los mismos casos. Fable 5.2 recomendó cruzar los factores e investigar si distintas historias dejan imágenes indistinguibles. Se aplicaron esas pruebas y se conservó su propuesta de proyectar el color en el plano perpendicular al del brillo como hipótesis pendiente. Aun con la red, la diferencia mediana entre tiempos con y sin brillo supera los 0,25 s en ambos modos de cámara. No se ha demostrado invariancia.

[Diseño original](Plan.md) · [Método y reproducción](Metodo.md) · [Examen principal](datos/Resultados49.json) · [Pruebas de lectura](datos/Pruebas49.json) · [Réplica](datos/Replica49.json)
