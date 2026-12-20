# Intervenciones ópticas de Capilar 120

Estos retos evalúan un modelo fijado de antemano con 144 manos nuevas. Conservan la misma familia de simulación que el desarrollo. Su propósito es comparar condiciones de captura dentro de cada mano. La transferencia a videos reales requiere evidencia independiente.

## Luz y movimiento

Las semillas 5700001–5700096 producen 768 MP4 a 30 Hz. Cada mano tiene cuatro parejas. Dentro de cada pareja, el primer video contiene una recuperación y el segundo una detención. La intervención se aplica por igual a ambos desenlaces.

| Índices | Condición |
|---|---|
| 0, 1 | Referencia sin intervención añadida |
| 2, 3 | Foco móvil |
| 4, 5 | Movimiento de cámara |
| 6, 7 | Foco y movimiento |

Se cruzan dos familias de cámara y dos grupos de contraste con cuatro intervalos de T90 gemelo delimitados por 1,30, 4, 6, 8 y 9,50 s. Hay seis manos por combinación. El diseño conserva el [procedimiento físico de la serie 90](../../Ciclos90/reto/README.md). En el grupo aumentado, la intensidad del contraste está ligada al tercio de cada intervalo. Las comparaciones entre duraciones pueden incluir un efecto del contraste.

El auditor decodifica las películas y comprueba los prefijos que deben permanecer idénticos. En cada mano calcula la variación de intensidad bajo el foco y el efecto de la transformación geométrica programada sobre el error de alineación. Los pares con desenlaces latentes diferentes que llegan a ser indistinguibles en imagen se conservan.

## Deriva cromática simétrica

Las semillas 5600001–5600048 producen 192 MP4. El [diseño](Deriva.md) cruza recuperación y detención con presencia o ausencia de la misma deriva cromática local. La deriva está cerca del cruce de la recuperación gemela. El desafío examina esa situación específica y deja fuera otras distribuciones temporales del artefacto.

## Referencia física

Se conserva la [definición del color de la serie 102](../../Ciclos102/reto/README.md#objetivo-de-color). Cada archivo de `build/ciclos120/luz` contiene los objetivos sintéticos de una misma superficie material en trece regiones espaciales, con respuesta de cámara fija y sin reflejos especulares ni cambios de exposición. El reposo está en `rest`. Cada trayectoria tiene 38 instantes de 0,50 a 9,75 s, separados por 0,25 s.

- `canonical` y `rgbCanonical` usan el origen verdadero de la retirada en la escena. El cálculo se puede repetir sin películas ni perfiles.
- `d` y `rgb` se desplazan al origen estimado por la segmentación. Con `valid` falso son ceros de almacenamiento que hay que excluir al calcular errores de color.
- `keys` comprueba la alineación de las filas. Los identificadores, orígenes verdaderos y trayectorias de referencia se reservan para supervisión y auditoría.

La referencia de color modela la reflectancia difusa del simulador. El T90 se define en la curva de déficit y su cruce de 0,10. La coherencia entre ambas construcciones depende de la ley de tejido programada.

## Reproducción

Después de generar el [lote principal](../simulador/README.md), desde esta carpeta con la misma ruta de Python en P, ejecutar los siguientes comandos.

```sh
. ./entorno.sh
"$P" -Bu deriva120.py
"$P" -B cierreDeriva120.py
"$P" -Bu generar120.py --workers 8
"$P" -Bu luz120.py --workers 2 125
"$P" -B reconstruir120.py > reproducibilidad.json
"$P" -B reconstruirDeriva120.py > reproducibilidadDeriva.json
"$P" -B probar_color120.py > verificar.json
"$P" -B test_resolucion120.py -v
"$P" -B resolucion120.py
```

Para dividir el trabajo factorial, `--inicio` y `--fin` delimitan los índices de mano desde cero, con extremo superior excluido. Los rangos se procesan una sola vez y sin solapamiento. El cierre requiere que existan las 96 auditorías por mano. Al generar el intervalo completo, el cierre es automático. Si se divide, ejecutar tras completar todos los procesos el comando siguiente.

```sh
"$P" -B -c 'from cierre120 import seal; seal(2)'
```

Las carpetas `build/ciclos120/estres` y `build/ciclos120/deriva` contienen el manifiesto `reto.json`, los MP4 en `reto/clips`, las observaciones en `raw`, el informe `intervencion.json` y el sello `ready.json`. Los [sellos del factorial](Sello.json) y [de deriva](SelloDeriva.json) se contrastan en la [auditoría conjunta](../simulador/IntegridadGlobal.json).

Las reconstrucciones [principal y factorial](reproducibilidad.json) y [de deriva](reproducibilidadDeriva.json) bloquean la apertura de películas, perfiles y registros del lector. Repiten las escenas para comprobar la igualdad de claves, reposo y trayectorias canónicas. El [control adicional](verificar.json) confronta la integración agrupada y el cálculo directo por píxel en una muestra de cuatro manos del lote principal.

## Cuánto cambia el cruce por muestrear la curva

La [auditoría temporal](Resolucion.json) reconstruye el déficit ponderado de las trece regiones, con la retirada verdadera como origen. Comprueba las 38 muestras canónicas de cada video contra el cálculo a 30 Hz. La prueba incluye las tomas sin perfil y bloquea el acceso a las películas, las observaciones y los registros del lector.

En las recuperaciones compara la etiqueta programada con el primer punto en que queda como máximo un 10 % de déficit. También comprueba el cruce interpolado linealmente entre ese punto y el anterior. Repite ambas operaciones sobre la malla de 30 Hz y sobre las 38 muestras de 4 Hz. Evalúa el cruce en doble precisión antes de redondear para el archivo. El valor 0,10 almacenado en precisión simple y luego convertido a doble supera levemente el umbral y podría retrasar un cruce exacto un intervalo completo. El sesgo positivo significa que el cruce obtenido es más tardío. Se cuentan por separado los controles con déficit siempre superior al umbral y los casos sin blanqueamiento, en los que el déficit inicial es cero y el T90 carece de sentido.

Las estadísticas corresponden a videos. Las variantes ópticas de una misma mano pueden repetir una trayectoria verdadera. Los subgrupos de duración y rebote se superponen. La prueba cuantifica la discretización de una señal conocida. En una grabación, el color, la retirada y el tejido seguido también tienen incertidumbre.

Las 864 recuperaciones cruzaron tanto en la trayectoria a 30 Hz como en la malla de 38 instantes. Los 960 controles con blanqueamiento permanecieron por encima del 10 % de déficit. Otros 96 controles carecían de blanqueamiento. En el lote principal, la recuperación de un control quedó a solo 0,0182 puntos porcentuales del 90 % al cabo de la observación. Esa diferencia en el valor simulado puede ser demasiado pequeña para distinguirla en la imagen.

| Banco | Recuperaciones | Primer cuadro a 30 Hz | Primer punto a 4 Hz | Interpolado a 4 Hz | Máximo interpolado a 4 Hz |
|---|---:|---:|---:|---:|---:|
| 125 | 384 | 16,59 ms | 118,33 ms | 8,76 ms | 82,64 ms |
| Deriva | 96 | 16,56 ms | 129,76 ms | 2,37 ms | 6,39 ms |
| Estrés | 384 | 16,28 ms | 119,23 ms | 3,49 ms | 18,93 ms |

Salvo el máximo, las columnas de tiempo son errores absolutos medios frente a la etiqueta del simulador. En las 192 recuperaciones con rebote del lote principal, el cruce interpolado a 4 Hz se adelantó en promedio 11,09 ms. En las 192 homólogas sin rebote se retrasó 4,44 ms. Incluso el mayor error de interpolación quedó por debajo de 0,1 s cuando se conocían exactamente el déficit y la retirada. Esta prueba aísla el muestreo temporal de la curva ideal y deja pendiente el error al recuperar esa curva a partir de los píxeles.

## Verificaciones físicas y de color

En las 96 manos de estrés, las 384 parejas de recuperación y detención presentaron diferencias tras la codificación, siempre dentro de los plazos permitidos. Los auditores detectaron el foco y verificaron la mejora de alineación al corregir la cámara en las 384 comparaciones respectivas. En deriva se diferenciaron también las 96 parejas ópticas y las 96 parejas de recuperación y detención.

La reconstrucción independiente recuperó exactamente las referencias canónicas de los tres bancos. Al combinar las 13 regiones y sus tres canales de color hay 39 valores por instante y 38 instantes por perfil válido. Hay 955 trayectorias con origen estimado en 125, 192 en deriva y 760 en estrés. Al integrar directamente por píxel en cuatro manos del lote 125, el error máximo de 14.040 valores de canal fue inferior a 0,000008 niveles sobre 255 y la discrepancia máxima de posición fue menor de 0,000008 píxeles. Estas comprobaciones describen la consistencia aritmética de la simulación.
