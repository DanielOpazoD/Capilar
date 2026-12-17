# Capilar 52 · Qué reloj usar y cuándo esperar

**La mejora más clara fue evitar respuestas prematuras.** En el examen principal se evitaron 18 de los 21 falsos de Capilar 51. Ninguno apareció en otro video. Hubo 33 aciertos más, a costa de comunicar menos resultados dentro de los primeros cinco segundos tras el relleno. El mayor problema sigue siendo la baja cobertura. Entre 8 y 10 s no se logró ningún acierto.

Prototipo local de investigación con videos simulados de pulpejo. Se mantiene el T90 óptico desde el primer movimiento de retirada del operador. El límite de observación son 10 s desde la retirada estimada. Quedar sin cifra no demuestra un T90 superior a 10 s. No se usaron videos personales, la reserva 2.1.5 ni el examen de 48C. No hay validación clínica, prueba en pacientes ni comparación con observadores humanos. Las apps nativas mantienen su motor.

[Plan](Plan.md) · [Reglas fijadas](Decision.md) · [Método y reproducción](Metodo.md) · [Resultados principales](datos/examen.json) · [Transferencia](datos/transferencia.json) · [Errores por reloj](datos/errores.json)

## Examen principal

En 192 manos nuevas se generaron doce videos por mano. De los 2.304 videos, 1.536 alcanzaron el 90 % y 768 eran controles. Una cifra es válida para evaluar su tiempo si se comunicó después de alcanzar el umbral. Cuenta como acierto solo cuando su error absoluto es estrictamente menor de 0,50 s. Un falso es una cifra sin cruce o emitida antes del cruce, incluso si el tiempo informado es plausible.

| Resultado | Capilar 51 | Capilar 52 |
|---|---:|---:|
| Cifras comunicadas entre todos los videos | 370/2.304 (16,1 %) | 383/2.304 (16,6 %) |
| Cobertura de los cruces con cifras válidas | 349/1.536 (22,7 %) | 380/1.536 (24,7 %) |
| Aciertos entre todos los cruces | 213/1.536 (13,9 %) | 246/1.536 (16,0 %) |
| Aciertos entre las cifras válidas | 61,0 % | 64,7 % |
| Error absoluto medio en las válidas | 0,618 s | 0,567 s |
| Error absoluto medio en los 346 videos válidos para ambos | 0,619 s | 0,525 s |
| Errores absolutos de 3 s o más entre las válidas | 1 | 3 |
| Falsos en controles | 13/768 (1,69 %) | 3/768 (0,39 %) |
| Respuestas prematuras en videos con cruce | 8 | 0 |
| Falsos totales | 21 | 3 |
| Mediana de demora tras el T90 verdadero | 3,16 s | 3,70 s |
| Válidas con menos de 5 s adicionales | 311 | 276 |
| Aciertos con menos de 5 s adicionales | 195 | 189 |

Se ganaron 34 válidas y se perdieron 3. Hubo 40 nuevos aciertos y se perdieron 7 anteriores. En 5.000 remuestreos por mano, el intervalo percentil del 95 % de la diferencia fue de +18 a +45 válidas y +19 a +47 aciertos. El cambio de error medio en los mismos videos fue de −0,138 a −0,055 s. Al incluir todas las selecciones de cada versión, el intervalo va de −0,107 a +0,004 s e incluye cero. El cambio de aciertos rápidos fue de −20 a +8. La incertidumbre de simulación no cuantifica la incertidumbre en personas reales.

## Qué aportó cada decisión

| Variante con las mismas manos | Válidas | Aciertos | Error medio | Falsos | Aciertos antes de 5 s adicionales |
|---|---:|---:|---:|---:|---:|
| 51 | 349 | 213 | 0,618 s | 21 | 195 |
| Relojes por estado y filtro de cierre | 348 | 232 | 0,550 s | 21 | 212 |
| Más segunda lectura selectiva | 352 | 232 | 0,564 s | 3 | 181 |
| 52 con nuevas confirmaciones | 380 | 246 | 0,567 s | 3 | 189 |

**Cambiar de reloj** sumó 19 aciertos. **Esperar** evitó 18 falsos y dejó igual el total de aciertos frente al cambio de reloj. **Reconsiderar abstenciones** aportó 28 válidas y 14 aciertos sin añadir falsos. Las cuatro variantes se comparan con denominadores de selección distintos.

Se aplazaron 102 respuestas, con mediana de 3,10 s adicionales hasta la segunda lectura. La comprobación frágil del color de reposo motivó 46 esperas y concentró los 18 falsos evitados. Las 51 esperas por posible pausa pasaron de 26 a 25 aciertos y de 24 a 4 aciertos rápidos. Las otras cinco esperas se debieron a discrepancia entre relojes. Esto sugiere ensayar una comprobación intermedia cuando solo se sospecha una pausa. Las reglas permanecen congeladas.

## Dónde funciona y dónde falla

| Tipo simulado | Cruces | Válidas 51 → 52 | Aciertos 51 → 52 | Error medio 51 → 52 |
|---|---:|---:|---:|---:|
| Continuo | 1.152 | 284 → 305 | 207 → 222 | 0,422 → 0,415 s |
| Con reanudación | 384 | 65 → 75 | 6 → 24 | 1,472 → 1,185 s |
| Menos de 3 s | 404 | 141 → 147 | 106 → 112 | 0,374 → 0,390 s |
| De 3 a menos de 5 s | 512 | 124 → 134 | 69 → 85 | 0,714 → 0,565 s |
| De 5 a menos de 8 s | 536 | 84 → 98 | 38 → 49 | 0,885 → 0,799 s |
| De 8 a 10 s | 84 | 0 → 1 | 0 → 0 | Sin cifra → 4,084 s |

Las primeras dos filas agrupan por forma y las demás por tiempo. La modalidad se infiere de la señal y puede equivocarse. Solo se etiquetaron como reanudación 30 de 201 lecturas con reanudación ya visible en el conjunto con mapa. De las 46 veces que se predijo reanudación, 30 lo eran. El modelo todavía confunde una detención cercana al umbral con recuperación continua. Dos falsos residuales surgieron tras esperar y uno venía de 51 sin mapa estable. Los tres se produjeron en controles detenidos al 89 %.

En 349 de 380 válidas había mapa auditable. En las 349 el centro siguió en el dedo correcto en todos los cuadros evaluables tras quedar descubierto. En 323 el error mediano fue menor que un cuarto del radio del dedo. Las otras 31 válidas carecen de esa comprobación. La posición mediana mejoró de 0,327 radios con el centro anatómico a 0,092 con el óptico en este subconjunto. El simulador permite observar el punto verdadero. En video real la piel se deforma y el modelo de movimiento puede fallar.

### Por qué aún se pierden tantos videos

Entre los 1.536 cruces quedaron 1.156 sin cifra. En 717 faltó una ventana o mapa aprovechable, contando registro, huella, borde y saturación. Otros 422 se frenaron por comprobación anterior, ausencia de apoyo previo o veto de reposo. Las restantes 17 fueron rechazadas por plazo, señal, cierre o discrepancias. Los motivos describen el primer obstáculo observado y pueden solaparse en origen.

En las 343 mediciones válidas que combinaron relojes, la red temporal por sí sola consiguió 218 aciertos con error medio de 0,545 s. La combinación logró 229 y 0,546 s. Entre los 114 errores de la combinación, en 67 alguno de los seis candidatos tenía un tiempo a menos de medio segundo y en 47 todos fallaron. Si se conociera la modalidad simulada de antemano, el especialista de pausa acertaría en 33 de 71 reanudaciones, pero solo en 11 de 272 continuas. Son comparaciones retrospectivas sobre la misma selección, sin capacidad adicional de confirmar un cruce.

## Prueba separada de transferencia

Se probaron 384 videos de 96 manos nuevas, con 288 cruces, 96 controles, distinta altura de pausa y una recuperación continua de 8 a 10 s por mano. La cobertura pasó de 33 a 35 válidas, los aciertos de 22 a 24, el error de 0,623 a 0,477 s y los falsos quedaron en los mismos dos videos. Los aciertos rápidos bajaron de 22 a 19. No hubo cifras en los 96 continuos de 8 a 10 s. Sumando ambas pruebas, **solo se emitió una cifra válida y hubo cero aciertos entre 201 recuperaciones de 8 a 10 s**. En 84 de las 201 hubo mapa. En 73 de esos 84 casos el primer bloqueo fue la comprobación anterior.

Los dos falsos son de una misma mano. Los primeros 306 cuadros eran idénticos. A los 5,30 s desde la retirada simulada se informó 2,78 s en ambos. Un video se detuvo al 88,0 % y el otro llegó al 90 % a los 5,48 s. El primer cambio de píxeles ocurrió a los 5,50 s. Hace falta admitir que en ese momento las dos explicaciones eran compatibles.

## Alcance de las pruebas

Las 420 emisiones de 52 y las 109 decisiones de esperar entre ambos bancos se reprodujeron cortando físicamente los MP4. Se compararon 288 pares de reanudación y detención brusca. En 275 hubo al menos siete segundos de archivo idéntico para iniciar el análisis. Los 275 produjeron decisiones coincidentes, incluida la pareja que recibió la misma cifra falsa. Otras [361 pruebas de truncamiento](datos/prefijos.json) concordaron con las decisiones esperadas. Estos controles verifican coherencia temporal. No demuestran corrección de la medición.

### Control con imagen congelada

Tras la revisión de Fable 5.2 se conservaron las marcas de tiempo pero se repitió el último fotograma en cada una de las 109 esperas. El lector experimental comunicó 95 cifras con las secuencias originales y 70 con las copias congeladas. En 68 de estas últimas el cruce ya había ocurrido antes de congelar. Dos eran controles sin cruce. Los aciertos pasaron de 45 a 25 al suprimir las imágenes nuevas. En las ocho tomas cuya primera propuesta era prematura, las ocho copias congeladas quedaron sin cifra.

Como protección adicional, el lanzador local ahora bloquea una cifra aplazada si no hay un solo cuadro distinto tras la primera lectura. La comprobación detectó las 109 congelaciones y permitió las 109 secuencias originales. Los [resultados de esta prueba](datos/placebo.json) se mantienen separados de las cifras del examen. Un cambio por ruido o por un reflejo basta para superar esta comprobación de integridad del archivo.

Se cumplen los criterios fijados para elegir 52 como lector experimental local. Se conserva 51 como comparador. La siguiente prioridad es reconocer una pausa con seguimiento más frecuente y separar los candidatos lentos de las detenciones con menos de cinco segundos adicionales. Cualquier revisión requiere manos nuevas.
