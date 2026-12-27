# Capilar 51 · El centro óptico entra en el T90

**El cambio de sitio ayuda. Persisten problemas al decidir si ya hubo recuperación.** El lector de investigación 51 encuentra la zona de blanqueamiento del pulpejo, fija una sola posición relativa al dedo y vuelve a leer su trayectoria hasta el instante de respuesta. En el examen hubo 33 aciertos adicionales, 22 cifras válidas adicionales y los mismos 9 falsos. Solo el 12,6 % de las tomas con cruce terminaron con una medición a menos de medio segundo del tiempo simulado.

Estudio computacional en MP4 generados. Las manos, el color y la recuperación son simulados. Se excluyeron videos personales y la reserva 2.1.5. No hay validación clínica ni comparación contra humanos en esta ronda. La aplicación de iPhone y el binario de Mac conservan sus motores.

[Plan original](Plan.md) · [Reglas cerradas](Decision.md) · [Reproducción](Metodo.md) · [Examen](datos/examen.json) · [Errores](datos/errores.json)

## Resultado independiente

En 240 manos nuevas se ensayaron 12 condiciones por mano. Hubo 1.920 tomas que cruzaron el 90 % en la ventana y 960 sin cruce. Solo cuenta como medición válida una respuesta emitida después de alcanzar el 90 %, con independencia de su error de tiempo. Para un acierto se exige además un error absoluto estrictamente inferior a 0,50 s. Las abstenciones permanecen en el denominador de cobertura.

| Indicador | 50 | 51 con solo corrección | 51 con centro anatómico | 51 con centro óptico |
|---|---:|---:|---:|---:|
| Mediciones válidas | 384 | 384 | 392 | **406** |
| Cobertura sobre 1.920 cruces | 20,0 % | 20,0 % | 20,4 % | **21,1 %** |
| Aciertos bajo 0,50 s | 209 | 232 | 228 | **242** |
| Aciertos entre válidas | 54,4 % | 60,4 % | 58,2 % | 59,6 % |
| Error absoluto medio en las válidas | 0,705 s | 0,618 s | 0,646 s | **0,612 s** |
| Error de 3 s o más | 12 | 10 | 8 | 10 |
| Aciertos antes de 5 s adicionales | 159 | 176 | 169 | 182 |
| Falsos en 960 controles | 6 | 6 | 6 | 6 |
| Respuestas prematuras en tomas con cruce | 3 | 3 | 3 | 3 |
| Sin cifra en 2.880 videos | 2.487 | 2.487 | 2.479 | 2.465 |

La cobertura ganó 1,15 puntos porcentuales antes del redondeo. Tanto 50 como 51 marcaron erróneamente los mismos nueve videos. Los seis falsos en controles correspondieron a cuatro detenciones al 89 % y dos aproximaciones graduales a ese límite. En los 240 controles de brillo sin blanqueamiento y los 240 todavía activos a los 10 s no hubo respuestas. Cero falsos adicionales observados en esta muestra no garantiza que el riesgo sea igual en otros videos.

En las **384 mediciones válidas comunes**, el error medio bajó de 0,705 a 0,620 s. La reducción estimada fue de 0,085 s, con intervalo de remuestreo del 95 % de 0,060 a 0,112 s. Sobre la selección de cada lector, el intervalo de reducción fue de 0,066 a 0,122 s. Las diferencias emparejadas fueron +22 mediciones válidas (13 a 33) y +33 aciertos (17 a 50). Se hicieron 5.000 remuestreos de manos completas. Estos intervalos recogen variación entre manos dentro del simulador.

Se conservaron las 384 cifras válidas, con 39 errores corregidos y 17 aciertos perdidos. De las 22 nuevas cifras, 11 acertaron. Hubo 23 lecturas por la rama adicional porque una apareció a los 13,8 s del archivo, 0,2 s antes de una futura respuesta de 50. En ese caso el error aumentó de 0,483 a 1,235 s. Cuando 50 ya había contestado se conservó la fecha de emisión. Los tiempos del archivo incluyen reposo y presión. La ventana de análisis está limitada a 10 s desde la primera retirada estimada.

## ¿Aportó algo mover la región?

Comparado con la misma arquitectura entrenada alrededor del centro anatómico, el centro óptico ganó 16 cifras y perdió 2, con 14 aciertos netos adicionales. En las 390 tomas válidas compartidas entre estas variantes, el error bajó de 0,647 a 0,617 s. El intervalo de la reducción fue de 0,008 a 0,050 s. El de la diferencia de aciertos incluye cero (0 a 29). El control anatómico exige también la disponibilidad del mapa óptico para igualar las condiciones de entrada.

- Se consiguieron 1.108 mapas en 2.640 tomas con blanqueamiento. En esos mismos mapas, el centro óptico quedó a menos de 0,25 radios del punto simulado en 875, frente a 209 con el anatómico. La mediana de distancia bajó de 0,404 a 0,136 radios.
- **372 de 415 respuestas** utilizaron la nueva lectura. El centro permaneció sobre el dedo objetivo en todas sus muestras evaluables, y en 334 de esas tomas su distancia mediana al blanco fue inferior a 0,25 radios. Las otras 43 respuestas conservaron 50. La posición durante la oclusión permanece desconocida.
- El movimiento de la huella se siguió en una mediana del 79,6 % sin foco añadido (116 tríos completos de 240) y del 59,1 % con foco (29 de 240). Entre 187 pares disponibles, añadir el foco desplazó el centro óptico en una mediana de 0,227 radios. Los tríos medibles son una selección.
- En las 185 tomas con giro que permitieron construir el mapa, el percentil 95 de la deriva por toma tuvo una mediana de 0,065 radios. Usando solo la traslación fue de 0,100. Hay 1.144 tomas con giro y blanqueamiento en total. La pérdida de mapas con movimiento sigue siendo importante.
- En 61 de los 240 controles sin blanqueamiento se propuso una huella. Ninguna autorizó una cifra. El centro detecta contraste óptico y no demuestra contacto mecánico, fuerza ni perfusión.

## Qué relojes conviene agrupar

Se compararon las 15 medias simples posibles de cuatro relojes en 340 tomas con cifra previa válida y un mapa utilizable para corregirla. Se ensayaron otras 7 combinaciones en 555 tramos de al menos 9,8 s con mapa y cruce, incluidas abstenciones. Las dos muestras pueden solaparse. Estas comparaciones describen el examen y no se usaron para seleccionar de nuevo los pesos.

| Combinaciones ilustrativas | Error medio | Aciertos |
|---|---:|---:|
| Reloj anterior | 0,694 s | 189/340 |
| Corrección del reloj anterior | 0,641 s | 196/340 |
| Cruce directo de la señal visible | 0,919 s | 146/340 |
| Red espaciotemporal | 0,630 s | 216/340 |
| Media de los cuatro | 0,622 s | 192/340 |
| Media de corrección y red | **0,589 s** | **218/340** |
| Bosque y red en tramos largos | 1,166 s | 189/555 |
| Red sola en tramos largos | 1,209 s | 199/555 |

La correlación de errores entre la cifra previa y la corrección fue de 0,978. Fallaron juntas 128 veces, siempre en el mismo sentido. Los cuatro relojes individuales fallaron juntos en 59 casos, 49 en la misma dirección. En los 555 tramos largos, bosque y red fallaron juntos 292 veces, 284 en el mismo sentido. El acuerdo de relojes que comparten imágenes puede crear una falsa sensación de seguridad.

La combinación operativa estaba fijada de antemano. La corrección recibe un peso de 65 % y la red un 35 %, con límites al cambio. En la rama adicional se promedian bosque y red con vetos independientes del cálculo de segundos. El cruce directo solo limita discrepancias. Se conserva como línea de investigación por un resultado de las pausas. Entre 62 pausas con cifra previa y mapa, el cruce directo acertó 20 veces y la red 8. Entre 278 recuperaciones continuas comparables, el cruce directo acertó 126 y la red 208. Para elegir entre ambos en un video nuevo hay que reconocer la pausa sin consultar la etiqueta verdadera.

## Dónde falla todavía

| Condición | Cruces esperados | Válidas 50 → 51 | Aciertos 50 → 51 | Error medio 50 → 51 |
|---|---:|---:|---:|---:|
| Recuperación continua | 1.440 | 315 → 335 | 199 → 231 | 0,474 → 0,397 s |
| Pausa y reanudación | 480 | 69 → 71 | 10 → 11 | 1,762 → 1,629 s |
| Con reflejo | 960 | 68 → 71 | 27 → 32 | 0,863 → 0,760 s |
| Con giro y escala | 832 | 57 → 58 | 35 → 36 | 0,678 → 0,617 s |
| Con guante | 872 | 150 → 155 | 84 → 93 | 0,717 → 0,620 s |
| Tres dedos | 656 | 99 → 104 | 49 → 58 | 0,761 → 0,667 s |
| T90 menor de 3 s | 496 | 143 → 145 | 111 → 117 | 0,354 → 0,297 s |
| 3 a menos de 4 s | 298 | 89 → 91 | 39 → 43 | 0,716 → 0,657 s |
| 4 a menos de 5 s | 324 | 66 → 70 | 31 → 43 | 0,820 → 0,669 s |
| 5 a menos de 6 s | 308 | 48 → 54 | 18 → 22 | 0,991 → 0,862 s |
| 6 a menos de 8 s | 402 | 38 → 46 | 10 → 17 | 1,444 → 1,137 s |
| 8 a menos de 10 s | 92 | 0 → 0 | 0 → 0 | Sin estimación |

De los 164 errores de al menos 0,50 s en cifras válidas, 121 ocurrieron cerca del blanco, 21 con el centro alejado y 22 sin mapa nuevo. Las 60 mediciones erradas tras una pausa subestimaron el tiempo. Los nueve falsos heredados tenían el centro dentro de un cuarto de radio. Siete provenían de la rama rápida y dos de color y fase. De las abstenciones con un cruce verdadero, 402 ocurrieron por registro insuficiente, 378 por falta de fecha utilizable, 316 por el veto previo y 194 por una huella inestable.

**Cuatro falsos forman dos pares con un inicio idéntico.** Se compararon todos los píxeles decodificados. En una mano, los primeros 265 cuadros coincidían al emitir la respuesta a los 7,75 s. El primer cuadro distinto apareció a los 8,29 s. En otra mano, los 181 cuadros recibidos a los 5,65 s coincidían y la primera diferencia apareció a los 6,35 s. En cada par una toma quedó al 89 % y la otra volvió a recuperarse. Ninguna había cruzado al responder. Un lector causal que solo observa estos píxeles carece de evidencia para distinguir los desenlaces en ese momento.

**Siguiente hipótesis.** Separar la decisión de esperar de la estimación del tiempo. Probar en manos nuevas un detector de pausa cerca del umbral que exija evidencia posterior de reanudación y pueda mantener una respuesta indeterminada. Compararlo con el lector aquí fijado, contando también los aciertos que se retrasan o se pierden. Las clases verdaderas del simulador quedan excluidas del lector.

Se verificaron físicamente las 415 emisiones, además de [240 prefijos intermedios](datos/prefijos.json) con y sin respuesta. Los [resultados del piloto](datos/piloto.json), [estrés histórico](datos/desafio.json), [control del sitio y anillo](datos/falsacion.json) y [variantes para el reflejo](datos/variantes-luz.json) permiten revisar las alternativas descartadas.
