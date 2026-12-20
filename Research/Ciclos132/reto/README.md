# Intervenciones ópticas de Capilar 132

Estos retos evalúan un modelo fijado de antemano con 144 manos nuevas. Conservan la misma familia de simulación que el desarrollo. Su propósito es comparar condiciones de captura dentro de cada mano. La transferencia a videos reales requiere evidencia independiente.

## Luz y movimiento

Las semillas 6300001–6300096 producen 768 MP4 a 30 Hz. Cada mano tiene cuatro parejas. Dentro de cada pareja, el primer video contiene una recuperación y el segundo una detención. La intervención se aplica por igual a ambos desenlaces.

| Índices | Condición |
|---|---|
| 0, 1 | Referencia sin intervención añadida |
| 2, 3 | Foco móvil |
| 4, 5 | Movimiento de cámara |
| 6, 7 | Foco y movimiento |

Se cruzan dos familias de cámara y dos grupos de contraste con cuatro intervalos de medio segundo entre 6 y 8 s. Hay seis manos por combinación. El [plan de muestreo](Intervalo.md) concentra el reto en ese intervalo y permuta el orden de las subdivisiones para desacoplar el contraste del tiempo. Se conserva el [procedimiento físico de la serie 90](../../Ciclos90/reto/README.md). Los resultados globales de estrés en esta serie se refieren exclusivamente a los tiempos entre 6 y menos de 8 s.

El auditor decodifica las películas y comprueba los prefijos que deben permanecer idénticos. En cada mano calcula la variación de intensidad bajo el foco y el efecto de la transformación geométrica programada sobre el error de alineación. Los pares con desenlaces latentes diferentes que llegan a ser indistinguibles en imagen se conservan.

## Deriva cromática simétrica

Las semillas 6200001–6200048 producen 192 MP4. El [diseño](Deriva.md) cruza recuperación y detención con presencia o ausencia de la misma deriva cromática local. La deriva está cerca del cruce de la recuperación gemela. El desafío examina esa situación específica y deja fuera otras distribuciones temporales del artefacto.

## Referencia física

Se conserva la [definición del color de la serie 102](../../Ciclos102/reto/README.md#objetivo-de-color). Cada archivo de `build/ciclos132/luz` contiene los objetivos sintéticos de una misma superficie material en trece regiones espaciales, con respuesta de cámara fija y sin reflejos especulares ni cambios de exposición. El reposo está en `rest`. Cada trayectoria tiene 38 instantes de 0,50 a 9,75 s, separados por 0,25 s.

- `canonical` y `rgbCanonical` usan el origen verdadero de la retirada en la escena. El cálculo se puede repetir sin películas ni perfiles.
- `d` y `rgb` se desplazan al origen estimado por la segmentación. Con `valid` falso son ceros de almacenamiento que hay que excluir al calcular errores de color.
- `keys` comprueba la alineación de las filas. Los identificadores, orígenes verdaderos y trayectorias de referencia se reservan para supervisión y auditoría.

La referencia de color modela la reflectancia difusa del simulador. El T90 se define en la curva de déficit y su cruce de 0,10. La coherencia entre ambas construcciones depende de la ley de tejido programada.

## Etiquetas del 90 al 100 %

El [archivo de trayectorias](Trayectorias.json) resume una segunda reconstrucción de cada escena en los 301 fotogramas desde la retirada verdadera hasta los 10 s. El directorio local `build/ciclos132/trayectorias` contiene un NPZ por banco, incluso para los casos sin perfil. Las filas se emparejan siempre por `keys`. Estos valores se reservan para la evaluación.

| Campo | Interpretación |
|---|---|
| `seconds` | Instante real tras la retirada, de 0 a 10 s en pasos de 1/30 s. |
| `case`, `hasBlanching` | Tipo de escena y presencia de blanqueamiento inicial. |
| `deficit` | Déficit global ponderado de la escena. |
| `recovery` | Fracción 1 − déficit, con valores ausentes en tomas sin blanqueamiento. |
| `t90` | Tiempo al 90 % programado en la ley del simulador. Ausente si no hubo cruce. |
| `firstFrame90`, `firstFrame95`, `firstFrame99`, `firstFrame100` | Primer instante muestreado en que se alcanza o supera el porcentaje correspondiente. Ausente si no se alcanzó en la observación. |

Para consultar un tiempo intermedio, interpolar linealmente la fracción entre muestras adyacentes dentro de los 10 s. Si el instante se expresa desde el origen estimado, sumar la diferencia entre el origen estimado y el verdadero antes de interpolar. No extrapolar. Las 38 muestras canónicas de déficit del archivo de color se comprueban contra esta trayectoria. En la señal de video los centros están separados por 0,25 s y cada ventana termina 0,125 s después del centro. La primera ventana comienza a 0,46 s. La referencia canónica se interpola en el instante central.

Al etiquetar el primer cuadro se admite una tolerancia de 10⁻¹⁰ en la fracción. Hay trayectorias asintóticas que entran en esa tolerancia sin cruzar físicamente la referencia. Para exigir un cruce estricto de la línea de reposo, aplicar `deficit <= 0` en las filas con `hasBlanching` verdadero. Restar un valor positivo de magnitud extremadamente pequeña a 1 puede redondearse a 1.

El intervalo inclusivo de 90 a 100 % corresponde a un déficit entre 0 y 0,10 en una escena con blanqueamiento. Se conserva el posible rebote por encima de 100 %. Una ley asintótica puede no llegar nunca exactamente al 100 % y un rebote puede superarlo antes de estabilizarse. No se interpreta el primer cuadro al 100 % como recuperación estable. Si la pregunta es si ya se alcanzó el T90, usar el primer cruce y conservar los casos sin cruce. Si se desea saber cuánto faltaba en un instante concreto, usar la trayectoria completa.

## Reproducción

Después de generar el [lote principal](../simulador/README.md), desde esta carpeta con la misma ruta de Python en P, ejecutar los siguientes comandos.

```sh
. ./entorno.sh
"$P" -Bu deriva132.py
"$P" -B cierreDeriva132.py
"$P" -Bu generar132.py --workers 8
"$P" -Bu luz132.py --workers 2 137
"$P" -B reconstruir132.py > reproducibilidad.json
"$P" -B reconstruirDeriva132.py > reproducibilidadDeriva.json
"$P" -B probar_color132.py > verificar.json
"$P" -B -m unittest -v test_diseno132 test_resolucion132 test_distincion132 test_trayectorias132
"$P" -B resolucion132.py
"$P" -B trayectorias132.py
"$P" -B distincion132.py
```

Para dividir el trabajo factorial, `--inicio` y `--fin` delimitan los índices de mano desde cero, con extremo superior excluido. Los rangos se procesan una sola vez y sin solapamiento. El cierre requiere que existan las 96 auditorías por mano. Al generar el intervalo completo, el cierre es automático. Si se divide, ejecutar tras completar todos los procesos el comando siguiente.

```sh
"$P" -B -c 'from cierre132 import seal; seal(2)'
```

Las carpetas `build/ciclos132/estres` y `build/ciclos132/deriva` contienen el manifiesto `reto.json`, los MP4 en `reto/clips`, las observaciones en `raw`, el informe `intervencion.json` y el sello `ready.json`. Los [sellos del factorial](Sello.json) y [de deriva](SelloDeriva.json) se contrastan en la [auditoría conjunta](../simulador/IntegridadGlobal.json).

Las reconstrucciones [principal y factorial](reproducibilidad.json) y [de deriva](reproducibilidadDeriva.json) bloquean la apertura de películas, perfiles y registros del lector. Repiten las escenas para comprobar la igualdad de claves, reposo y trayectorias canónicas. El [control adicional](verificar.json) confronta la integración agrupada y el cálculo directo por píxel en una muestra de cuatro manos del lote principal.

## Cuánto cambia el cruce por muestrear la curva

La [auditoría temporal](Resolucion.json) reconstruye el déficit ponderado de las trece regiones, con la retirada verdadera como origen. Comprueba las 38 muestras canónicas de cada video contra el cálculo a 30 Hz. La prueba incluye las tomas sin perfil y bloquea el acceso a las películas, las observaciones y los registros del lector.

En las recuperaciones compara la etiqueta programada con el primer punto en que queda como máximo un 10 % de déficit. También comprueba el cruce interpolado linealmente entre ese punto y el anterior. Repite ambas operaciones sobre la malla de 30 Hz y sobre las 38 muestras de 4 Hz. Evalúa el cruce en doble precisión antes de redondear para el archivo. El valor 0,10 almacenado en precisión simple y luego convertido a doble supera levemente el umbral y podría retrasar un cruce exacto un intervalo completo. El sesgo positivo significa que el cruce obtenido es más tardío. Se cuentan por separado los controles con déficit siempre superior al umbral y los casos sin blanqueamiento, en los que el déficit inicial es cero y el T90 carece de sentido.

Las estadísticas corresponden a videos. Las variantes ópticas de una misma mano pueden repetir una trayectoria verdadera. Los subgrupos de duración y rebote se superponen. La prueba cuantifica la discretización de una señal conocida. En una grabación, el color, la retirada y el tejido seguido también tienen incertidumbre.

## Distinción entre la recuperación y su gemela detenida

La [auditoría de los gemelos](Distincion.json) compara dos versiones de la misma escena que comparten anatomía, iluminación y cámara. Se toma como cero el T90 verdadero de la gemela positiva. Los tiempos negativos identifican diferencias previas al cruce. Se examinan tres señales.

- **Primer fotograma distinto.** El primer píxel diferente en cualquier punto del MP4 decodificado fija una cota optimista de disponibilidad de información. Puede deberse a la codificación. Hasta ese cuadro un observador causal que reciba únicamente las imágenes previas ve lo mismo en ambos desenlaces.
- **Primera ventana RGB distinta.** Se compara el RGB de las trece regiones centrales del perfil original. Se usa el tiempo al finalizar cada ventana de promedio. Si las regiones ya difieren en ventanas completas anteriores al primer cambio del video se registra una alerta de dependencia retrospectiva. Esas diferencias previas se excluyen al fechar la primera ventana distinguible. Se requiere que ambos perfiles estén disponibles y compartan el mismo origen temporal.
- **Contraste posterior.** Se calcula el promedio de las diferencias absolutas de RGB de las trece regiones en las ventanas que comienzan desde el T90 verdadero, en niveles sobre 255. Se resumen los percentiles 5, 50 y 95 entre las parejas. Las diferencias pueden incluir efectos de seguimiento, compresión e iluminación.

Los recuentos de parejas todavía idénticas en un plazo incluyen las que permanecen idénticas hasta el final. Los percentiles de tiempo solo incluyen diferencias observadas. Esta prueba describe la información disponible en las entradas. El movimiento, el ruido y el procesamiento retrospectivo impiden convertir la mera diferencia numérica en una garantía de clasificación o de tiempo de respuesta de la aplicación.

## Resultados del banco sintético

| Banco | Con blanqueamiento | T90 | Primer cuadro ≥ 95 % | ≥ 99 % | ≥ 100 % |
|---|---:|---:|---:|---:|---:|
| 137 | 864 | 384 | 338 | 270 | 148 |
| Deriva | 192 | 96 | 72 | 24 | 0 |
| Estrés | 768 | 384 | 272 | 48 | 0 |

El denominador incluye las tomas con blanqueamiento que permanecen detenidas o activas. En estas trayectorias, alcanzar un porcentaje alto depende también de la duración disponible y de la presencia de rebote.

| Banco | Primer cuadro a 30 Hz | Primera muestra a 4 Hz | Interpolación a 4 Hz | Máximo interpolado a 4 Hz |
|---|---:|---:|---:|---:|
| 137 | 16,56 ms | 126,89 ms | 9,88 ms | 113,24 ms |
| Deriva | 17,10 ms | 110,16 ms | 2,21 ms | 5,90 ms |
| Estrés | 16,71 ms | 123,31 ms | 1,93 ms | 4,77 ms |

Las primeras tres columnas de tiempo expresan el error absoluto medio al fechar el cruce del 90 % desde una señal de déficit conocida con origen verdadero.

En estrés, los 96 tiempos únicos abarcaron de 6,011 a 7,993 s, con 24 manos por tramo de medio segundo. Se detectó el foco en 384 de 384 comprobaciones y la alineación mejoró al corregir el movimiento en 384 de 384.

| Condición | Parejas aún idénticas en imagen al T90 | Sin diferencia RGB en ventanas completas al T90 | Sin diferencia en imagen a T90 + 0,5 s | Contraste posterior mediano |
|---|---:|---:|---:|---:|
| Sin intervención | 23/96 | 32/96 | 6/96 | 1,29 |
| Foco | 10/96 | 24/96 | 0/96 | 1,62 |
| Movimiento | 6/96 | 22/96 | 0/96 | 1,68 |
| Ambos | 9/96 | 24/96 | 0/96 | 1,79 |
| Total | 48/384 | 102/384 | 6/384 | 1,63 |

En 23 de las 96 manos se observó al menos una pareja sin divergencia de píxeles hasta el T90. La comparación de regiones excluyó 0 parejas por falta de perfil y 0 por origen discordante. Entre las 384 comparables se registraron 0 diferencias RGB en ventanas completas anteriores a la primera divergencia del video.

Dos de las seis parejas de imagen todavía idéntica a T90 + 0,5 s continuaron indistinguibles hasta el final del video. Se conservan en el denominador. La [documentación de las dos parejas](Colisiones.md) identifica los archivos y sus etiquetas, y especifica cuándo divergían los RGB antes de codificar.
