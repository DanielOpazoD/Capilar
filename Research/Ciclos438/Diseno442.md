# Capilar 442 · Qué cambia al modificar solo la luz o el movimiento

## Hipótesis

Una comparación útil para estimar el T90 debe conservar la conclusión al cambiar la luz o mover la cámara dentro de márgenes observables. Por el contrario, si dos películas con desenlaces distintos se vuelven idénticas después de la compresión, un lector determinista que reciba exactamente esas imágenes dará la misma respuesta para ambas. En esas condiciones se vuelve imposible acertar la llegada y abstenerse en su control a la vez.

## Banco y unidad de análisis

Selección prospectiva de 48 manos artificiales. El examen usa las semillas 31011001–31011024 y la réplica 31012001–31012024. El calendario de 436 y 436R se reutiliza con manos nuevas. Hay 48 tiempos diferentes en pasos de 1/30 s, con 13 manos entre 7,8 y 8,2 s inclusive. Para una llegada, el T90 de referencia es el primer cuadro en que la curva latente queda con un déficit de color de hasta el 10 % desde la retirada. Las detenciones y los controles sin evento carecen de T90. Su banda indica el tiempo de la llegada correspondiente.

| Serie | Tiempo de referencia | Manos | Con guante | Llegadas | Detenciones | Sin evento |
|---|---:|---:|---:|---:|---:|---:|
| Examen | 2 a <6 s | 6 | 2 | 48 | 48 | 24 |
| Examen | 6 a <7 s | 6 | 5 | 48 | 48 | 24 |
| Examen | 7 a <8 s | 6 | 2 | 48 | 48 | 24 |
| Examen | 8 a 8,5 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 2 a <6 s | 6 | 5 | 48 | 48 | 24 |
| Réplica | 6 a <7 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 7 a <8 s | 6 | 1 | 48 | 48 | 24 |
| Réplica | 8 a 8,5 s | 6 | 3 | 48 | 48 | 24 |
| Total | 2 a 8,5 s | 48 | 24 | 384 | 384 | 192 |

El guante corresponde al operador. Hay 20 archivos correlacionados por mano y se deben remuestrear juntos. Se simulan diez segundos después de la retirada. El horizonte del lector llega a 9,90 s. Las condiciones programadas son desafíos deliberados y carecen de una prevalencia clínica estimada.

## Contrastes dentro de la misma mano

Cada mano incluye una curva Hill y otra de dos componentes. Cada una se renderiza con recuperación completa y con una detención al 88 %, 89 %, 89,5 % o 89,9 %. Un quinto original representa la ausencia de un evento. En cada original se generan dos versiones RGB variando un único factor tras la retirada. Se codifica cada versión dos veces en H.264, a CRF 18 y 28. El segundo valor aplica mayor compresión.

- En 24 manos se mantiene fijo el estado de movimiento dentro de cada familia y se cambia solo la iluminación. Si la familia Hill tiene movimiento añadido, la doble se deja con su movimiento original y viceversa.
- En las otras 24 manos se mantiene fija la iluminación dentro de cada familia y se cambia solo el movimiento. Si la familia Hill se atenúa, la doble conserva su luz original y viceversa.
- En todos los controles sin evento se varía el movimiento con luz fija. La luz elegida se equilibra por serie y banda.

En cada mano hay así cuatro combinaciones de luz y movimiento para las llegadas y las mismas cuatro para las detenciones. Cada serie contiene tres manos por eje de intervención en cada banda. La réplica invierte el eje programado en el examen para repartir cada tope de detención entre ambos ejes por igual. Cada nivel de tope dispone de seis manos por eje en el conjunto. El eje por sí solo está ligado al tope dentro de una serie. Los niveles de contraste inicial tampoco están equilibrados dentro de cada eje. La comparación principal es el cambio entre dos versiones de la misma trayectoria, con la misma mano, desenlace y compresión. Una interacción completa luz × movimiento dentro de una misma trayectoria requeriría cuatro versiones RGB de cada original y queda fuera de este diseño.

La variación lumínica aplica una tabla decreciente a los tres canales RGB con pérdidas relativas asintóticas de 1,3 %, 6,1 % y 7,6 % multiplicadas por un factor uniforme de 0,75 a 1,3. El tiempo característico varía entre 0,65 y 2,45 s. La variación de movimiento añade una traslación afín de la imagen con interpolación y réplica del borde. La condición de referencia mantiene el movimiento propio del simulador. Se aplica la misma ley de cámara en examen y réplica. Estas transformaciones no cubren todos los cambios posibles de postura, oclusión o iluminación local de una grabación real.

## Trazabilidad

La [auditoría de identidad](Banco442b.json) confirmó 240 originales y 480 versiones RGB antes del códec. No se comparten semillas, claves ni archivos MP4 con los 16.424 registros de las tablas de 370 a 436R ni con los 144 del desafío 406. También se verificó la separación de los RGB originales y transformados de las evaluaciones 412, 418, 424, 430, 436 y 436R, los bancos de entrenamiento 409 y 415 y los lotes de velocidad 412, 418, 424 y 430.

Hay 959 MP4 distintos entre los 960 archivos. En la mano 31011011, una llegada a 7,667 s y una detención al 88 % de la curva doble produjeron un archivo idéntico en CRF 28, con luz original y sin traslación añadida. Las entradas RGB al codificador eran diferentes. Ambas tomas se conservaron.

## Señales ópticas observadas

Se decodificaron los planos YUV de los 960 videos. Se comparó la luminancia Y, en niveles del códec, entre dos versiones de la misma trayectoria en 19 cuadros a intervalos de 0,5 s entre +0,5 y +9,5 s. Se usó el cuadro completo, incluidos los bordes y el fondo. Las 480 intervenciones cambiaron los píxeles decodificados. El resumen siguiente excluye los controles sin evento para que ambos ejes tengan igual número de observaciones.

Para cada pareja se calcula ΔY como versión con la intervención menos referencia. Las columnas de cambio muestran las medianas entre parejas de la media firmada y de la media absoluta. Para medir cuánto se compensan los cambios claros y oscuros, se divide el valor absoluto de la media firmada por la media absoluta. Una razón cercana a uno indica signo coherente. Una razón próxima a cero puede aparecer cuando los cambios de signo contrario se compensan.

| Intervención | Comparaciones | Manos | Cambio firmado | Cambio absoluto | Fracción de muestras alteradas |
|---|---:|---:|---:|---:|---:|
| Atenuación | 192 | 24 | −2,982 | 3,060 | 95,2 % |
| Traslación añadida | 192 | 24 | +0,366 | 9,566 | 84,4 % |

| Intervención | CRF | Mínimo de la razón | Mediana | Máximo |
|---|---:|---:|---:|---:|
| Atenuación | 18 | 0,949 | 0,991 | 1,000 |
| Atenuación | 28 | 0,914 | 0,970 | 0,999 |
| Traslación | 18 | 0,009 | 0,051 | 0,176 |
| Traslación | 28 | 0,006 | 0,051 | 0,188 |

El signo global de la atenuación fue negativo en las 192 comparaciones. La razón mostró intervalos separados para ambas intervenciones en este banco. Esta observación exploratoria exige dos versiones de la misma escena, con el mismo relleno y bajo la perturbación artificial especificada. Ningún lector recibe estas versiones juntas. Para comprobar si el principio aporta información dentro de una sola toma habría que estudiar diferencias entre cuadros, antes y después de registrar el tejido, y distinguir el fondo del pulpejo. Una atenuación global y una recuperación local podrían compartir signo.

## Pérdida de información en llegadas frente a detenciones

Se compararon 384 parejas con la misma escena y cámara cambiando solo el desenlace. Se considera igualdad exacta de los tres planos YUV. La columna de 15 cuadros observa desde el cruce hasta 14 cuadros después, ambos inclusive. Las columnas que dicen «hasta» comparan toda la película desde su inicio.

| CRF | Parejas | Iguales hasta T90 | Iguales en los 15 cuadros | Iguales hasta T90 + 0,5 s | Iguales hasta +9,90 s | Idénticas siempre |
|---|---:|---:|---:|---:|---:|---:|
| 18 | 192 | 6 | 0 | 0 | 0 | 0 |
| 28 | 192 | 61 | 13 | 12 | 2 | 1 |

Además de la película idéntica de la mano 31011011, la pareja de la mano 31011016 con T90 de 8,133 s y detención al 89,5 % solo se distingue desde el cuadro 298 tras la retirada, a los 9,933 s. Un lector que reciba únicamente los píxeles hasta el cuadro 297 no puede separar esa pareja. Los tiempos del cuadro corresponden a la retirada de referencia del simulador.

Entre las 192 escenas codificadas a ambas calidades, la mediana del pico de diferencia de Y aumentó de 8 a 12 niveles. Mientras tanto la mediana de fracción de muestras de Y diferentes se redujo de 32,4 a 5,2 %. En 125 escenas crecieron los picos y disminuyó la extensión a la vez. El pico de diferencia es insuficiente por sí solo para describir cuánta información sobre el desenlace se conserva. Estas comparaciones usan la imagen completa y su interpretación se limita a estas familias de simulaciones.

## Archivos de auditoría

[Diseño, identidad y duplicados](Banco442b.json) · [Diferencias por pareja y por intervención](Pixeles442b.json) · [Pruebas automáticas](pruebas442b.py)

En el segundo archivo, `pairs` compara las llegadas con sus detenciones y `interventions.pairs` compara versiones de una misma trayectoria. Las claves `a` y `b` corresponden a la referencia y a la intervención respectivamente. Las cifras por eje de la tabla excluyen las parejas con `case=nula`. En el resumen JSON se conservan las 96 comparaciones adicionales sin evento en el eje de movimiento. La cifra `lightPairs` en el diseño representa las manos asignadas a cambiar la luz por serie y banda.
