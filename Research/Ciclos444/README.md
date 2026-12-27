# Capilar 444–448 · ¿Cuándo termina lo que vemos?

[Abrir prueba ciega](Piloto447.html) · [Explorar umbrales y métricas](Capilar448.html) · [Ver los 384 archivos de evaluación](Evaluacion448.csv) · [Reproducir](Reproducir.md)

**Decisión. Mantener 448 en investigación.** Hay más cifras, más aciertos totales y las mismas tres falsas alarmas que en 442. El error medio creció al incorporar las tres cifras adicionales. No se sustituye la base experimental 376 ni se modifica la aplicación del iPhone. El T90 sigue siendo el primer cruce programado del 90 % desde el comienzo de la retirada. El 90 % pertenece a la curva interna simulada. En un video real no conocemos directamente esa curva.

## El experimento principal

528 videos de 88 manos simuladas. Reservamos 24 manos para desarrollo y para el piloto humano. El examen y la réplica suman 64 manos nuevas, 384 videos. Cada mano aparece en tres situaciones, con y sin un efecto artificial en un dedo vecino. Hay 96 recuperaciones anteriores a 8 s, 32 prolongadas, 128 detenciones y 128 controles sin blanqueamiento. No se abrió la reserva 2.1.5.

| Lector | Cifras antes de 8 s | Aciertos <0,5 s | Error medio de las cifras | Prolongados correctos | Lado incorrecto | FP en controles |
|---|---:|---:|---:|---:|---:|---:|
| Base 376 | 32/96 | 26 | 0,468 s | 0/32 | 5 | 3/256 |
| Referencia 442 | 30/96 | 20 | 0,458 s | 2/32 | 2 | 3/256 |
| Solo corrección del tiempo | 30/96 | 21 | 0,425 s | 2/32 | 2 | 3/256 |
| Candidato 448 | 33/96 | 22 | 0,476 s | 2/32 | 2 | 3/256 |

448 dio alguna respuesta en 40 de 384 videos. Entre ellos hay 3 respuestas a controles parciales, 2 errores de lado, 2 prolongados correctos y 33 cifras en eventos anteriores a 8 s. Hubo 344 abstenciones, incluidas las 253 de los controles correctos. Las tres alarmas corresponden a los mismos archivos que en 442. En los 30 eventos con cifra compartida el cambio medio fue de −0,033 s, con intervalo del 95 % de −0,087 a +0,012 s. Para el cambio de aciertos el intervalo fue de −4 a +8. Son percentiles de 10.000 remuestreos de manos por serie. La repetición de las mismas manos bajo varios escenarios impide tratar cada película como independiente.

| Escenario | Cifras 442 → 448 | Aciertos 442 → 448 | Error 442 → 448 |
|---|---:|---:|---:|
| Principal, sin recuperación artificial del vecino | 16 → 17 de 48 | 10 → 11 | 0,504 → 0,495 s |
| Con vecino artificial | 14 → 16 de 48 | 10 → 11 | 0,406 → 0,455 s |
| De 6 a menos de 7 s | 11 → 12 de 32 | 10 → 9 | 0,283 → 0,305 s |
| De 7 a menos de 8 s | 5 → 6 de 32 | 1 → 1 | 1,179 → 1,117 s |

La serie principal mejora levemente. Entre los 64 videos de 6 a menos de 8 s se perdió un acierto neto, de 11 a 10. El problema mayor se concentra en la banda de 7–<8 s. El lector 376 todavía obtiene más cifras acertadas en el conjunto, aunque se equivoca más de lado. Es importante conservarlo como comparación. [Resultados por grupo](Resultados448.json) · [Criterios](Plan.md) · [Decisión fijada](Decision448.md)

## La percepción humana y el fenómeno físico

* **444.** El [banco](Banco444.md) separa el cambio del pulpejo del distractor artificial. En 448, añadir el vecino hizo perder dos aciertos y ganar otros dos en las mismas escenas. Generó dos falsas alarmas y retiró otra. Un acierto agregado idéntico puede ocultar decisiones distintas. Este cambio por sí solo no demuestra qué dedo siguió el modelo.
* **445.** [71 cortes](Umbrales445.md) entre 60 y 95 %. Al 88,5 % se reclasifican 23 de 64 trayectorias parciales y al 77,5 % se reclasifican 53. Contamos cada mano una vez. No hay evidencia para redefinir el T90 a partir de las respuestas de un solo observador.
* **446.** [Modelo de final aparente](Percepcion446.md) con contraste normalizado, tasa de cambio y acuerdo entre regiones. En los 128 videos con detención parcial propuso un final en 57. En los 128 sin blanqueamiento no lo hizo en ninguno. Las [estimaciones](Resultados446.json) se mantienen fuera del reloj de decisión. Se necesita medir la relación de este modelo con observaciones humanas nuevas.
* **447.** [Prueba personal](Piloto447.html) con registro de segundos o cronómetro visible. El CSV conserva las marcas inicial y final, la cifra corregida y las dudas. Descargar antes de cerrar la pestaña. Los resultados de la ronda automática sirven para probar la interfaz. No hay respuestas humanas nuevas de 447. [Guía tras completar el piloto](Guia447.md).
* **448.** [16 redes](nube/README.md) en cuatro GPU. En las 384 observaciones, el área bajo la curva ROC de llegada fue 0,907 con reloj directo, 0,916 al añadir estados T90, 0,934 con ocho niveles y 0,922 al añadir la pérdida entre pares. El mejor ordenamiento de las señales empleó varios niveles. La decisión previamente fijada combina las cuatro ramas y exige corroboración. El área ROC no mide la seguridad de una decisión puntual.

## La misma señal con dos compresiones

Al comparar 64 pares de llegada y detención de las manos con mayor compresión, 10 eran visualmente idénticos píxel a píxel hasta el T90. Al generar los videos con menos pérdida desde los mismos RGB, los 10 pares pasaron a ser distinguibles por píxeles. [Intervención de codificación](Codec444.md).

Se volvió a aplicar el mismo lector 448 en una prueba secundaria que incluyó las 32 manos asignadas inicialmente a CRF 28. Son 128 videos, sin mezclar estos resultados con el examen principal. Los controles de este contraste son todos parciales.

| Medida | Mayor compresión, CRF 28 | Menor compresión, CRF 18 |
|---|---:|---:|
| Cifras antes de 8 s | 13/48 | 28/48 |
| Aciertos antes de 8 s | 6/48 | 21/48 |
| Error absoluto medio | 0,759 s | 0,385 s |
| Aciertos de 6 a menos de 8 s | 3/32 | 15/32 |
| Error de las cifras de 6 a menos de 8 s | 0,879 s | 0,293 s |
| Falsas alarmas | 2/64 | 1/64 |
| Errores de lado | 0 | 3 |

El aumento de aciertos de 6 a menos de 8 s fue de 12, con intervalo percentil de +4 a +20 al remuestrear las 16 manos de esa franja. El error medio en las 11 cifras compartidas antes de 8 s pasó de 0,771 a 0,408 s. [Cálculo emparejado](Contraste448.json) · [Intervalos y casos de riesgo](Intervalos448.json).

**Riesgo observado.** Desaparecieron dos falsas alarmas y surgió otra. En la mano 31015015, con vecino artificial y detención al 88 %, el lector entregó 6,62 s. En dos manos con T90 de 8,33 y 8,40 s emitió tres cifras de 7,28 a 7,47 s. Esta intervención no satisface el criterio de cero alarmas nuevas por archivo. H.264 con dos niveles de calidad no representa toda la cadena de captura del iPhone. Comprimir menos un archivo ya deteriorado no recupera la información original.

## Próxima decisión

Probar fotogramas de captura directa y video guardado del mismo evento, con idéntico inicio y región seguida. Evaluar la discordancia de los relojes o degradación del contraste antes de emitir una cifra entre 7 y 8 s. Ensayar primero con manos nuevas y detenciones cercanas al 90 %. Queda pendiente el contraste con personas y con cámara física. Ninguno de estos resultados valida su uso clínico.
