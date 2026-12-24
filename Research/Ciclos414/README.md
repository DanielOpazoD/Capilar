# Capilar 414–418 · Qué aprendió el reloj y dónde se equivoca

[Laboratorio interactivo](Capilar418.html) · [Plan previo](Plan.md) · [Decisión congelada](Decision418.md) · [Reproducir](Reproducir.md)

**Se conserva 376 como base experimental.** El nuevo reloj relativo reconoce mucho mejor los cambios de velocidad en la misma escena. Al medir una sola toma, 418 obtiene tantos aciertos lentos como 412 y agrega una falsa alarma. No se modificaron las aplicaciones ni la reserva 2.1.5.

## Resultado en las 48 manos nuevas

Se analizan 9,90 segundos desde la primera retirada del operador. Se estima cuándo el pulpejo cruzó el 90 % del color programado. Hasta antes de 8 s se pide el lado correcto y error absoluto menor de 0,5 s. Desde 8 s se pide confirmar la recuperación y clasificarla como prolongada. Una respuesta en un control o una confirmación anterior al cruce es una falsa alarma. Una recuperación real en el lado equivocado de 8 s se cuenta por separado.

| En los mismos 960 intentos simulados | Base 376 | 412 | 418 |
|---|---:|---:|---:|
| Cifras entre 6 y menos de 8 s | 34/192 | 36/192 | 36/192 |
| Cobertura en esa banda | 17,7 % | 18,8 % | 18,8 % |
| Aciertos estrictos | 24/192 | 21/192 | 21/192 |
| Aciertos entre cifras | 70,6 % | 58,3 % | 58,3 % |
| Error absoluto medio de esas cifras | 0,431 s | 0,467 s | 0,462 s |
| Prolongados reconocidos | 0/96 | 0/96 | 0/96 |
| Prolongados clasificados como cortos | 8 | 8 | 8 |
| Respuestas útiles en todas las recuperaciones | 54/384 | 43/384 | 44/384 |
| Falsas alarmas en controles | 14/576 | 5/576 | 6/576 |
| Confirmaciones anteriores al cruce | 0 | 0 | 0 |

Entre las 35 cifras lentas comunes a 412 y 418 el error medio de ambos fue 0,471 s. Se ganó un acierto y se perdió otro en dos tomas de la misma mano de 6,03 s. El pequeño descenso agregado del error se explica por el cambio de casos. La única ganancia neta de respuestas útiles fue rápida, en una toma de 4,6 s que pasó de 3,20 a 5,01 s. Los aciertos lentos proceden de diez manos en ambos lectores.

| Tramo simulado | Cifras 418 | Aciertos 412 → 418 | Error medio de 418 |
|---|---:|---:|---:|
| 2 a menos de 6 s | 31/96 | 22 → 23 | 0,463 s |
| 6 a menos de 7 s | 33/96 | 19 → 19 | 0,471 s |
| 7 a menos de 8 s | 3/96 | 2 → 2 | 0,366 s |
| 8 a 8,5 s | 8 cifras erróneas y 88 abstenciones | 0 → 0 | Se exige categoría |

De las 93 abstenciones entre 7 y menos de 8 s, 77 ocurrieron en la comprobación de cruce frente a detención, 11 por inestabilidad, cuatro por residuo y una por pérdida óptica. Son los primeros motivos de rechazo. Pueden coexistir otros. La detección de la retirada permitió obtener señal en las 288 recuperaciones lentas. Los diez perfiles ausentes son de una mano rápida con mayor compresión y se contabilizan como intentos.

Examen y réplica aportaron respectivamente 11 y 10 aciertos lentos para ambos modelos. Las seis falsas alarmas de 418 ocurrieron en examen. En 10.000 remuestreos por mano dentro de serie y banda, el intervalo descriptivo del 95 % del cambio de error frente a 412 fue de −0,020 a 0,000 s, el de aciertos de 0 a 0 y el de falsas alarmas de 0 a +3. La falta de variación de los aciertos refleja que las diferencias se cancelan dentro de una mano. No demuestra equivalencia futura. Ambos bancos usan el mismo simulador.

[Resultados por serie y condición](Resultados418.json) · [Tabla por toma](Evaluacion418.csv) · [Alertas por lector y archivo](Alertas418.csv) · [Auditoría de señal](Auditoria418.json)

## Dónde se invirtió el resultado

En el panel, **Examinar la nueva falsa alarma frente a 412** abre el control detenido al 88 %. El botón **Cambiar desenlace** permite ver la recuperación gemela. Ambas son de la mano 30901017 con operador con guante, luz estable, cinética doble, sin movimiento añadido y CRF 18. La recuperación cruza en 4,8 s. El lector se abstuvo en ella y atribuyó 6,73 s al control. Con mayor compresión se abstuvo en ambas.

| Últimas dos ventanas | Recuperación | Control |
|---|---:|---:|
| Color programado | 98,33 % | 88,00 % |
| Color según el déficit fino | 91,54 % | 94,21 % |
| Puntuación interna de cruce | 0,488 | 0,923 |

Los dos archivos ya tienen píxeles diferentes antes del cruce y el inicio estimado coincide. En el último segundo, 11 de las 13 zonas del primer perfil óptico y 10 tras normalizar conservan el orden físico esperado. La estimación de déficit y la puntuación de cruce lo invierten. La dispersión entre redes del residuo final del control fue apenas 0,28 puntos aunque el error fue de 6,21 puntos. La concordancia entre redes que comparten datos y entradas puede coexistir con un error grande.

El [análisis exploratorio posterior](Inversion418.json) incluye los 380 pares con señal en ambas tomas. En 27 la mediana de los 13 puntos iniciales invirtió el orden final, en 35 lo hizo la señal normalizada y en 28 la puntuación de cruce. Se comparan etapas y salidas distintas. No se puede atribuir la causa a una capa concreta. Las señales iniciales ya tienen procesamiento óptico. Los pares solo existen en simulación y nunca entran juntos al lector.

## Qué aportan las cinco propuestas

**414 · Velocidad separada del tiempo absoluto.** En 96 tríos de otras doce manos se probaron 6,5, 7,5 y 8,5 s sobre la misma escena. Ante una diferencia programada de 2 s, el reloj relativo recuperó 1,787 s en promedio y ordenó 90/96 tríos. El error absoluto del cambio fue 0,409 s frente a 0,914 s del reloj absoluto de 412. La diferencia por mano fue de −0,505 s, con intervalo del 95 % entre −0,611 y −0,404. El reloj relativo carece de origen absoluto. Sirve para comparar tomas emparentadas. Todavía no da el tiempo en una toma aislada.

**415 · Dos formas con el mismo T90.** Se añadieron 764 ejemplos de entrenamiento. En 144 pares independientes la diferencia absoluta por cambiar la forma bajó de 0,482 a 0,330 s, una reducción de 0,152 s con intervalo de 0,103 a 0,210. Se pagó un coste. La mediana absoluta de 418 responde menos al cambio de velocidad y se concentra hacia el centro. Su error interno global pasó de 0,560 a 0,535 s, con intervalo del cambio de −0,079 a +0,022 s. Estas mediciones incluyen abstenciones.

| Distribución temporal | Cambio observado de 2 s | Diferencia por forma | Error absoluto interno | Orden correcto |
|---|---:|---:|---:|---:|
| 412 | 1,125 s | 0,482 s | 0,560 s | 76/96 |
| Velocidad separada | 0,966 s | 0,388 s | 0,540 s | 79/96 |
| Con forma | 0,780 s | 0,299 s | 0,538 s | 80/96 |
| Con residuo | 0,935 s | 0,368 s | 0,540 s | 81/96 |
| Con ambos | 0,756 s | 0,281 s | 0,551 s | 79/96 |
| Conjunto 418 | 0,864 s | 0,330 s | 0,535 s | 80/96 |

**416 · Distancia al 90 %.** En detenciones cercanas al umbral, a los 9,75 s el error del déficit fino frente al de 412 bajó de 2,22 a 1,51 puntos con CRF 18 y de 2,51 a 2,09 con CRF 28. En recuperaciones en esa misma franja empeoró de 1,45 a 1,73 y de 1,84 a 1,92. La evaluación se limita a instantes cuyo objetivo real está a seis puntos o menos del cruce, con alineación a la retirada observada.

**417 · Pérdida óptica.** Hasta el T90 programado 71 de 384 pares tienen píxeles idénticos, nueve a medio segundo adicional, tres a un segundo y dos hasta el final. En 380 pares evaluables, la predicción de pérdida alcanzó AUC 0,741 y error cuadrático medio 0,130 frente a 0,152 de una constante con la frecuencia observada. Ninguna de las seis falsas alarmas provenía de un par idéntico hasta el cruce. Eliminar el uso directo de pérdida permitió un acierto lento más y mantuvo seis falsas alarmas. Eliminar el uso directo del residuo mantuvo 21 aciertos y seis falsas alarmas. No se cambió la decisión al ver estos resultados.

**418 · Estabilidad.** De 192 recuperaciones recodificadas, 33 dieron respuesta útil con CRF 18 y 11 con CRF 28. Solo siete fueron útiles en ambas. Estos cambios de compresión y luz no prueban generalización a diferentes cámaras reales, pacientes ni protocolos. No se evaluó superioridad frente a personas.

[Tríos y formas](Formas415.md) · [Velocidades](Velocidad418.json) · [Riesgo óptico](Perdida417.md) · [Diseño y píxeles](Diseno418b.md)

## Ejecución y controles

Cuatro NVIDIA L4 de Google Cloud en dos regiones entrenaron 16 redes, con 38.400 actualizaciones y 6.144.000 presentaciones de perfiles de entrenamiento. El coste estimado fue de USD 0,42 y el acumulado de la serie de USD 35,24. Es una estimación, pendiente de la factura. Se eliminaron las dos tareas regionales, el almacenamiento temporal y la cuenta de ejecución. El conjunto de servicios habilitados y los roles comprobados volvieron al estado previo. [Registro](nube/Nube.json) · [Entrenamiento](nube/README.md).

Pasaron 53 pruebas automatizadas. En las [149 relecturas desde MP4](Paridad418.json) coincidieron las decisiones con el cálculo por lotes y la diferencia temporal máxima fue inferior a una millonésima de segundo. El laboratorio offline pasó 232 comprobaciones por ancho a 320, 390, 768 y 1.200 píxeles. El [sello](Sello418.json) permite verificar que el candidato se mantuvo fijo.

## Qué probar a continuación

1. Anclar el reloj relativo a referencias del propio video y contrastarlo con cambios de velocidad conocidos. Exigir sensibilidad a la duración junto con invariancia de forma.
2. Localizar en qué transformación cambia el orden de los gemelos mediante sustituciones de canales controladas en desarrollo.
3. Entrenar para conservar el orden del déficit entre recuperación y detención en cada zona fiable. Incluir controles con discrepancia pequeña entre redes y gran error común.
4. Separar la incertidumbre por compresión de la incertidumbre del modelo. Exigir consistencia al recodificar la misma toma sin usar una segunda toma durante la medición.
5. Probar en manos nuevas alrededor de 7–8,5 s antes de proponer cambios de base. Hará falta además una referencia temporal independiente en videos reales autorizados.
