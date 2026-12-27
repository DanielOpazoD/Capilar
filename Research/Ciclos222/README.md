# Capilar 222–226 · ¿Qué parte de la medición mejoró?

[Panel interactivo](Panel.html) · [Resultados por toma](Tomas.csv) · [Protocolo](Protocolo.md) · [Reproducción](Reproducir.md) · [Revisión de Gemini Neon](Neon.md)

**Decisión. Mantener el motor instalado.** El nuevo detector de retirada descartó mejor los movimientos de cámara en simulación. En el examen de T90, el candidato 226 acertó en una proporción algo mayor de las cifras emitidas, pero perdió cobertura frente al 220. En una prueba histórica de compresión fuerte reapareció un falso positivo que el 220 evitaba. La mejora en videos reales sigue sin demostrarse. Las versiones de Mac y iPhone quedan intactas.

## Resultado del examen 227

Se crearon 1.920 MP4 de 240 manos sintéticas nuevas. Hubo 864 recuperaciones hasta el 90 % y 1.056 controles. El reloj parte del comienzo estimado de retirada del operador. El examen retrospectivo usa 9,9 s posteriores a ese inicio. No evalúa la emisión en tiempo real. Los resultados de 8 s o más se agrupan en el lector y se mantienen sin truncar para comparar errores.

| Lector | Cifras válidas | Cobertura | Aciertos <0,50 s | Precisión temporal | Error absoluto medio | Errores ≥1 s | FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| 214 | 195 | 22,57 % | 184 | 94,36 % | 0,2170 s | 2 | 2 |
| 220 | 202 | 23,38 % | 190 | 94,06 % | 0,2188 s | 2 | 2 |
| 226 | 197 | 22,80 % | 187 | 94,92 % | 0,2184 s | 2 | 2 |

**El 226 acertó en 187 de 864 recuperaciones, un 21,64 % del total.** En las otras 667 recuperaciones sin cifra válida, 648 fueron abstenciones del selector, 12 fallaron en geometría, 6 en seguimiento y una recibió un veto. Entre las omitidas, 315 propuestas internas habrían acertado y 163 habrían errado por al menos un segundo. La abstención es el principal límite. El 226 midió por lo menos una toma de 79 manos frente a 82 del 220.

El denominador de cobertura incluye todas las recuperaciones. La precisión temporal se calcula entre las cifras válidas. Una cifra sin cruce o emitida antes del cruce se cuenta aparte como falso positivo. Las dos cifras falsas del examen nuevo se dieron en los mismos controles para los tres lectores.

| Duración simulada | Recuperaciones | Cifras 220 | Aciertos 220 | Cifras 226 | Aciertos 226 |
|---|---:|---:|---:|---:|---:|
| <3 s | 136 | 55 | 55 | 51 | 51 |
| 3 a <6 s | 152 | 43 | 39 | 43 | 40 |
| 6 a <8 s | 480 | 99 | 91 | 98 | 91 |
| Desde 8 s | 96 | 5 | 5 | 5 | 5 |

De las 196 cifras válidas compartidas, el 220 acertó 184 y el 226 acertó 186. El 226 añadió una cifra correcta pero descartó otras seis correctas. En el reto lento, el 226 acertó en 11 de 192 recuperaciones con contraste basal y 72 de 192 con contraste aumentado. El contraste artificial se modifica en el generador antes de comprimir. Amplificar un video ya comprimido no recupera necesariamente esa diferencia.

En 30.000 remuestreos bayesianos pareados por mano y estrato, los intervalos centrales del 95 % para 226 menos 220 fueron de −1,37 a −0,03 puntos porcentuales en cobertura, de −0,02 a +2,61 puntos en precisión y de −7,2 a +6,5 ms en error medio. El resultado respalda la pérdida de cobertura. Persiste incertidumbre sobre la mejora temporal. [Comparaciones completas](Resultado.json)

## Dónde se equivocó

La [auditoría de controles](Controles.json) abarca 10.944 lecturas por motor con 6.240 controles, incluidos históricos y distintas codificaciones de los mismos casos. Son 10.176 claves distintas. El 220 tuvo 3 falsos positivos y el 226 tuvo 4. Los recuentos acumulados incluyen el examen nuevo y las tomas relacionadas.

* En el examen nuevo una recuperación se detuvo suavemente en 87,86 %. El 226 anunció 2,604 s. En la pareja que sí cruzó, con T90 de 2,241 s, informó 2,343 s.
* En el control detenido en 89,27 % con cambio de luz, el 226 informó 7,139 s. En la pareja completa informó 7,130 s. Las cuatro familias de redes asignaron al control más de 98 % de probabilidad de cruce. En la versión sin esa perturbación luminosa el mismo lector se abstuvo.
* Persistió el falso positivo histórico al 89,65 % de la serie 203. En la prueba 221 con compresión fuerte, el 226 volvió a emitir 1,582 s ante una detención al 89,8 %. El 220 se abstuvo. Con las otras dos calidades los tres se abstuvieron.
* Los dos errores de al menos un segundo del examen nuevo pertenecen a una misma mano. Para 6,394 s, las estimaciones fueron 7,920 y 8,123 s. Ambos errores y los dos falsos positivos ocurrieron con pausa y giro. Hubo 426 videos de esa combinación. Es una hipótesis para un próximo examen independiente.

Se volvió a leer una [muestra de 28 archivos](Relectura.json) con todos los cambios de admisión entre lectores. Las decisiones coincidieron y la mayor diferencia temporal fue inferior a 0,001 ms. También se repitieron directamente siete archivos que incluyen errores graves, controles y pares [documentados aquí](Fallos.json).

## Qué cambia al perturbar la misma toma

Se compararon 96 manos con cuatro versiones del mismo relleno lento y su control. Cada fila contiene 96 recuperaciones y 96 controles. Es un [análisis posterior al examen](Contrastes.json).

| Condición de la cámara | Cifras 226 | Aciertos 226 | FP |
|---|---:|---:|---:|
| Sin perturbación adicional | 21 | 20 | 0 |
| Solo luz | 23 | 22 | 1 |
| Solo movimiento | 24 | 23 | 0 |
| Luz y movimiento | 18 | 18 | 0 |

Al añadir movimiento con y sin la perturbación de luz, la fecha interna varió al menos 0,5 s en 47 de 188 pares con perfil. Al añadir luz varió en 36 de 189. Entre las decisiones emitidas a ambos lados de cada intervención, el desplazamiento máximo fue de 0,350 s y 0,405 s respectivamente. Este contraste muestra el efecto de seleccionar tomas. El número de aciertos ganados y perdidos fue de 11 y 12 al añadir movimiento, y 8 y 11 al añadir luz. Los intervalos de remuestreo por mano incluyen cero para ambos cambios netos. No hay base para atribuir todos los errores a una única causa.

## Los cinco ciclos

**222 · Dedo descubierto y dirección.** En [240 recortes de manos distintas](Localizacion.json) con varios dedos y sin reposo inicial, hubo 215 retiradas aceptadas por el 220 y 221 por el 222. Con guante pasaron de 102 a 103 de 114 y sin guante de 113 a 118 de 126. En 240 paneos sintéticos de un cuadro fijo los falsos avisos de retirada bajaron de 8 a 0. Hubo cero en 240 inversiones y 240 cuadros congelados. Diez de las 221 posiciones aceptadas se alejaron más de seis píxeles del centro de referencia en la rejilla de 48 × 80. El error medio de inicio entre aceptadas pasó de 12,1 a 13,3 ms y una se desvió 167 ms. El recorte se apoya en el inicio simulado para preparar la prueba. La detección de movimiento aislada no permite emitir un T90.

**223 · Contraste y referencias.** [Ocho redes en cuatro tareas NVIDIA L4](nube/README.md) con pico de dos GPU simultáneas. Sobre 858 recuperaciones con perfil del examen, sin filtro de admisión, el brazo base acertó 484 veces, la amplificación 482, las referencias adaptativas 466 y ambas 482. El promedio acertó 489, pero también dio una probabilidad de cruce superior al 90 % a 25 controles. Esta probabilidad y el porcentaje de recuperación del color son magnitudes distintas. Gasto estimado con espera de USD 0,43, acumulado estimado de USD 25,51 del límite de USD 100. El [registro de cierre](nube/Nube.json) confirma la eliminación de los recursos del piloto y la restauración de servicios y permisos verificados. La facturación definitiva puede diferir.

**224 · Seguimiento del tejido.** En 64 manos de desarrollo con anclas iniciales conocidas, la [superficie deformable 2,5D](registro/README.md) bajó el error de 0,380 a 0,283 píxeles frente a la transformación afín con giro y deriva. Tras recodificar, entre las mismas 321 poses aceptadas, los errores de al menos un píxel aumentaron de 2 a 231. Se mantuvo fuera del lector.

**225 · Referencias de iluminación.** En [509 perfiles de desarrollo](Referencias.json), anular el cambio de color del halo movió la fecha condicional al menos 0,5 s en 85 perfiles. Hacerlo con la falange la movió en 34. Ambos experimentos perdieron tres cifras de 70. La rama de referencia adaptativa asignó en promedio un 67,8 % del peso a la falange. Estas intervenciones aíslan sensibilidad del modelo, sin demostrar que la falange conozca la luz verdadera. En 378 parejas lentas alineadas, al T90 había 54 sin diferencia RGB disponible en el tejido. En 47 de esas 54 ya había diferencias medio segundo después. Aumentar de 13 a 127 puntos no añadió discriminación en el instante del cruce. [Auditoría del banco](banco/README.md)

**226 · Fecha y transferencia.** La política combina el 214 con una corrección temporal robusta, un 15 % del desplazamiento de la nueva red y un límite total de 180 ms. La comprobación auxiliar lee por separado cinco zonas centrales y ocho periféricas sin amplificar. Se eligió en desarrollo entre 6.480 configuraciones y se selló antes de leer el examen. Se revisaron 70 archivos públicos de desarrollo, 54 fuera del formato vertical requerido. En los 16 compatibles con el formato no hubo retiradas confirmadas con el original ni con las dos compresiones. Incluyen otros sitios y maniobras, sin referencias cuantitativas adecuadas. En 32 recortes sintéticos, la compresión fuerte cambió tres decisiones de localización y desplazó hasta 33 ms las marcas compartidas. [Prueba de transferencia](Transferencia.json)

## Separar la fecha de la decisión

Después de comprobar la regresión del 221 se definió una [variante de fecha](Adicional.md). Mantiene la decisión, el inicio y el momento de emisión del 220. Si ambos lectores aceptan, emplea la fecha del 226. Con esta definición la cobertura y el conjunto de falsos positivos permanecen iguales a los del 220. También se conservan sus errores de admisión.

En los 1.920 videos del examen ya conocido, esta variante habría acertado 192 veces frente a 190 en las mismas 202 cifras, con errores medios de 0,2174 y 0,2188 s. En las 10.944 lecturas relacionadas, los aciertos habrían subido de 1.009 a 1.015 sobre 1.088 cifras válidas. Son comparaciones exploratorias porque este ajuste se definió después de observar los resultados.

### Comprobación posterior sobre 288 MP4 de 32 manos nuevas

Se congeló la variante antes de leer estas 128 recuperaciones y 160 controles. Se comprobaron todas las tomas desde video sin reutilizar la decisión precalculada. [Datos](Adicional.json) · [Comparación](Confirmacion.json)

| Lector | Cifras válidas | Cobertura | Aciertos <0,50 s | Precisión temporal | Error absoluto medio | FP |
|---|---:|---:|---:|---:|---:|---:|
| 220 | 45 | 35,16 % | 43 | 95,56 % | 0,1762 s | 0 |
| 226 completo | 42 | 32,81 % | 41 | 97,62 % | 0,1845 s | 0 |
| 220 con revisión de fecha | 45 | 35,16 % | 44 | 97,78 % | 0,1748 s | 0 |

La variante ganó **un acierto** y redujo el error medio en 1,4 ms. Ningún lector tuvo errores de un segundo o más en esta muestra. En el subgrupo de reto lento los tres acertaron las mismas 17 de 64 recuperaciones y la revisión de fecha elevó el error medio de 0,1858 a 0,1873 s. La señal de mejora es pequeña y sigue limitada al simulador. Esta muestra tiene una composición diferente del 227. Comparar lectores dentro de cada muestra.

## Próxima prioridad

Conseguir tomas originales del mismo pulpejo con reposo visible, compresión directa y retirada lateral, con y sin guantes, y varias posiciones de cámara. Marcar la zona y la retirada de forma independiente de la predicción. Separar personas y sesiones de entrenamiento y evaluación. Para la luz conviene contrastar una referencia externa estable con la falange, y para el movimiento conviene verificar la textura antes de reducir la resolución. La principal pregunta pendiente es cuándo una señal tenue permite distinguir una detención de una recuperación real.

Para probar una grabación de investigación, usar el original vertical 9∶16. Mostrar el pulpejo descubierto durante 1–2 s antes de comprimir, seguir el protocolo de presión elegido y mantener dedo y cámara inmóviles 10 s tras soltar. Si el color sigue cambiando a los 5 s, conservar 15 s para revisión. El lector analiza como máximo los primeros 40 s del archivo y limita la observación de la recuperación a 10 s. La marca de movimiento del visor es una posición en el archivo. No constituye una medición de relleno. Resultados sin validación clínica.
