# Intervenciones ópticas de Capilar 126

Estos retos evalúan un modelo fijado de antemano con 144 manos nuevas. Conservan la misma familia de simulación que el desarrollo. Su propósito es comparar condiciones de captura dentro de cada mano. La transferencia a videos reales requiere evidencia independiente.

## Luz y movimiento

Las semillas 6000001–6000096 producen 768 MP4 a 30 Hz. Cada mano tiene cuatro parejas. Dentro de cada pareja, el primer video contiene una recuperación y el segundo una detención. La intervención se aplica por igual a ambos desenlaces.

| Índices | Condición |
|---|---|
| 0, 1 | Referencia sin intervención añadida |
| 2, 3 | Foco móvil |
| 4, 5 | Movimiento de cámara |
| 6, 7 | Foco y movimiento |

Se cruzan dos familias de cámara y dos grupos de contraste con cuatro intervalos de medio segundo entre 6 y 8 s. Hay seis manos por combinación. El [plan de muestreo](Intervalo.md) concentra el reto en ese intervalo y permuta el orden de las subdivisiones para desacoplar el contraste del tiempo. Se conserva el [procedimiento físico de la serie 90](../../Ciclos90/reto/README.md). Los resultados globales de estrés en esta serie se refieren exclusivamente a los tiempos entre 6 y menos de 8 s.

El auditor decodifica las películas y comprueba los prefijos que deben permanecer idénticos. En cada mano calcula la variación de intensidad bajo el foco y el efecto de la transformación geométrica programada sobre el error de alineación. Los pares con desenlaces latentes diferentes que llegan a ser indistinguibles en imagen se conservan.

## Deriva cromática simétrica

Las semillas 5900001–5900048 producen 192 MP4. El [diseño](Deriva.md) cruza recuperación y detención con presencia o ausencia de la misma deriva cromática local. La deriva está cerca del cruce de la recuperación gemela. El desafío examina esa situación específica y deja fuera otras distribuciones temporales del artefacto.

## Referencia física

Se conserva la [definición del color de la serie 102](../../Ciclos102/reto/README.md#objetivo-de-color). Cada archivo de `build/ciclos126/luz` contiene los objetivos sintéticos de una misma superficie material en trece regiones espaciales, con respuesta de cámara fija y sin reflejos especulares ni cambios de exposición. El reposo está en `rest`. Cada trayectoria tiene 38 instantes de 0,50 a 9,75 s, separados por 0,25 s.

- `canonical` y `rgbCanonical` usan el origen verdadero de la retirada en la escena. El cálculo se puede repetir sin películas ni perfiles.
- `d` y `rgb` se desplazan al origen estimado por la segmentación. Con `valid` falso son ceros de almacenamiento que hay que excluir al calcular errores de color.
- `keys` comprueba la alineación de las filas. Los identificadores, orígenes verdaderos y trayectorias de referencia se reservan para supervisión y auditoría.

La referencia de color modela la reflectancia difusa del simulador. El T90 se define en la curva de déficit y su cruce de 0,10. La coherencia entre ambas construcciones depende de la ley de tejido programada.

## Reproducción

Después de generar el [lote principal](../simulador/README.md), desde esta carpeta con la misma ruta de Python en P, ejecutar los siguientes comandos.

```sh
. ./entorno.sh
"$P" -Bu deriva126.py
"$P" -B cierreDeriva126.py
"$P" -Bu generar126.py --workers 8
"$P" -Bu luz126.py --workers 2 131
"$P" -B reconstruir126.py > reproducibilidad.json
"$P" -B reconstruirDeriva126.py > reproducibilidadDeriva.json
"$P" -B probar_color126.py > verificar.json
"$P" -B -m unittest -v test_diseno126 test_resolucion126 test_distincion126
"$P" -B resolucion126.py
"$P" -B distincion126.py
"$P" -B repetir126.py
```

Para dividir el trabajo factorial, `--inicio` y `--fin` delimitan los índices de mano desde cero, con extremo superior excluido. Los rangos se procesan una sola vez y sin solapamiento. El cierre requiere que existan las 96 auditorías por mano. Al generar el intervalo completo, el cierre es automático. Si se divide, ejecutar tras completar todos los procesos el comando siguiente.

```sh
"$P" -B -c 'from cierre126 import seal; seal(2)'
```

Las carpetas `build/ciclos126/estres` y `build/ciclos126/deriva` contienen el manifiesto `reto.json`, los MP4 en `reto/clips`, las observaciones en `raw`, el informe `intervencion.json` y el sello `ready.json`. Los [sellos del factorial](Sello.json) y [de deriva](SelloDeriva.json) se contrastan en la [auditoría conjunta](../simulador/IntegridadGlobal.json).

Las reconstrucciones [principal y factorial](reproducibilidad.json) y [de deriva](reproducibilidadDeriva.json) bloquean la apertura de películas, perfiles y registros del lector. Repiten las escenas para comprobar la igualdad de claves, reposo y trayectorias canónicas. El [control adicional](verificar.json) confronta la integración agrupada y el cálculo directo por píxel en una muestra de cuatro manos del lote principal.

## Cuánto cambia el cruce por muestrear la curva

La [auditoría temporal](Resolucion.json) reconstruye el déficit ponderado de las trece regiones, con la retirada verdadera como origen. Comprueba las 38 muestras canónicas de cada video contra el cálculo a 30 Hz. La prueba incluye las tomas sin perfil y bloquea el acceso a las películas, las observaciones y los registros del lector.

En las recuperaciones compara la etiqueta programada con el primer punto en que queda como máximo un 10 % de déficit. También comprueba el cruce interpolado linealmente entre ese punto y el anterior. Repite ambas operaciones sobre la malla de 30 Hz y sobre las 38 muestras de 4 Hz. Evalúa el cruce en doble precisión antes de redondear para el archivo. El valor 0,10 almacenado en precisión simple y luego convertido a doble supera levemente el umbral y podría retrasar un cruce exacto un intervalo completo. El sesgo positivo significa que el cruce obtenido es más tardío. Se cuentan por separado los controles con déficit siempre superior al umbral y los casos sin blanqueamiento, en los que el déficit inicial es cero y el T90 carece de sentido.

Las estadísticas corresponden a videos. Las variantes ópticas de una misma mano pueden repetir una trayectoria verdadera. Los subgrupos de duración y rebote se superponen. La prueba cuantifica la discretización de una señal conocida. En una grabación, el color, la retirada y el tejido seguido también tienen incertidumbre.

Las 864 recuperaciones presentaron cruce en las dos mallas. Los 960 controles con blanqueamiento se mantuvieron por encima del 10 % de déficit. Los otros 96 controles carecieron de blanqueamiento. El control más cercano del lote 131 quedó a 0,0357 puntos porcentuales de alcanzar el 90 %.

| Banco | Recuperaciones | Primer cuadro a 30 Hz | Primer punto a 4 Hz | Interpolación a 4 Hz | Máximo interpolado a 4 Hz |
|---|---:|---:|---:|---:|---:|
| 131 | 384 | 16,86 ms | 124,19 ms | 10,59 ms | 98,30 ms |
| Deriva | 96 | 18,29 ms | 135,31 ms | 2,42 ms | 5,49 ms |
| Estrés | 384 | 17,14 ms | 126,17 ms | 2,25 ms | 5,11 ms |

Las primeras tres columnas de tiempo son errores absolutos medios. En las 192 recuperaciones con rebote del lote 131, la interpolación a 4 Hz adelantó el cruce en promedio 15,29 ms. En sus gemelas sin rebote lo retrasó 4,16 ms. Estas cifras suponen conocimiento exacto del déficit y de la retirada.

## Comprobación de las intervenciones y del color

Los 96 tiempos independientes de estrés abarcaron de 6,038 a 7,992 s. Hubo 24 manos por tramo de medio segundo. Se detectó el foco y mejoró la alineación al corregir el movimiento en las 384 comparaciones respectivas. Se distinguieron todas las parejas en algún momento del video, tanto en estrés como en deriva.

La reconstrucción independiente obtuvo igualdad exacta de las referencias canónicas de los tres bancos. La trayectoria de color de 38 instantes por 39 valores tiene un origen estimado válido en 940 videos de 131, 188 de deriva y 768 de estrés. Al integrar directamente los píxeles en cuatro manos de 131, la discrepancia máxima en los 14.040 valores comparados fue inferior a 0,000008 niveles sobre 255. La discrepancia de posición fue inferior a 0,000006 píxeles.

## Distinción entre la recuperación y su gemela detenida

La [auditoría de los gemelos](Distincion.json) compara dos versiones de la misma escena que comparten anatomía, iluminación y cámara. Se toma como cero el T90 verdadero de la gemela positiva. Los tiempos negativos identifican diferencias previas al cruce. Se examinan tres señales.

- **Primer fotograma distinto.** El primer píxel diferente en cualquier punto del MP4 decodificado fija una cota optimista de disponibilidad de información. Puede deberse a la codificación. Hasta ese cuadro un observador causal que reciba únicamente las imágenes previas ve lo mismo en ambos desenlaces.
- **Primera ventana RGB distinta.** Se compara el RGB de las trece regiones centrales del perfil original. Se usa el tiempo al finalizar cada ventana de promedio. Si las regiones ya difieren en ventanas completas anteriores al primer cambio del video se registra una alerta de dependencia retrospectiva. Esas diferencias previas se excluyen al fechar la primera ventana distinguible. Se requiere que ambos perfiles estén disponibles y compartan el mismo origen temporal.
- **Contraste posterior.** Se calcula el promedio de las diferencias absolutas de RGB de las trece regiones en las ventanas que comienzan desde el T90 verdadero, en niveles sobre 255. Se resumen los percentiles 5, 50 y 95 entre las parejas. Las diferencias pueden incluir efectos de seguimiento, compresión e iluminación.

Los recuentos de parejas todavía idénticas en un plazo incluyen las que permanecen idénticas hasta el final. Los percentiles de tiempo solo incluyen diferencias observadas. Esta prueba describe la información disponible en las entradas. El movimiento, el ruido y el procesamiento retrospectivo impiden convertir la mera diferencia numérica en una garantía de clasificación o de tiempo de respuesta de la aplicación.

| Condición | Parejas idénticas en MP4 decodificado al T90 | Parejas aún sin diferencia RGB en ventanas completas al T90 | Sin diferencia en ambos a T90 + 0,5 s | Mediana del contraste posterior |
|---|---:|---:|---:|---:|
| Sin intervención | 14/96 | 20/96 | 5/96 | 1,32 |
| Foco | 5/96 | 11/96 | 0/96 | 1,79 |
| Movimiento | 2/96 | 13/96 | 0/96 | 1,75 |
| Ambos | 1/96 | 13/96 | 0/96 | 1,85 |
| Total | 22/384 | 57/384 | 5/384 | 1,76 |

Al T90, 14 de las 96 manos tenían alguna pareja de videos con todos sus fotogramas aún idénticos. Al examinar solo las ventanas RGB completas de las trece regiones, eran 22 manos. Ningún perfil mostró una diferencia en ventanas completas anteriores al primer cambio de imagen. Los orígenes estimados coincidieron en todas las parejas.

## Efecto de codificar las diferencias pequeñas

En las cinco parejas que permanecieron idénticas en imagen hasta medio segundo después del T90 se [repitió la generación](Repeticion.json), conservando el RGB de entrada al codificador. La reproducción obtuvo los mismos diez SHA-256 de los videos originales. El primer cambio del RGB previo a la codificación ocurrió entre 0,836 s antes del T90 y 0,009 s después. El primer cambio de imagen decodificada se retrasó entre 0,60 y 2,60 s respecto al RGB original, con mediana de 2,17 s.

Las cinco parejas pertenecían a la variante sin perturbaciones añadidas. Se seleccionaron por su retraso extremo. La repetición demuestra que la codificación ocultó diferencias tempranas en esos ejemplos sintéticos. Se desconoce si ocurre con igual magnitud en grabaciones reales. Tampoco demuestra que añadir movimiento o luz mejore la medición.
