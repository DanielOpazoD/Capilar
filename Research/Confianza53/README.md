# Capilar 53 · En qué reloj confiar y cuándo esperar

**En el examen principal se obtuvieron 29 aciertos más, 21 mediciones válidas más y los mismos cinco falsos positivos.** La mejora se concentró entre 2 y 8 segundos. Para cruces entre 8 y 10 segundos no hubo ningún acierto de 53 en los cuatro bancos. Se conserva como prototipo de investigación local, independiente de las aplicaciones de iPhone y macOS.

El reloj empieza en el primer movimiento estimado de retirada del operador y mide la recuperación óptica del 90 % en el pulpejo comprimido. En estos experimentos se conoce el instante de cruce programado por el simulador. **Válida** significa que se comunicó una cifra en un video con cruce y una vez ocurrido este. Una cifra válida aún puede tener mucho error. **Acierto** exige además error absoluto estrictamente menor de 0,50 s. Cualquier cifra sin cruce o emitida antes de él es un falso positivo. Una abstención deja el tiempo sin determinar.

## Examen principal

Se compararon ambas versiones sobre 2.880 videos nuevos de 240 manos simuladas. Hubo 1.920 secuencias con cruce y 960 controles. Cada mano aportó 12 tomas, con desplazamiento de la presión, cambios de luz, guantes, dedos vecinos, pausas y movimiento de cámara.

| Medida | Capilar 52 | Capilar 53 |
|---|---:|---:|
| Videos con cifra entre todos | 401/2.880 (13,9 %) | 422/2.880 (14,7 %) |
| Cobertura válida entre los cruces | 396/1.920 (20,6 %) | 417/1.920 (21,7 %) |
| Aciertos entre todos los cruces | 244/1.920 (12,7 %) | 273/1.920 (14,2 %) |
| Aciertos entre las cifras válidas | 61,6 % | 65,5 % |
| Error absoluto medio en las válidas | 0,540 s | 0,506 s |
| Error medio absoluto en las 395 válidas comunes | 0,541 s | 0,515 s |
| Errores de 3 s o más | 1 | 1 |
| Falsos positivos en controles | 5/960 (0,52 %) | 5/960 (0,52 %) |
| Cifras prematuras en secuencias con cruce | 0 | 0 |
| Mediana de demora después del T90 verdadero | 4,02 s | 4,02 s |
| Válidas con menos de 5 s de demora | 278 | 293 |
| Aciertos con menos de 5 s de demora | 184 | 200 |

Se ganaron 22 válidas y se perdió una. Se ganaron 41 aciertos y se perdieron 12. Los cinco falsos fueron los mismos videos y todos correspondieron a recuperaciones incompletas. Con 5.000 remuestreos de manos completas, los intervalos percentiles al 95 % de la diferencia fueron de +12 a +32 válidas, de +15 a +43 aciertos y de +5 a +27 aciertos con menos de 5 s de demora. La diferencia de error medio fue de −0,057 a −0,011 s por selección y de −0,049 a −0,005 s en los casos comunes. Estos intervalos solo cuantifican variación entre las manos simuladas de este examen.

## Qué aportó cada parte

| Cambio acumulado | Válidas | Aciertos | Error medio absoluto | Falsos |
|---|---:|---:|---:|---:|
| Lector 52 | 396 | 244 | 0,540 s | 5 |
| Cambiar solo el cálculo de segundos | 396 | 254 | 0,523 s | 5 |
| Decidir si esperar y respetar la primera emisión | 395 | 256 | 0,515 s | 5 |
| Admitir casos adicionales con evidencia concordante | 417 | 273 | 0,506 s | 5 |

**La espera depende del motivo.** En las 81 secuencias aplazadas, la propuesta inicial habría acertado en 34. Tras esperar se acertó en 40. Se recuperaron 13 aciertos y se perdieron 7. Ante una comprobación débil del reposo se recuperaron 8 y se perdió 1. Ante una posible pausa se recuperaron 4 y se perdieron 5. Por desacuerdo entre relojes se ganó y perdió uno. El mecanismo nuevo adelantó ocho decisiones a una visita intermedia y acertó en cinco. En este examen el valor aprendido de esperar influyó en el momento de cerrar y no generó nuevas solicitudes iniciales. Dos de los cinco falsos surgieron tras esperar.

**El mejor reloj depende del objetivo.** Entre las 373 válidas de 53 con mapa y reloj comparable, a la misma hora de observación, la combinación obtuvo el menor error medio, 0,486 s. El reloj de fase solo alcanzó 0,496 s y logró más aciertos dentro de medio segundo, 256 frente a 252. En los 63 casos con reanudación y mapa, fase sola acertó 40 y la combinación 36. En las 310 recuperaciones continuas ambas acertaron 216, con menor error de la combinación. Son comparaciones retrospectivas. La forma verdadera solo está disponible al evaluar.

**La confianza sí separó grupos.** Al agrupar por el mayor apoyo aprendido entre los nueve relojes iniciales, se acertó en 115/135 (85,2 %) con puntuación de al menos 0,70, en 80/122 (65,6 %) entre 0,50 y 0,70 y en 57/116 (49,1 %) por debajo de 0,50. Estos grupos ya habían pasado la selección de 53. No debe interpretarse la puntuación como probabilidad clínica individual. En 339 de 373 había al menos un reloj dentro de medio segundo. La diferencia con 252 aciertos de la mezcla indica margen para elegir mejor, pero el mejor reloj retrospectivo se conoce solo con la respuesta verdadera.

## Dónde falla

| T90 simulado del examen | Cruces | Válidas 52 → 53 | Aciertos 52 → 53 |
|---|---:|---:|---:|
| Menos de 2 s | 244 | 52 → 53 | 44 → 44 |
| 2 a menos de 3 s | 272 | 99 → 103 | 72 → 77 |
| 3 a menos de 4 s | 272 | 82 → 84 | 45 → 53 |
| 4 a menos de 5 s | 320 | 64 → 72 | 36 → 44 |
| 5 a menos de 6 s | 336 | 66 → 70 | 34 → 40 |
| 6 a menos de 8 s | 376 | 31 → 33 | 13 → 15 |
| 8 a 10 s | 100 | 2 → 2 | 0 → 0 |

En las reanudaciones, el error medio pasó de 0,869 a 0,727 s y los aciertos de 27 a 36 entre 480 cruces. Con guante se pasó de 123 a 130 aciertos y se conservaron tres falsos. Sin guante se pasó de 121 a 143 aciertos y se conservaron dos falsos.

De los 1.503 cruces sin cifra, 396 quedaron fuera por el registro geométrico, 325 por falta de instante para leer, 284 por una comprobación anterior y 202 por inestabilidad de la huella. La selección de reloj solo interviene si el lector obtiene una trayectoria utilizable. De 422 cifras emitidas, 376 permitían auditar el centro óptico. El centro estuvo en el dedo correcto en todas las muestras evaluadas de esas 376. En un video, puntos periféricos alcanzaron un dedo vecino. Las 46 respuestas heredadas restantes carecen de esta comprobación.

## Pruebas de transferencia y de estrés

| Banco | Casos con cruce | Válidas 52 → 53 | Aciertos 52 → 53 | Falsos 52 → 53 | Error medio 52 → 53 |
|---|---:|---:|---:|---:|---:|
| Pausas variables y lentos, 480 videos | 360 | 57 → 61 | 35 → 37 | 0 → 0 | 0,525 → 0,546 s |
| Reanudación al límite, 256 videos | 18 | 0 → 0 | 0 → 0 | 0 → 0 | Sin cifras |
| Mesetas cercanas y actividad sin cierre, 2.400 videos | 480 | 20 → 18 | 11 → 10 | 13 → 11 | 0,583 → 0,544 s |
| Réplica técnica posterior, 432 videos | 288 | 71 → 76 | 46 → 50 | 2 → 2 | 0,562 → 0,533 s |

Ningún banco tuvo un falso nuevo por identidad de video. En transferencia, la ampliación empeoró el error medio de la selección. Entre las 57 válidas comunes bajó de 0,525 a 0,518 s. En las mesetas se sacrificaron dos válidas y se evitaron dos falsos. En el conjunto al límite la abstención fue total. La ausencia de falsos en ese banco aporta poca información sobre la discriminación.

Entre los cuatro bancos anteriores a la réplica, 264 videos alcanzaron el T90 entre 8 y 10 s. Solo cinco dieron una cifra con 53 y ninguna quedó a menos de 0,50 s. Capilar 52 acertó uno. La comprobación anterior bloqueó 90 casos, el registro geométrico 64, la falta de fecha 42 y la huella inestable 34. El siguiente paso con mayor fundamento es estudiar cómo recuperar evidencia óptica fiable antes de escoger reloj, con una prueba independiente de lentos y detenciones. Mantener la abstención cuando las imágenes no resuelven la diferencia.

## Auditoría y límites

- Se respetó el sello de los pesos y umbrales. El primer examen encontró dos cifras que cambiaban al continuar grabando. En la versión cerrada inicial hubo 271 aciertos y 0,509 s de error medio en el examen principal. La corrección de orden conserva la primera cifra. Las dos lecturas que cambiaron resultaron aciertos. Se informan los datos [originales](datos/Original.json) y [corregidos](datos/Resultados.json) por separado. La réplica técnica se hizo con otras 36 manos. En ella no se presentó espontáneamente una colisión entre lectores. Al inyectar una segunda propuesta en 36 casos, la corrección mantuvo las 18 primeras emisiones y conservó la propuesta posterior en 18 casos sin cifra previa. Ver [prueba de orden](datos/Colisiones.json).
- En los cuatro bancos se reprodujeron 512 emisiones y 524 decisiones intermedias de esperar mediante recortes físicos. En 527 pares con imágenes iniciales idénticas y duración suficiente se obtuvo la misma decisión en ambos prefijos. En 69 pares las imágenes siguieron iguales hasta el límite completo.
- Hubo 153 videos con una petición de espera. Al congelar todos los cuadros posteriores, ambos lectores se abstuvieron en todos. Al añadir ruido y un brillo local móvil, 52 entregó 116 cifras y 53 ninguna. En 105 de los 153 casos el cruce ya había ocurrido antes de congelar la imagen. Es una prueba de dependencia del material posterior. No corresponde contar esas 116 cifras como falsos positivos. Con los videos originales, 53 respondió en 90 de esos 153 casos y acertó en 47.
- El límite de diez segundos es una decisión de diseño del laboratorio. Los resultados provienen de videos simulados. No hay validación clínica, prueba de superioridad sobre observadores humanos ni integración de este modelo en iPhone.

En 48 MP4 simulados con los modelos cargados en el Mac, la mediana de cálculo pasó de 0,785 s a 0,793 s. El percentil 90 pasó de 1,063 s a 1,106 s. Las tomas duraron una mediana de 14,63 s y tuvieron entre 108 y 180 píxeles de ancho. Se alternó el orden de ambos lectores y se excluyeron el arranque y la repetición del lanzador. La cifra no estima el coste en un iPhone. Ver [coste local](datos/coste.json).

Consultar [método y reproducción](Metodo.md), [decisión previa al examen](Decision.md), [confianza y espera](datos/Relojes.json), [centro óptico](datos/Centro.json), [gemelos](datos/Gemelos.json), [placebos](datos/Placebos.json) y [réplica](datos/Replica.json).
