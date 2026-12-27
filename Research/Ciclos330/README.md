# Capilar 330–334 · ¿Se recuperó el color antes de 8 segundos?

**334R pasa a ser el candidato para el próximo ensayo.** En 96 manos simuladas nuevas aumentó las lecturas y redujo el error medio sin falsas alarmas en los controles. Todavía perdió la mayoría de los rellenos de 8 s o más. El iPhone usa la nueva captura experimental y conserva su motor habitual de T90. No hay validación clínica.

[Abrir el visor local](Capilar334.html) · [Comparar cada película](Comparacion334R.csv) · [Protocolo](Protocolo.md) · [Reproducción](Reproducir.md)

## Réplica independiente del ajuste

Se compararon 96 recuperaciones programadas entre 7,5 y menos de 8,5 s y 96 detenciones sin cruce. Cada escena se guardó en H.264 y en RGB sin pérdida. Son las mismas 96 manos en dos formatos. El simulador se comparte con el desarrollo. El RGB conserva el procesado previo de la cámara simulada.

| Formato y lector | Lecturas de 96 | Cobertura | Error absoluto medio | Error <0,5 s entre lecturas | Lado definido | Acierto conjunto | Falsas alarmas |
|---|---:|---:|---:|---:|---:|---:|---:|
| H.264 · 244 | 18 | 18,8 % | 0,244 s | 16/18 · 88,9 % | 18 | 12 | 0/96 |
| H.264 · 334 | 24 | 25,0 % | 0,191 s | 22/24 · 91,7 % | 18 | 13 | 0/96 |
| **H.264 · 334R** | **23** | **24,0 %** | **0,154 s** | **21/23 · 91,3 %** | **19** | **15** | **0/96** |
| RGB · 244 | 25 | 26,0 % | 0,321 s | 22/25 · 88,0 % | 25 | 16 | 0/96 |
| RGB · 334 | 30 | 31,3 % | 0,252 s | 28/30 · 93,3 % | 22 | 16 | 0/96 |
| **RGB · 334R** | **30** | **31,3 %** | **0,222 s** | **28/30 · 93,3 %** | **24** | **19** | **0/96** |

244 es la referencia de investigación. 328 tuvo en la réplica las mismas cantidades de lecturas, aciertos temporales y error medio que 244. Se cuenta desde que comienza la retirada hasta el 90 % de recuperación del color del pulpejo. La salida experimental se limita a ≥8 s o informa que el lado es incierto. La cobertura incluye toda recuperación reconocida con fecha interna, incluso cuando el lado es incierto. Para acertar conjuntamente se exige error <0,5 s y lado correcto. Si se declara un cruce inexistente o prematuro cuenta como falsa alarma, aunque la salida sea incierta.

**¿Mejoraron las mismas escenas?** Sí. 334R conservó todas las lecturas previas. En las 18 H.264 comunes, el error medio se redujo de 0,244 a 0,137 s. En las 25 RGB comunes, de 0,321 a 0,219 s. De las cinco lecturas adicionales en cada formato, cuatro y cinco quedaron dentro de medio segundo, respectivamente. Entre las lecturas de 334R, responder siempre 8 s habría dado 23/23 y 30/30 dentro de medio segundo, pero solo 10 y 13 aciertos conjuntos. El error de esa respuesta fija habría sido de 0,267 y 0,269 s. [Comparación emparejada](Balance335.json)

**¿Cuánto podría variar?** Con 20 000 remuestreos de manos, el intervalo percentil del 95 % para la ganancia de cobertura fue de +1,0 a +10,4 puntos porcentuales en ambos formatos. Para el cambio en el error medio fue de −0,144 a −0,028 s en H.264 y de −0,135 a −0,063 s en RGB. Para el acierto conjunto fue de −1,0 a +8,3 puntos y de 0 a +7,3. La mejora en la decisión de lado sigue siendo incierta. Bajo un supuesto binomial de controles independientes, 0/96 da un límite superior unilateral del 95 % del 3,07 % por formato. No se pueden sumar los dos denominadores. Los intervalos de tiempo de 334R contuvieron 23 de 23 y 29 de 30 fechas admitidas. [Réplica y criterios](Confirmacion334.json)

## El problema que sigue abierto

| Cuando el tiempo programado fue ≥8 s | Casos | Clasificados ≥8 s | Estimados por debajo | Lado incierto | Sin lectura |
|---|---:|---:|---:|---:|---:|
| H.264 · 244 | 48 | 2 | 4 | 0 | 42 |
| H.264 · 334R | 48 | 4 | 3 | 3 | 38 |
| RGB · 244 | 48 | 2 | 7 | 0 | 39 |
| RGB · 334R | 48 | 4 | 4 | 5 | 35 |

En las 48 recuperaciones más rápidas, 334R clasificó correctamente 12 en H.264 y 16 en RGB. Ninguna fue etiquetada como ≥8 s. Aun así, entre los tiempos internos admitidos el sesgo medio fue de −0,103 s y −0,196 s. El error medio de las lecturas aceptadas no representa las abstenciones.

En H.264, de 38 recuperaciones lentas sin lectura, 21 no superaron el filtro de cruce, 16 el de elegibilidad y una el temporal. En RGB fueron 29, 4 y 2 de 35. Es el primer filtro que falla y puede haber otros motivos. En un reto exploratorio de 48 manos con dos tiempos distintos y la misma escena, 334R midió ambos en 7, los ordenó bien en los 7 y acertó simultáneamente tiempo y lado en ambos videos de una sola mano. La separación media fue de 0,381 s frente a los 0,600 s reales del simulador. [Abstenciones y parejas](Auditoria335.json)

## Por qué hubo una segunda versión

Se congeló [334](Decision.md) antes del examen de 1344 archivos de 240 manos. Incluía 768 H.264 en cuatro condiciones, 384 archivos de comparación de formatos y 192 del reto de trayectorias. Las variantes de una escena son dependientes. En esos 672 archivos con recuperación y 672 controles se obtuvo lo siguiente.

| Lector | Lecturas | Error <0,5 s | Aciertos conjuntos | Error medio | Falsas alarmas |
|---|---:|---:|---:|---:|---:|
| Referencia 244 | 102 | 86 | 70 | 0,273 s | 0 |
| 334 congelado | 140 | 119 | 66 | 0,259 s | 1 |
| 334R posterior, exploratorio | 126 | 111 | 79 | 0,243 s | 0 |

En la mano 27700015, al combinar cambios de luz y movimiento, 334 informó 7,61 s para una detención al 89,73 %. Los dos videos del par eran idénticos al decodificarlos hasta 8,27 s. Los primeros 581 píxeles distintos aparecieron a los 8,30 s. La fecha de 7,61 s era una estimación retrospectiva. La puntuación de cruce de 0,9757 superó apenas el filtro de 0,975. El mismo control se rechazó en las otras tres condiciones. 334R rechaza la detención, aunque en la escena con cruce a 8,32 s todavía estima 7,96 s. En otra serie, 3 de 48 pares H.264 con T90 <8 s seguían idénticos al llegar a 8 s, frente a 0 de 48 en RGB. De ahí que mantengamos hasta 9,9 s de observación. [Examen original](Resultado335.json) · [Diferencias físicas](Frontera335.json) · [Efecto del códec](codecSenal330.json)

La comparación de 50 400 registros históricos incluyó manos usadas en el desarrollo. De 38 alarmas con 244 se pasó a 13 con 334, pero cinco eran nuevas. La revisión 334R dejó **ocho alarmas heredadas y ninguna nueva** en ese archivo. Los errores de al menos un segundo fueron 69, 35 y 30 respectivamente, con tres nuevos para 334 y ninguno nuevo para 334R frente a 244. El archivo se usó para diseñar la revisión. El examen inicial también motivó la revisión. Por eso solo la serie 280 de la primera tabla evalúa 334R en manos nuevas.

## Las cinco mejoras

1. **330 · Captura directa.** Se comparan los datos BGRA del iPhone y el MOV de la misma toma. La cámara conserva agregados por zona de cambios de R−G y de 100 × (R−G)/(R+G). La prueba técnica del Mac emparejó 1200 cuadros en 40 s con desfase máximo de 0 µs. Queda pendiente una captura en vivo.
2. **331 · Color.** Se calculan dos contrastes de densidad óptica relativos a dos zonas de referencia. Se conservan las diferencias espaciales y la evolución temporal. Se utilizan los tres canales RGB disponibles. No se han adquirido bandas espectrales adicionales.
3. **332 · Límite de 8 s.** Se separan la evidencia de cruce, el error esperado de la fecha y la clasificación del lado. La rama temporal pondera la región cercana al límite. Una salida incierta nunca cuenta como lado correcto.
4. **333 · Seguimiento local.** El iPhone verifica la textura de 13 zonas con desplazamientos locales. En una textura sintética fuera de la rejilla, el error medio por eje bajó de 4,118 a 0,735 píxeles entre los 136 de 208 desplazamientos admitidos. Las redes ponderan por separado 13 trayectorias simuladas. El ensayo del teléfono no alimenta todavía estas redes.
5. **334 · Errores de alta confianza.** Se entrenaron ocho redes en cuatro familias con 10 473 perfiles para entrenar y 2683 para elegir el paso. Las pérdidas incluyen errores históricos, trayectorias emparejadas y detenciones. El primer diseño falló. [334R](Replica.md) limita ampliaciones por el peor control o error grande histórico y corrige el sesgo equilibrando el peso de las manos en franjas de medio segundo. Se congeló antes de evaluar la réplica.

Gemini Neon con esfuerzo xhigh sugirió separar tiempo, lado y abstención y usar controles emparejados. La consulta a Claude con el identificador solicitado de Opus 5.6 y esfuerzo máximo destacó la trampa de responder siempre 8 s. El cliente marcó el identificador como no reconocido, por lo que queda sin confirmar la versión efectiva de esa respuesta. [Consulta técnica](Consulta.md)

## Coste y decisión

Se ejecutaron 22 400 pasos de entrenamiento en cuatro NVIDIA L4 de Cloud Run. Se retiraron los dos trabajos, el depósito y la cuenta temporal. Los recuentos y diferencias de roles y servicios se verificaron al cerrar. El cómputo de la ronda se estima en **US$0,42** incluida la espera y el acumulado en **US$32,58 de US$100**. La facturación efectiva, otros cargos y el saldo de créditos no se verificaron en una factura. [Registro de ejecución](nube/Nube.json) · [Tarifas de Cloud Run](https://cloud.google.com/run/pricing)

La siguiente prueba prioritaria es medir, en tomas emparejadas del iPhone, cuánto de la pequeña diferencia final sobrevive en cada zona. El resumen local sirve para estudiar pérdida óptica. Evaluar exactitud en personas requerirá una referencia temporal independiente, revisores ciegos y controles sin cruce. La reserva 2.1.5 sigue fuera de esta campaña.
