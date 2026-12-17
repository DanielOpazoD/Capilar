# Capilar 60 · Seguir el pulpejo y elegir cómo contar

**En los mismos 4.344 escenarios simulados, Capilar 60 consiguió 19 aciertos netos y 11 mediciones válidas adicionales. Conservó todos los casos válidos de 59 y produjo los mismos 23 falsos positivos.** El error absoluto medio bajó de 0,506 a 0,483 s. La cobertura todavía es del 26,7 % de los cruces. La reducción del error es el hallazgo más consistente de la ronda.

En la carpeta de entrega, abrir **Resultados.html** para comparar las dos versiones y los once relojes. **Explorar.html** muestra nueve escenas con 25 trayectorias, el color de cada zona y los pesos del episodio. Se pueden ver aciertos, pérdidas, abstenciones y un falso positivo. Ambos visores funcionan sin conexión.

[Cómo usar y reproducir](Metodo.md) · [Protocolo](Plan.md) · [Regla de selección](Decision.md) · [Resultados](datos/Conjunto.json) · [Réplica](datos/Replica.json) · [Motivos de abstención](datos/Barreras.json)

## Qué se midió

El reloj empieza con el primer movimiento estimado de retirada del dedo que comprimió el pulpejo. El objetivo es el tiempo hasta el 90 % de recuperación óptica simulada del tejido comprimido. La decisión se limita a diez segundos. Una toma sin cifra puede tener la yema oculta, perder el seguimiento, mostrar una recuperación incompleta o admitir interpretaciones contradictorias.

El seguidor usa el contorno, el giro y la escala comunes del dedo. Cada una de las 25 zonas propone además su propio desplazamiento. Se comprueba la vuelta a la posición de referencia, el detalle local y el acuerdo con los vecinos. El lector modera el movimiento cuando la evidencia es débil. Los 25 puntos comparten soporte y pueden moverse de forma diferente.

Una red temporal aporta dos estimaciones a las nueve previas. El modelo aprende el riesgo de cada una y combina sus tiempos con una corrección de sesgo. La autorización para emitir una cifra se calcula por separado. El nuevo permiso de esta ronda exige observar hasta los 9,8–10 s y que el tiempo estimado sea menor de 5 s. Los casos ya admitidos por 59 pueden tener una duración mayor. El reposo previo se utiliza solo como comprobación.

## Comparación con el lector entregado en 59

Las dos versiones leen los mismos archivos en cada fila. Una cifra válida requiere que el cruce simulado ya haya ocurrido al emitir. Un acierto exige además **error absoluto estrictamente inferior a 0,50 s**. La cobertura usa todos los cruces como denominador. El error medio se calcula entre cifras válidas.

| Muestra | Versión | Válidas / cruces | Cobertura | Aciertos | Error medio | Falsos |
|---|---|---:|---:|---:|---:|---:|
| Examen, 3.200 escenarios | 59 | 495 / 1.814 | 27,3 % | 347 | 0,478 s | 20 |
| Examen | 60 | 504 / 1.814 | 27,8 % | 361 | 0,465 s | 20 |
| Réplica, 1.144 escenarios | 59 | 159 / 672 | 23,7 % | 92 | 0,595 s | 3 |
| Réplica | 60 | 161 / 672 | 24,0 % | 97 | 0,540 s | 3 |
| Conjunto | 59 | 654 / 2.486 | 26,3 % | 439 | 0,506 s | 23 |
| Conjunto | 60 | 665 / 2.486 | 26,7 % | 458 | 0,483 s | 23 |

- Capilar 60 emitió 688 cifras en 4.344 pruebas (15,8 %) y se abstuvo en 3.656. De las 665 válidas, 458 acertaron (68,9 %). Sobre **todos los cruces** acertó el 18,4 %, frente al 17,7 % previo. Un error medio inferior a 0,50 s convive con 207 válidas fuera del margen. La mediana del error fue 0,284 s y el percentil 90 fue 1,214 s.
- Ganó 36 aciertos y perdió 17. De las 11 incorporaciones, ocho acertaron y el error medio fue 0,616 s. En las 654 comunes, el error bajó de 0,506 a 0,481 s. La diferencia de error tiene un intervalo de remuestreo por mano del 95 % de −0,036 a −0,015 s. Los datos combinan selección y réplica, por lo que son descriptivos.
- Se eligió la versión con el examen. **La réplica es la prueba más informativa**. En sus 159 comunes, la reducción fue de 0,050 s (intervalo de 0,024 a 0,078 s). Los intervalos de cambio de aciertos (−2 a +13) y cobertura en número de casos (0 a +5) incluyen el cero. Es una réplica con manos simuladas nuevas del mismo generador.
- Los 23 falsos corresponden exactamente a los mismos escenarios en ambas versiones. Veinte fueron emisiones en 1.858 controles sin cruce (1,08 %) y tres ocurrieron antes de un cruce posterior. En el subconjunto de 273 controles parciales al 88–<90 % de las series de desafío y final hubo 11 falsos. Al agrupar los 28 archivos repetidos quedan 4.316 contenidos únicos y 21 falsos en ambas versiones. Los 560 grupos de mano mantienen juntas las repeticiones.
- Se verificaron físicamente los recortes de las 688 emisiones, 414 esperas, un veto y tres revisiones de momentos anteriores. Se repitieron también 109 lecturas completas. Se observaron 434 válidas y 317 aciertos con menos de cinco segundos adicionales desde el cruce, frente a 433 y 307. La espera mediana desde el cruce fue de 4,11 s en 60 y de 4,09 s en 59.

## Dónde funciona y dónde falla

| T90 programado | Cruces | Válidas 59 → 60 | Aciertos 59 → 60 | Error medio de 60 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 551 | 199 → 205 | 150 → 160 | 0,404 s |
| De 3 a menos de 5 s | 772 | 276 → 280 | 189 → 191 | 0,446 s |
| De 5 a menos de 8 s | 925 | 175 → 176 | 99 → 106 | 0,604 s |
| De 8 a 10 s | 238 | 4 → 4 | 1 → 1 | 1,773 s |

Con guante se pasó de 232 a 234 aciertos y de 334 a 335 válidas. Sin guante hubo 17 aciertos y diez válidas adicionales. Con tres dedos se pasó de 94 a 100 aciertos. Con reflejo hubo 87 aciertos y 161 válidas en 1.356 cruces. Sin reflejo hubo 371 y 504 en 1.130 cruces. Estos grupos se solapan y su dificultad es diferente.

**El extremo tardío sigue sin resolverse.** De 238 cruces entre 8 y 10 s, hubo cuatro cifras válidas y una prematura. En 121 abstenciones con cálculo interno, 117 ya habían cruzado. Solo en ocho de esas 117 la propuesta combinada estaba dentro de medio segundo. En 46 había algún reloj capaz de acertar. El límite de diez segundos deja poca evidencia posterior y el permiso de ampliación fue diseñado para estimaciones más cortas.

## Por qué faltan cifras

En 2.486 cruces, el lector acertó 458 veces, midió fuera de tolerancia en 207, emitió antes de tiempo en tres y se abstuvo en 1.818. En 335 de estas abstenciones faltó el mapa, en 642 faltaron estimaciones alineadas, 81 quedaron en una etapa previa de espera o veto y 760 llegaron a la comprobación final sin autorización.

En estas 760 coincidieron varios obstáculos. El criterio de riesgo falló en 693 y fue el único impedimento en 68. También fue la única protección en cuatro controles sin cruce. Solo dos de los 760 incumplieron la condición específica de apoyo local. El rastreo puede fallar antes de esta etapa. Quitar el filtro de riesgo expondría al lector a falsos adicionales.

En 756 de los 760 el cruce ya había ocurrido. La mezcla acertaba en 232 y al menos un reloj acertaba en 544. Hay margen para mejorar la selección si se puede reconocer esa opción a partir del propio video. Utilizar la respuesta del simulador para elegirla invalidaría la prueba.

## Qué aportan los relojes

En [641 visitas comunes con las once propuestas](datos/Relojes.json), la combinación final logró 444 aciertos, elegir la de mayor peso habría dado 430 y el promedio simple de las estimaciones internas daba 423. La mediana de la red acertaba 449 veces, con error medio de 0,486 s frente a 0,477 s de la combinación. En pausa y reanudación, el reloj testigo llegó a 81 aciertos en 143 frente a 69 de la combinación. Son comparaciones exploratorias en casos seleccionados.

De las 197 veces en que la combinación falló, **124 contenían una propuesta acertada y 73 carecían de ella**. En un caso solo acertó la mezcla. Esta distinción orienta qué aprender a continuación. También muestra por qué seleccionar retrospectivamente el reloj ganador de cada escena daría una estimación engañosa del rendimiento.

Para separar la selección de la corrección se mantuvieron fijas las autorizaciones en [483 visitas del examen](datos/Asignacion.json).

| Cálculo | Aciertos | Error medio |
|---|---:|---:|
| Base 59 | 342 | 0,472 s |
| Solo ponderación por video | 341 | 0,464 s |
| Solo corrección de sesgo | 345 | 0,455 s |
| Corrección con pesos medios del desarrollo | 350 | 0,456 s |
| Corrección con pesos del propio video | 350 | 0,453 s |

La corrección explica buena parte del descenso del error. Individualizar los pesos aportó unos 2 milisegundos frente a los pesos fijos, con intervalo por mano de −7,2 a +3,0 ms para la diferencia de error. En 468 intercambios de pesos entre manos se obtuvieron en promedio 348,2 aciertos. Sigue abierta la pregunta de si el modelo identifica el mejor reloj de cada recuperación.

## Qué aportan las posiciones

[En 1.380 videos de cuatro series del examen](datos/Registro.json), con 2.967.850 posiciones fuera del fotograma de anclaje, el error medio de seguimiento pasó de 0,557 a 0,277 píxeles en el plano normalizado de 90 × 160. En 173 escenas con giro, de 1,262 a 0,524. El 6,9 % de los videos empeoró. Se mide la posición **relativa al mismo punto inicial**. Si se selecciona el dedo equivocado o un lugar fuera de la compresión, una trayectoria precisa puede seguir el sitio incorrecto.

En las [495 válidas comunes del examen](datos/Componentes.json), el selector con la malla anterior acertó 357 veces. Con el contorno y los indicadores de calidad del registro local acertó 355, y con la corrección por zona también 355. Las doce visitas sin datos locales mantuvieron el cálculo de partida. Las diferencias observadas no acreditan una ventaja temporal específica del desplazamiento independiente.

**Prueba con movimiento conocido.** En las 483 visitas del examen con trayectoria, se reemplazaron solo las coordenadas de los puntos con apoyo usando la transformación geométrica del simulador. El ancla, la confianza, la autorización, el resto de los relojes y la red quedaron fijos. [El T90 cambió 0,007 s en promedio](datos/PosicionConocida.json) y los aciertos pasaron de 350 a 349. Esta intervención mide la sensibilidad del motor actual. Queda abierta la utilidad de representar cada curva antes de mezclarlas o de corregir la posición anatómica inicial.

### Prueba independiente de la puntuación principal

Se recomprimieron 480 escenas de 48 manos con y sin una deformación local programada. [Estas 960 copias](datos/Estres.json) derivan del examen y se cuentan aparte.

| Copia | Válidas 59 → 60 | Aciertos 59 → 60 | Error medio 59 → 60 | Falsos 59 → 60 |
|---|---:|---:|---:|---:|
| Sin deformación añadida | 95 → 95 | 68 → 68 | 0,576 → 0,567 s | 3 → 3 |
| Con deformación añadida | 86 → 86 | 51 → 49 | 0,599 → 0,580 s | 1 → 1 |

En 75 pares con cifra válida en las dos copias, el cambio absoluto medio ante la deformación bajó de 0,408 a 0,399 s. Ambos lectores perdieron 20 mediciones y ganaron 11 frente a la copia sin deformación. La deformación sigue siendo una fuente de inestabilidad.

En [74 pares con registro adicional en ambas copias](datos/Material.json), el error de seguimiento con deformación fue 0,729 píxeles en la malla inicial, 0,601 con el contorno y 0,611 con la corrección por punto. Esta última superó al contorno en 25 de 74. Al sustituir la geometría por el desplazamiento conocido, la cifra cambió 0,012 s en promedio en las copias deformadas. Hubo un acierto ganado y otro perdido. Estos 74 casos excluyen las pérdidas de cobertura. Su resultado no explica por sí solo la pérdida de seguimiento en las otras escenas.

### Controles sin presión

[Doce pruebas posteriores](datos/Controles.json) parten de un cuadro fijo de cada uno de los tres ejemplos del paquete. Para cada mano se generó una copia inmóvil, una con cambio de exposición, otra con cambio de balance de color y otra con un punto brillante móvil. Ningún lector emitió una cifra. Estos controles simples se puntúan aparte. Los casos con compresión seguida de recuperación parcial siguen generando falsas confirmaciones.

## Decisión de ingeniería

Se conserva **60** como lector experimental local. En las seis comparaciones del [examen](datos/Examen.json), la combinación completa cumplió la regla previa. En la réplica no añadió falsos ni perdió casos. No se recalibró con los resultados. La prioridad para el siguiente experimento es distinguir, antes de combinar las curvas, qué regiones contienen información sobre el final del relleno y cuáles solo muestran movimiento o iluminación. Conviene comparar contra la corrección de sesgo sola y contra pesos fijos, con pruebas nuevas por mano.

El coste medio de [84 comparaciones alternadas](datos/Coste.json) en un Apple M5 Max fue 0,986 s por MP4 en 59 y 0,991 s en 60. Seis archivos por serie con cálculo local y seis sin él, con motores ya cargados. La diferencia media fue de 5 ms y de 15 ms en el subgrupo con registro adicional. Es una referencia del motor en Mac. El arranque, el visor, las comprobaciones por recorte y el rendimiento en iPhone quedan fuera.

**Alcance.** Solo simulación. Los videos personales y la reserva 2.1.5 quedaron fuera del entrenamiento y la puntuación. El T90 óptico es una definición experimental. Estas pruebas no acreditan medición directa del flujo, superioridad sobre observadores ni utilidad clínica. Las aplicaciones Swift para macOS y iPhone siguen con su motor previo.
