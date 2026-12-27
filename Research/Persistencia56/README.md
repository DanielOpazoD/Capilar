# Capilar 56 · Persistencia del color del pulpejo

**En 5.056 videos simulados, Capilar 56 acertó 22 veces más y añadió 14 mediciones válidas. Los mismos 13 videos produjeron falsos positivos.** La mejora se concentra en tomas sin reflejo. Cuando se añadió un reflejo, el error medio disminuyó pero la mejora en aciertos fue de solo uno y el tiempo se volvió menos estable al invertir el recorrido de la luz.

Se conserva 56 como lector experimental local por cumplir el [plan previo](Plan.md). El visor y el lector de investigación se distribuyen por separado de las apps de iPhone y macOS, que permanecen sin cambios. Este resultado procede exclusivamente de simulaciones. Falta comprobarlo en personas y cámaras reales. Tampoco demuestra superioridad frente a un observador humano.

## Qué estamos midiendo

El T90 óptico se cuenta desde el primer movimiento estimado de retirada del dedo del operador hasta que el pulpejo recupera el 90 % del cambio de color. Se siguen parches en el mismo tejido estimado. El color de reposo solo puede vetar una cifra. El lector tiene hasta diez segundos tras la retirada para decidir. **El tiempo estimado y el momento de emisión son distintos.** Una abstención deja el resultado indeterminado.

Una medición es válida para comparar tiempos si el simulador ya había cruzado el 90 % al emitirse la cifra. Un acierto exige además un error absoluto estrictamente menor de 0,50 s. Contamos como falso positivo cualquier emisión cuando el cruce aún no ocurrió o no ocurre en la ventana. Un error temporal grande tras el cruce cuenta como fallo de precisión.

## Comparación independiente

| En los cinco exámenes, 632 manos | Capilar 55 | Capilar 56 |
|---|---:|---:|
| Videos con cifra, incluidos falsos | 582/5.056 (11,51 %) | 596/5.056 (11,79 %) |
| Cobertura válida sobre 2.834 cruces | 569 (20,08 %) | 583 (20,57 %) |
| Aciertos sobre los 2.834 cruces | 395 (13,94 %) | 417 (14,71 %) |
| Aciertos entre las mediciones válidas | 69,42 % | 71,53 % |
| Error absoluto medio en las válidas | 0,465 s | 0,437 s |
| Error medio en las 569 válidas comunes | 0,465 s | 0,434 s |
| Aciertos con menos de 5 s tras el cruce | 292 | 305 |
| Falsos en 2.222 controles sin cruce | 10 (0,45 %) | 10 (0,45 %) |
| Emisiones prematuras | 3 | 3 |
| Abstenciones | 4.474 | 4.460 |
| Errores de 3 s o más | 2 | 1 |

Se ganaron 47 aciertos y se perdieron 25. De las 14 lecturas adicionales, nueve acertaron y cinco tuvieron un error de medio segundo o más. Ninguna lectura válida anterior se perdió. El error medio de esas 14 fue 0,567 s. La mediana de la demora para confirmar una lectura válida fue 3,81 s tras el cruce en ambas versiones. El sesgo medio firmado pasó de +0,006 a +0,041 s.

Al remuestrear manos completas 5.000 veces, los intervalos del 95 % fueron de +7 a +22 válidas, +5 a +39 aciertos y de −0,052 a −0,012 s de diferencia de error medio en las válidas comunes. La diferencia de aciertos del banco principal por sí solo abarca de −1 a +30. Esta mezcla de escenarios se diseñó para detectar fallos. Sus proporciones no estiman frecuencias poblacionales. Que los falsos coincidan aquí no garantiza riesgo igual en otros videos.

## Dónde mejora y dónde falla

| Prueba | Videos | Cruces | Válidas 55 → 56 | Aciertos 55 → 56 | Error medio 55 → 56 | Falsos en ambas |
|---|---:|---:|---:|---:|---:|---:|
| Principal | 2.880 | 1.920 | 425 → 431 | 291 → 305 | 0,490 → 0,457 s | 5 |
| Pausas y lentos | 384 | 288 | 39 → 40 | 32 → 32 | 0,318 → 0,299 s | 0 |
| Reanudación cerca del límite | 192 | 18 | 0 → 0 | 0 → 0 | Sin estimación | 0 |
| Mesetas y actividad tardía | 640 | 128 | 5 → 5 | 1 → 1 | 0,696 → 0,706 s | 7 |
| Luz y persistencia | 960 | 480 | 100 → 107 | 71 → 79 | 0,406 → 0,396 s | 1 |

El último banco incluye tomas **sin** destello. El desglose siguiente reúne todos los bancos. Cada grupo clasifica por separado los mismos videos.

| Condición | Cruces | Válidas 55 → 56 | Aciertos 55 → 56 | Error medio 55 → 56 |
|---|---:|---:|---:|---:|
| Sin reflejo añadido | 1.295 | 448 → 458 | 332 → 353 | 0,407 → 0,379 s |
| Con reflejo añadido | 1.539 | 121 → 125 | 63 → 64 | 0,681 → 0,648 s |
| Con guante | 1.323 | 225 → 233 | 163 → 170 | 0,461 → 0,441 s |
| Sin guante | 1.511 | 344 → 350 | 232 → 247 | 0,468 → 0,435 s |
| Dos dedos | 1.963 | 420 → 431 | 302 → 321 | 0,428 → 0,397 s |
| Tres dedos | 871 | 149 → 152 | 93 → 96 | 0,570 → 0,549 s |
| T90 menor de 3 s | 666 | 182 → 183 | 150 → 150 | 0,334 → 0,342 s |
| De 3 a menos de 5 s | 861 | 243 → 247 | 161 → 173 | 0,485 → 0,434 s |
| De 5 a menos de 8 s | 994 | 141 → 149 | 83 → 93 | 0,571 → 0,530 s |
| De 8 a 10 s | 313 | 3 → 4 | 1 → 1 | 1,911 → 1,485 s |

El 76,5 % de los cruces duró al menos 3 s. La evidencia para tiempos de 8 a 10 s es muy escasa entre las cifras emitidas. Las principales causas registradas de abstención incluyen 1.141 fallos de registro espacial, 1.053 rechazos de la comprobación anterior, 832 casos sin fecha utilizable y 652 con centro inestable. Se incluyen los controles que debían rechazarse.

## Separar los efectos de cada cambio

| Motor | Válidas | Aciertos | Error medio | Falsos |
|---|---:|---:|---:|---:|
| 55 espacial, referencia | 569 | 395 | 0,465 s | 13 |
| 55T temporal ampliado | 571 | 392 | 0,473 s | 13 |
| Reloj 56 con los permisos de 55 | 569 | 408 | 0,434 s | 13 |
| 56 con comprobación de persistencia | 583 | 417 | 0,437 s | 13 |

El reloj aporta 13 aciertos netos y los permisos adicionales otros nueve. El [análisis de los reflejos](Optica.md) contrasta por separado las dos redes y la sensibilidad a la dirección del foco. La corrección óptica parcial todavía permite confundir un brillo móvil con una recuperación. La comprobación física de las 596 emisiones, 306 pasos de espera y una oportunidad anterior reprodujo las decisiones. Se repitieron además 72 recorridos completos, incluidas las ampliaciones.

En [238 pruebas adicionales](datos/Intervenciones.json) se sustituyó el futuro por una imagen congelada o por esa imagen con ruido y un foco móvil. Se probaron las 105 esperas y, por separado, las 14 ampliaciones. En estas últimas se detuvo la recuperación al 72 % del tiempo hasta el cruce, siempre antes del T90. Ninguna variante generó una cifra. En 84 de las 105 esperas el cruce ya había ocurrido al congelar el video. Estas pruebas miden la respuesta a un futuro alterado y no añaden 238 controles independientes sin cruce.

## Cómo explorar la entrega

Abre **Explorar.html** de la carpeta de resultados. El caso 02 muestra cómo un cambio de sentido del foco altera el T90. El 04 deja ver el falso positivo por luz sola. **Medir-56.command** es el lector local. El [método](Metodo.md) explica las dependencias y la reproducción. La [revisión](Revision.md) recoge las aportaciones y los criterios que fallaron. Los archivos Por-video.csv, Adicionales.csv, Falsos-positivos.csv y Optica.csv permiten inspeccionar cada caso. Los [resultados completos](datos/Resultados.json) incluyen todas las particiones.
