# Capilar 74 · Qué cambió en la lectura del pulpejo

**La revisión de 74B mejoró el tiempo en las simulaciones, pero no aumentó la cobertura en la confirmación.** Sobre 240 cruces nuevos, 73R y 74B dieron las mismas 20 cifras válidas. Los aciertos a menos de medio segundo pasaron de 9 a 11. El error medio absoluto bajó de 0,576 a 0,496 s. El intervalo de la diferencia de error incluye cero. No se observó ningún falso positivo nuevo con 74B. Se mantuvieron un falso ordinario, uno en las variantes de luz tardía y dos en las de luz temprana.

**Decisión.** Sigue siendo un modelo de investigación. Solo se midió el 8,33 % de los cruces de la confirmación y todavía hay decisiones que dependen del color posterior al T90. El objetivo conjunto no se cumplió.

La referencia de emisión es 73B. Para comparar tiempos se usa también 73R, la segunda lectura de la ronda anterior que mantiene las emisiones de 73B. La primera regla de esta ronda se denomina 74A. La revisión 74B incorpora un veto temprano de cambios de iluminación.

**Alcance.** Es una prueba de ingeniería con manos, cámaras y recuperaciones simuladas. El tiempo de relleno T90 se cuenta desde el primer movimiento de retirada del operador hasta que el tejido comprimido recupera el 90 % de su color simulado. La ventana de decisión cierra a los 9,90 s de la retirada estimada. La duración total del video incluye reposo y compresión. No se evaluó desempeño clínico ni superioridad frente a una persona. La reserva 2.1.5 y las aplicaciones de Mac y iPhone quedaron fuera del experimento.

## Qué significa cada cifra

- **Cobertura** es la parte de los cruces reales simulados que obtuvo una cifra tras el cruce. Un video rechazado queda en el denominador.
- **Acierto** exige que el error absoluto sea estrictamente inferior a 0,50 s. El error medio absoluto se calcula entre las cifras válidas.
- **Falso positivo** es emitir sin cruce o emitir antes de que ocurra. Se conserva la hora de la primera emisión para impedir que una revisión tardía borre un anticipo. Una demora mal estimada en un video con cruce ya observado cuenta como error de tiempo.
- **Falso nuevo** es una cifra falsa en un caso en el que la referencia 73B no lo hizo. La comparación se hace por identidad de video y perturbación. No se compensan falsos diferentes.

### Primera prueba con 480 manos

Se generaron 320 manos con una recuperación de 1,25 a 6 s y otra de 6 a 9,5 s. Otras 160 manos reprodujeron el banco de lentos de 72. Son 960 cruces, 1.920 controles y 1.536 variantes ópticas. Las reglas de 74A se fijaron antes de evaluar estos videos. 74B se desarrolló tras un fallo adicional en este conjunto. Para 74B esta tabla es retrospectiva.

| Lector | Cifras válidas | Cobertura | Aciertos < 0,50 s | Aciertos entre válidas | Error medio | Falsos ordinarios | Falsos con luz tardía |
|---|---:|---:|---:|---:|---:|---:|---:|
| 73B | 92 / 960 | 9,58 % | 52 | 56,52 % | 0,540 s | 5 | 7 |
| 73R | 92 / 960 | 9,58 % | 51 | 55,43 % | 0,523 s | 5 | 7 |
| 74A | 95 / 960 | 9,90 % | 73 | 76,84 % | 0,361 s | 5 | 7 |
| 74B | 93 / 960 | 9,69 % | 71 | 76,34 % | 0,364 s | 5 | 7 |

Hay 1.920 controles ordinarios y 1.536 transformaciones ópticas vinculadas a las mismas manos simuladas. No hubo emisiones anticipadas de 74B. En el grupo completo, 71 de 960 cruces obtuvieron cifra con error inferior a medio segundo (7,40 %).

74B añadió una cifra válida, con error inferior a 0,50 s. Frente a 73R se ganaron 23 aciertos y se perdieron 3. Sobre las mismas 92 cifras previas, el error pasó de 0,523 a 0,364 s.

Intervalos descriptivos del 95 % frente a 73R, con 10.000 remuestreos de manos. Cambio de cobertura de 0,00 a 0,31 puntos porcentuales y de error medio sobre las mismas cifras de -0,22 a -0,10 s. Las dos recuperaciones de una misma mano se mantienen juntas.

### Confirmación de 74B con otras 120 manos

Un falso positivo ante una variación temprana de luz motivó una segunda regla. Para probarla se reservaron 120 manos sin consultar sus decisiones hasta congelar el cambio. Las 240 intervenciones tempranas se analizan aparte.

| Lector | Cifras válidas | Cobertura | Aciertos < 0,50 s | Aciertos entre válidas | Error medio | Falsos ordinarios | Falsos con luz tardía |
|---|---:|---:|---:|---:|---:|---:|---:|
| 73B | 20 / 240 | 8,33 % | 10 | 50,00 % | 0,547 s | 1 | 1 |
| 73R | 20 / 240 | 8,33 % | 9 | 45,00 % | 0,576 s | 1 | 1 |
| 74A | 20 / 240 | 8,33 % | 11 | 55,00 % | 0,496 s | 1 | 1 |
| 74B | 20 / 240 | 8,33 % | 11 | 55,00 % | 0,496 s | 1 | 1 |

Hay 480 controles ordinarios y 384 transformaciones ópticas vinculadas a las mismas manos simuladas. No hubo emisiones anticipadas de 74B. En el grupo completo, 11 de 240 cruces obtuvieron cifra con error inferior a medio segundo (4,58 %).

74B mantuvo las cifras válidas de 73R y corrigió dos errores de más de medio segundo sin perder ningún acierto. Sobre las mismas 20 cifras previas, el error pasó de 0,576 a 0,496 s.

Intervalos descriptivos del 95 % frente a 73R, con 10.000 remuestreos de manos. Cambio de cobertura de 0,00 a 0,00 puntos porcentuales y de error medio sobre las mismas cifras de -0,21 a 0,04 s. Las dos recuperaciones de una misma mano se mantienen juntas.

### Por duración y guantes

Las filas por duración, guante y forma de recuperación describen los mismos 960 cruces de la primera prueba y se superponen. Las dos últimas filas corresponden a repeticiones de experimentos anteriores. Los errores están en segundos.

| Grupo | Cruces | Válidas 73R → 74B | Aciertos 73R → 74B | Error medio 73R → 74B |
|---|---:|---:|---:|---:|
| Mixto | 640 | 67 → 68 | 36 → 53 | 0,544 → 0,372 s |
| Solo lentos | 320 | 25 → 25 | 15 → 18 | 0,468 → 0,340 s |
| Menos de 3 s | 108 | 18 → 19 | 10 → 16 | 0,422 → 0,245 s |
| 3 a menos de 5,5 s | 179 | 29 → 29 | 13 → 21 | 0,668 → 0,411 s |
| 5,5 a menos de 6 s | 33 | 4 → 4 | 0 → 3 | 0,909 → 0,563 s |
| 6 a menos de 7,5 s | 299 | 31 → 31 | 24 → 26 | 0,387 → 0,313 s |
| 7,5 s o más | 341 | 10 → 10 | 4 → 5 | 0,552 → 0,529 s |
| Con guante | 490 | 53 → 54 | 32 → 43 | 0,517 → 0,360 s |
| Sin guante | 470 | 39 → 39 | 19 → 28 | 0,531 → 0,369 s |
| Señal inicial débil | 594 | 11 → 11 | 8 → 7 | 0,431 → 0,376 s |
| Con rebote | 272 | 43 → 43 | 20 → 30 | 0,621 → 0,475 s |
| Sin rebote | 688 | 49 → 50 | 31 → 41 | 0,437 → 0,268 s |
| Relectura de 72 y 73 | 2.560 | 140 → 140 | 106 → 108 | 0,442 → 0,333 s |
| Histórico compatible | 4.000 | 404 → 405 | 260 → 282 | 0,527 → 0,424 s |

En el primer banco pasaron a la nueva lectura 673 de 960 cruces frente a 220 que habían llegado a la representación de 73. Entre los motivos de abstención, asignados al primer filtro que falla, destacan evidencia previa (560), sin señal utilizable (287), relojes previos (9), dispersión temporal (5), iluminación (4), dependencia de luz temprana (2). Los motivos dependen del orden de los filtros.

En la confirmación, 134 de 220 abstenciones se asignaron al primer filtro de evidencia y 79 a falta de señal utilizable. Un diagnóstico adicional retiró cada condición por separado, sin cambiar las reglas publicadas. Al omitir solo el primer filtro, ninguna de las 20 propuestas adicionales entre todos los bancos sobrevivió a la comprobación de luz. Al omitir la concordancia con los relojes previos sobrevivió una de tres. Resultó un acierto en la confirmación. Es un hallazgo posterior que necesita una nueva prueba independiente. Este diagnóstico no se aplicó a los controles tempranos.

La señal débil aquí corresponde a contraste inicial menor de 3 unidades o señal sobre ruido menor de 4, cuando se pudo construir el perfil. Es distinto de reducir la amplitud conocida del simulador.

### Qué pasa con los relojes que partían demasiado cortos

Se comparan exactamente las mismas emisiones válidas. La rama se elige con el tiempo que entregó 73B. Las duraciones reales se usan solo para describir el resultado.

| T90 simulado | Reloj de entrada | n | Aciertos de 73R y 74B | Error medio de 73R y 74B |
|---|---|---:|---:|---:|
| 0-5,5 s | < 5,5 s | 44 | 23 → 36 | 0,488 → 0,294 s |
| 0-5,5 s | ≥ 5,5 s | 3 | 0 → 0 | 1,827 → 1,098 s |
| 5,5-6 s | < 5,5 s | 3 | 0 → 2 | 0,999 → 0,613 s |
| 5,5-6 s | ≥ 5,5 s | 1 | 0 → 1 | 0,639 → 0,416 s |
| 6-7,5 s | < 5,5 s | 2 | 0 → 1 | 1,353 → 0,488 s |
| 6-7,5 s | ≥ 5,5 s | 29 | 24 → 25 | 0,320 → 0,301 s |
| 7,5-10 s | ≥ 5,5 s | 10 | 4 → 5 | 0,552 → 0,529 s |

## Qué revelaron las falsas detecciones

En una detención suave con pausa, el color se recuperó hasta un 86,5 %. Una perturbación cromática desde 1,05 s engañó simultáneamente a las tres familias. Los dos relojes marcaron 5,067 y 5,063 s. El desafío previo comenzaba a los 5,6 s. Al reponer parte del contraste en dos intervalos anteriores, el tiempo estimado cambió a 6,069 y 5,961 s.

**74B** solo puede vetar una cifra que 74A iba a añadir. Prueba dos variaciones locales del 12 % del contraste, una entre 0,75 y 3 s y otra entre 2 y 5,5 s. Exige que se mantenga la evidencia, el límite del residuo y el acuerdo temporal, con cambio inferior a 0,50 s. El resultado tras la intervención se utiliza como prueba de sensibilidad, nunca como nuevo T90.

| Conjunto | Controles | Falsos 73B | Falsos 74A | Falsos 74B | Nuevos de 74B |
|---|---:|---:|---:|---:|---:|
| Ajuste, ordinarios | 1.280 | 5 | 5 | 5 | 0 |
| Ajuste, luz tardía | 1.024 | 2 | 2 | 2 | 0 |
| Primera prueba, ordinarios | 1.920 | 5 | 5 | 5 | 0 |
| Primera prueba, luz tardía | 1.536 | 7 | 7 | 7 | 0 |
| Confirmación de 74B, ordinarios | 480 | 1 | 1 | 1 | 0 |
| Confirmación de 74B, luz tardía | 384 | 1 | 1 | 1 | 0 |
| Bancos de 72 y 73, ordinarios | 5.120 | 6 | 6 | 6 | 0 |
| Bancos de 72 y 73, luz tardía | 4.096 | 17 | 18 | 17 | 0 |
| Histórico, ordinarios | 8.576 | 36 | 36 | 36 | 0 |
| Primera prueba, luz temprana | 192 | 1 | 2 | 1 | 0 |
| Confirmación, luz temprana | 240 | 2 | 3 | 2 | 0 |

74A también añadió un falso por deriva en un banco anterior y otro ante un cambio cromático temprano de la confirmación. 74B rechazó los tres casos nuevos de 74A.

En las 192 pruebas tempranas iniciales cambiaron efectivamente los píxeles de 186 videos. En la confirmación cambiaron 231 de 240. Los controles ordinarios incluyen los anticipos y la columna de controles cuenta los negativos. Los desafíos de luz parten de negativos ya utilizados y comparan las dos rutas sin proporcionar la decisión previa de 67. No se deben sumar como observaciones independientes.

## Qué aprendió la red, antes de decidir si se publica una cifra

En cada par se ordenan una recuperación y una detención de la misma mano por su puntuación. Los dos videos se procesan por separado. Para el error forzado, el reloj se calcula en todos los positivos, incluidas las abstenciones. El sesgo es el tiempo estimado menos el real, de modo que un valor negativo indica un reloj adelantado. Se usa como referencia sin señal una constante de 7,190 s, la mediana de las etiquetas positivas del entrenamiento.

| T90 real del simulador | Pares | Orden correcto 73 → 74 | Solo 73 / solo 74 | Error sin señal | Error forzado 73 → 74 | Sesgo 73 → 74 |
|---|---:|---:|---:|---:|---:|---:|
| Todos | 960 | 808 → 840 | 34 / 66 | 1,798 | 1,527 → 0,936 | 0,937 → -0,006 |
| < 5,5 s | 287 | 238 → 272 | 8 / 42 | 3,722 | 3,349 → 1,092 | 3,349 → 0,818 |
| 5,5 a < 6 s | 33 | 30 → 32 | 0 / 2 | 1,472 | 1,337 → 1,146 | 1,337 → 0,598 |
| ≥ 6 s | 640 | 540 → 536 | 26 / 22 | 0,951 | 0,720 → 0,856 | -0,166 → -0,406 |
| Amplitud al 62 % | 216 | 173 → 182 | 9 / 18 | 1,820 | 1,645 → 1,189 | 1,018 → 0,028 |

El cambio de ordenación fue de 3,33 puntos porcentuales. El intervalo por mano fue de 1,35 a 5,31 puntos en conjunto, de -2,79 a 1,56 en lentos y de -0,46 a 8,80 con amplitud reducida. Los dos últimos son compatibles con pérdida o mejoría. La puntuación es un margen aprendido. No se interpreta como probabilidad clínica.

**Efecto del rango.** Gemini Neon recomendó aislar la malla temporal. Se repitió la salida de distribución con la misma mediana de 33 redes y los mismos 640 rellenos de al menos 6 s. Con 74 y todos los tiempos, el error fue de 0,88 s, con sesgo de −0,47 s y 237 aciertos. Al calcular esa distribución solo entre 5,00 y 9,75 s fueron 0,76 s, −0,17 s y 269 aciertos. Con la distribución de 73 en ese rango fueron 0,74 s, −0,16 s y 263 aciertos. En los 287 cortos, restringir la distribución de 74 redujo los aciertos de 118 a 8. Esta comparación posterior no modifica la regla evaluada. La regresión directa de 73 sí podía bajar de 5 s.

**Efecto del rebote.** En 128 recuperaciones se modificó únicamente el color después del T90. La cámara y el códec pueden propagar la diferencia. 74A cambió la emisión en nueve casos, siete heredados. 74B ganó cinco y perdió tres. Solo un par de 74B emitió en ambos lados. No permite afirmar invariancia. El tiempo interno cambió una mediana de 0,058 s entre 78 pares con perfil utilizable en ambos lados, y se desplazó al menos medio segundo en dos.

**Contraste reducido.** En esos mismos 128 cruces se bajó la amplitud de color al 64 %. 74B perdió tres cifras y añadió una. El tiempo interno se desplazó una mediana de 0,261 s entre 64 pares comparables, y al menos medio segundo en doce. Para estas intervenciones se releen las películas con la misma vía local sin la decisión anterior de 67. No se combinan estos recuentos con la cobertura de la prueba principal.

## Implementación y revisión independiente

1. Se amplió la representación de señales débiles en 13 zonas. La primera ventana de 0,50 s se combina con la vecindad espacial, tres observaciones causales y objetivos de déficit local. Se usan hasta 24 características derivadas de imágenes RGB. No hay sensores multiespectrales físicos.
2. Se entrenaron una red recurrente, una convolución temporal dilatada y atención temporal enmascarada con once configuraciones cada una. Se estima la posibilidad de que no haya cruce dentro de la ventana. La reconstrucción temporal y la decisión final se evalúan por separado. Las redes de la curva respetan los prefijos. La extracción de tejido y la decisión final pueden requerir toda la película.
3. La revisión incorpora relojes que marcaban menos de 5,5 s. Sigue la propuesta de Fable de comprobar el déficit estimado en el instante original antes de extender una lectura corta. Se combinan los relojes con el mismo origen. No se publica como calibrada la incertidumbre del reloj reemplazado.
4. Se entrenó con pares de amplitud y rebote distintos a igual T90. La señal posterior aún influye en la emisión. El control de 74B se diseñó contra luz temprana y no resuelve por completo esta dependencia.

Fable 5.2 y Gemini Neon participaron por sus respectivos clientes, con esfuerzo máximo y extra alto, en el diseño y en una segunda crítica de los resultados intermedios. Se adoptaron las recomendaciones de comparar errores con signo, igualar el soporte de los relojes, contar pares discordantes y mantener una confirmación independiente del fallo que motivó el cambio.

## Próximo experimento

La red recibió una señal en 673 de 960 cruces, frente a 220 en 73, pero 74B solo añadió una cifra válida. El siguiente contraste debería separar el reloj rápido del lento usando evidencia de la trayectoria anterior al cruce. Conviene evaluar esa selección sobre las mismas manos y con un reto óptico nunca usado para elegir reglas. También se necesita comprobar la identidad del tejido y el inicio de la retirada en videos reales con referencias independientes antes de interpretar los resultados fuera del simulador.

## Recursos y trazabilidad

Se usaron 7.104 secuencias de entrenamiento y 1.248 de verificación, con 1.184 y 208 manos simuladas respectivamente. Se completaron 33 entrenamientos en Google Cloud Run, 15 sobre RTX PRO 6000 y 18 sobre L4. El máximo de nueve GPU simultáneas se sostuvo durante 47,3 s acumulados. Pasaron 368,6 s entre el primer inicio y el último fin de entrenamiento. Se acumularon 1.635,9 s de GPU y 83.160 pasos. Las 6.985.440 presentaciones incluyen repeticiones. No equivalen a videos independientes.

La aproximación al cómputo fue de USD 1,09 con las duraciones de ejecución, o USD 2,12 contando también la espera del cliente al precio de todas las tareas. Ambas usan las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing) e incluyen la construcción. No son una factura y excluyen tráfico, almacenamiento, impuestos y créditos. Se retiraron los recursos temporales y se verificaron los servicios y los permisos de cuentas de servicio contra el estado previo.

Se verificaron los 33 archivos de pesos. La diferencia máxima entre CPU y Metal en la prueba fue 0,00000238. Al cambiar el final de la entrada, las salidas por prefijo cambiaron como máximo 0,00000143. La auditoría cruzó 24.352 decisiones con el CSV de 73B y recalculó 5.520 filas nuevas. Se releyeron 27 MP4 individualmente, manteniendo la decisión previa de 71, con tolerancia de un fotograma en los tiempos reproducidos.

[Reproducción y columnas](Reproducir.md) · [Protocolo](Plan.md) · [Cambio de seguridad](PlanB.md) · [Resumen de 74B](ResultadosB.json) · [Auditoría](Auditoria.json) · [Casos individuales](ComparacionB.csv)
