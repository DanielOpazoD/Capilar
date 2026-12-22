# Movimiento y diversidad del reto lento

Análisis físico en manos simuladas, independiente de las predicciones del lector. Se conserva el [protocolo de gemelos del 257](../../Ciclos252/banco/Gemelos.md), incluidas las ventanas y los plazos. El detalle aparece en `Gemelos263.csv`, `GemelosConfirmacion.csv` y `Divergencias.json`. Este análisis adicional se restringe a las 96 manos del reto de 6 a menos de 8 segundos y, por separado, a las 48 manos de confirmación. Cada mano es una unidad experimental.

## Qué cambia dentro de cada mano

En cada una de las cuatro combinaciones de movimiento y luz hay una recuperación que cruza el 90 % y una que se detiene. Son ocho películas. La trayectoria del tejido bajo iluminación canónica se compara por igualdad exacta entre las cuatro variantes del mismo desenlace. Se verifican la identidad de mano, reloj y parámetros, y el cambio de cada intervención. El movimiento añadido es una transformación afín en el plano de la imagen con desplazamiento, giro y zoom. La luz añadida es un foco móvil. Las combinaciones incluyen el efecto de recodificar las escenas y de rastrearlas de nuevo. El montaje no permite aislar una deformación 3D real.

En el [generador del reto](../../Ciclos90/reto/estres90.py), el campo `condition` describe la escena de origen. Se neutralizan `tilt`, `depth62`, `roll51`, `zoom51` y `move` antes de introducir el movimiento afín en las posiciones 4 a 7. La auditoría utiliza `motion90`, el orden de las posiciones y la trayectoria programada. En el grupo principal y en deriva no existe la misma intervención factorial.

Se comprueba cuántas trayectorias de cámara distintas se generan y cuándo empiezan a diferir las imágenes decodificadas. La auditoría del generador calcula el desplazamiento máximo del centro del pulpejo normalizado a una imagen de 90 píxeles de ancho. En los diez cuadros de mayor desplazamiento, calcula el error absoluto medio después de aplicar la transformación conocida a la imagen de partida, dividido por el error sin transformar. Se promedian los cuatro cocientes por mano. Un cociente cercano a cero indica que la geometría conocida explica gran parte de las diferencias visuales. El lector de una grabación real carece de esa información.

## Cómo se atribuye la variación

Se conservan las manos con las ocho observaciones y el mismo origen estimado. Cada observación se resume en cada ventana mediante la mediana espacial de verde menos rojo en los 127 puntos del tejido. Se contrasta con la mediana de los 13 puntos originales y con la diferencia entre la mediana de tejido y la mediana de los 15 puntos de falange. Los umbrales del lector se mantienen al margen.

Las ocho observaciones forman un diseño factorial completo con tres factores binarios. Para cada mano y ventana se multiplica la señal por los signos de cada factor y por sus productos, y se promedia sobre las ocho películas. El cuadrado de cada uno de los siete coeficientes mide su contribución a la varianza dentro de esa mano. Se verifica que la suma de las siete contribuciones reproduzca la varianza observada. Se estudian los dos últimos cierres disponibles al T90 programado, a +0,5 s y a +1 s. Cada pareja de cierres abarca medio segundo. El reloj usa la retirada programada como referencia. El análisis es retrospectivo.

Se suman las dos contribuciones de cada término y se normalizan por la suma de las siete. Las proporciones se promedian dando el mismo peso a cada mano con variación. Las manos sin variación se contabilizan aparte. Se informa la fracción del movimiento aislado y también la suma del movimiento y sus interacciones. Esta última abarca los términos que combinan movimiento con tejido, con luz o con ambos. La suma de bloques superpuestos no define un reparto válido. Los estratos de cámara y contraste comparan manos distintas.

La cuestión adicional es si al introducir movimiento aparecen antes las diferencias persistentes entre el cruce y la detención. Se comparan las parejas del mismo desenlace bajo luz fija y bajo foco móvil, contando cambios de estado por mano al añadir movimiento. Una diferencia persistente supera 0,1 unidades de verde menos rojo en dos cierres consecutivos del mismo signo, según el protocolo del 257. Las cifras no predicen el desempeño al interpretar una sola película.

## Resultados en las manos de 6 a menos de 8 s

El [informe físico](Movimiento.json) registra las 96 manos del reto y las 48 de confirmación con ocho perfiles cada una y un origen temporal común dentro de cada mano. Se verificó la igualdad exacta de las curvas canónicas entre brazos para cada desenlace. Hubo 144 combinaciones distintas de parámetros de movimiento, todas generadas por la misma familia de funciones. La mediana del desplazamiento máximo fue de 5,90 y 5,33 píxeles respectivamente, normalizando a 90 de ancho. La mediana de los cocientes de error tras alinear los cuadros con la transformación conocida fue de 0,202 y 0,224.

### Qué fracción de las diferencias entre las ocho películas corresponde a cada factor

La tabla usa la mediana de verde menos rojo en el pulpejo. Cada fila presenta porcentajes medios de varianza dentro de la mano. Las tres columnas de efectos aislados y la suma de interacciones constituyen el reparto completo, sujeto al redondeo. La última columna vuelve a agrupar el movimiento y todas las interacciones en las que participa.

| Grupo | Plazo | Cruce solo | Luz sola | Movimiento solo | Todas las interacciones | Movimiento con sus interacciones |
|---|---|---:|---:|---:|---:|---:|
| Reto, 96 manos | T90 | 13,0 % | 42,0 % | 25,9 % | 19,1 % | 43,3 % |
| | +0,5 s | 19,6 % | 36,4 % | 26,1 % | 18,0 % | 41,4 % |
| | +1 s | 28,0 % | 31,9 % | 23,2 % | 17,0 % | 37,0 % |
| Confirmación, 48 manos | T90 | 16,2 % | 38,6 % | 25,0 % | 20,2 % | 42,7 % |
| | +0,5 s | 23,7 % | 36,5 % | 20,6 % | 19,3 % | 37,6 % |
| | +1 s | 29,5 % | 34,0 % | 17,2 % | 19,3 % | 33,9 % |

En el subconjunto cuyo control alcanzó un máximo de 89 % a menos de 90 % en las 38 muestras canónicas, la contribución aislada del cruce a +0,5 s fue 4,5 % en 28 manos del reto y 4,3 % en 14 de confirmación. El movimiento con sus interacciones explicó 53,6 % y 51,2 % de la variación, respectivamente. Estos porcentajes describen diferencias de color entre intervenciones. No miden sensibilidad, precisión ni probabilidad de que un video haya alcanzado el T90.

### Cuánto depende la variación del contraste, la cámara y la zona elegida

A +0,5 s la participación del cruce aislado fue menor en contraste base que en alto, tanto en el reto (10,8 % y 28,4 %) como en confirmación (13,0 % y 34,4 %). El orden por cámara cambió entre los dos grupos. Para las cámaras simuladas `examen` y `replica` fue 17,5 % y 21,7 % en el reto y 25,1 % y 22,3 % en confirmación. El diseño cambia la mano entre cámaras y no permite atribuirles causalmente ese contraste.

Restringir el cálculo a los 13 puntos centrales dejó una fracción de movimiento con sus interacciones de 48,2 % y 40,0 % en el reto y la confirmación, respectivamente. Restar la referencia de falange dejó 43,1 % y 39,2 %. Los 127 puntos sin esa resta dieron 41,4 % y 37,6 %. La resta simple no redujo esa fracción en ninguno de los dos grupos.

### La señal puede cambiar antes al añadir movimiento

A +0,5 s, sin luz añadida, 61 de 96 manos del reto mostraban una diferencia persistente entre las dos trayectorias sin movimiento y 78 de 96 al añadir movimiento. Apareció en 20 manos y desapareció en tres. En confirmación pasó de 33 a 39 de 48, con ocho apariciones y dos pérdidas. Con foco móvil, los cambios fueron de 73 a 82 en el reto y de 41 a 41 en confirmación. En este último caso hubo cuatro apariciones y cuatro pérdidas.

Las dos parejas que conservaron imágenes idénticas durante más de un segundo tras el T90 entre las que alcanzaban ese plazo corresponden a la condición limpia de estas manos. Ambas tenían contraste base. La tabla muestra segundos desde la retirada y el primer fotograma decodificado en que la recuperación y su control difieren.

| Mano | CRF | Máximo del control | T90 | Bifurcación latente | Limpio | Luz | Movimiento | Ambos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 18300051 | 27 | 87,01 % | 6,118 | 5,100 | 8,400 | 5,267 | 5,233 | 5,200 |
| 18400029 | 26 | 89,54 % | 6,125 | 6,033 | 8,067 | 6,067 | 6,167 | 6,100 |

Estos casos justifican comparar los mismos fotogramas antes y después de la codificación manteniendo fija cada trayectoria. Las diferencias tempranas pueden depender de la óptica, el remuestreo o el códec. No justifican pedir al operador que mueva la cámara.

## Comprobación de las parejas directas del examen completo

Los archivos [Gemelos263.csv](Gemelos263.csv), [GemelosConfirmacion.csv](GemelosConfirmacion.csv) y [Divergencias.json](Divergencias.json) incluyen las comparaciones exactas. Hay 672 parejas primarias, de las cuales 670 tienen ambos perfiles con el mismo origen estimado, y 192 parejas de confirmación, todas alineadas. En el examen completo, al T90 seguían idénticas 47 de 672 parejas en los píxeles y 129 de 670 en los 92 canales derivados. A +0,5 s quedaban cinco de 672 y cinco de 658, respectivamente. Los denominadores de cada plazo excluyen las parejas sin datos hasta ese momento. Estos límites se refieren a entradas retrospectivas y a un simulador concreto.
