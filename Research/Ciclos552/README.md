# Capilar 552–556 · Cómo reconocer el final de cada recuperación

[Abrir el visor de pares](Capilar556.html) · [Método](Metodo556.md) · [Plan previo](Plan.md) · [Ejecución](Ejecucion556.md) · [CSV principal](Tomas556.csv) · [CSV del corte fijo](Replica556.csv)

**Decisión. Mantener 544 como base experimental.** 556 acertó en más videos cortos de la primera serie. Empató en la réplica y añadió un falso positivo en una prueba posterior. La variante 556R eliminó ese error adicional, pero su ventaja de cobertura tampoco se reprodujo en las 64 manos nuevas. El lector largo no confirmó ningún relleno de 6 a 8 s. No se actualizó la aplicación del iPhone. Estos son resultados de simulación, sin validación clínica.

## ¿Una meseta individual indica el final?

Se puede estimar un color final distinto para cada zona, pero el hecho de que ese color deje de cambiar no permite por sí solo saber si el tejido alcanzó el 90 % programado. En el primer par del [visor](Capilar556.html) ambas recuperaciones coinciden durante 3,60 s. Una continúa y alcanza el T90 a los 4,97 s. La otra queda en el 82,4 %. El visor permite ocultar y revelar la cola, ver la zona comprimida y el centro que siguió el lector, y comparar nueve zonas de color.

A los 8 s la prueba estricta de meseta resultó positiva en **15 de los 438 cruces visibles y en seis controles**. Por separado, el índice neuronal de estabilidad superó 0,8 en 305 cruces y 309 detenciones. Reconocer estabilidad y reconocer recuperación suficiente son problemas distintos. Estas detenciones son controles construidos para poner a prueba la interpretación. Su frecuencia y su forma no son estimaciones poblacionales. Se mantuvo el T90 y no se fijó un nuevo corte en 88 %, 89 % ni otro porcentaje.

## Examen principal con la política congelada

Se generaron 152 manos sintéticas con 3 evoluciones y 3 codificaciones cada una. De 1.368 archivos, 222 contienen un T90 antes del corte de 1,7 a 2,2 s, 234 aún no lo alcanzan y 912 son controles. La cobertura útil divide los aciertos por los cruces ya visibles. Un acierto exige tejido correcto y error absoluto estrictamente menor de 0,5 s. El error absoluto medio se calcula en las cifras emitidas con cruce visible. Los videos sin cifra permanecen en el denominador de cobertura.

| Lector | Aciertos / visibles | Cobertura útil | Error medio | Cifras en controles | Anticipaciones |
|---|---:|---:|---:|---:|---:|
| 544 | 6 / 222 | 2,70 % | 0,182 s | 0 / 912 | 0 / 234 |
| 550 | 9 / 222 | 4,05 % | 0,201 s | 0 / 912 | 0 / 234 |
| 556 | 10 / 222 | 4,50 % | 0,156 s | 0 / 912 | 0 / 234 |

556 conservó las seis cifras de 544. Los cuatro aciertos adicionales provienen de tres manos de la primera serie, que pasó de 5 a 9 sobre 111. La réplica quedó en 1 de 102 con los dos lectores. El panel de pausas quedó en 0 de 9 y el de lentos no tenía cruces visibles al corte corto. El aumento global fue de 1,80 puntos porcentuales, con intervalo de remuestreo por manos del 95 % entre 0 y 4,27 puntos. La cobertura aumentó en la primera serie y faltó la mejora exigida en la réplica. [Resultados](Resultados556.json) · [Decisión congelada](Ajuste556.json)

Las diez cifras corresponden a ocho manos. Ocho fueron RGB, dos H.264 CRF18 y ninguna CRF28. Hubo cinco aciertos con guante y cinco sin guante. De los 212 cruces que se dejaron sin cifra, 27 fallaron el soporte conjunto, 77 no reunieron los requisitos temporales y 108 quedaron bajo el corte final de confianza. Esto no permite atribuir todas las abstenciones al seguimiento del dedo.

Cero cifras falsas en 912 archivos no implica riesgo cero. Hay 152 manos y varias codificaciones de una misma situación. Si las manos fueran independientes y comparables, el límite superior unilateral del 95 % para al menos un fallo por mano en este examen sería del 1,95 %. Este cálculo no estima el riesgo en personas.

## Qué ocurre al seguir grabando

El lector extendido se examinó solo, sin importar las cifras de la lectura corta. El corte de 8 s no permite al lector mirar el desenlace de 9 a 10 s.

| Corte | Cruces visibles | Candidatos tras filtros iniciales | Candidatos correctos al mirar la referencia | Cifras finales |
|---|---:|---:|---:|---:|
| 4 s | 333 | 195 | 150 | 0 |
| 6 s | 381 | 200 | 145 | 0 |
| 8 s | 438 | 195 | 143 | 0 |

A los 8 s también pasaron los filtros iniciales 56 controles. La mayor confianza de un candidato con cruce fue 0,889 y la de un control fue 0,885. Ambas quedaron bajo el umbral congelado de 0,909. Saber después cuáles eran los 143 candidatos correctos no equivale a poder seleccionarlos automáticamente. Entre los 438 cruces había 57 de 6 a 8 s. Ninguno tuvo cifra final. Los ceros en falsos positivos de esta rama reflejan abstención completa.

Al introducir cambios de luz local, deriva en la referencia, un destello transitorio o congelación del color en los canales CRF18 se obtuvo una única cifra correcta y ningún falso positivo en 3.648 lecturas de estrés a 4 y 8 s. Son transformaciones de las mismas señales. No se emitió una categoría de prolongación.

## Comprobación adicional y réplica de seguridad

La presentación de esta prueba se mantiene separada de la anterior. Se eligió una sola ventana de 2,0 s desde la retirada estimada. Se revisaron 96 manos históricas ajenas al desarrollo de esta ronda. El reloj de 556 pasó de 6 a 10 aciertos frente a 544 en esas manos, pero añadió una cifra en un control. Conservar la evidencia temprana si persistía hasta los 4 s retuvo también ese error. [Prueba de memoria](EnsayoMemoria.md) · [Balance](Balance556.json)

Los dos falsos positivos correspondían a detenciones al 89 % con iluminación inversa. En ambas bajó el índice de confianza al retirar la corrección de la falange. Se creó 556R para comprobar que cada lectura adicional conserva suficiente evidencia y cambia menos del 15 % bajo esa perturbación. Permanecen las cifras de 544, incluso la que ya era falsa. Esta prueba de sensibilidad no establece que la luz sea la única causa del fallo.

| Serie a 2 s | Cruces visibles | Aciertos 544 | Aciertos 556 | Aciertos 556R | FP de 544 / 556 / 556R |
|---|---:|---:|---:|---:|---:|
| Archivo de 96 manos | 213 | 6 | 10 | 7 | 1 / 2 / 1 |
| Relectura de las 152 manos | 212 | 7 | 13 | 12 | 0 / 0 / 0 |
| **64 manos nuevas** | **141** | **18** | **18** | **18** | **0 / 0 / 0** |
| Conjunto descriptivo | 566 | 31 | 41 | 37 | 1 / 2 / 1 |

En el conjunto de 312 manos, 556R pasó del 5,48 % al 6,54 % de cobertura útil frente a 544. Su error medio subió de 0,154 a 0,161 s. Las 38 cifras incluyen 37 aciertos y el mismo falso positivo de la base, entre 1.872 controles. No hubo anticipaciones en los 370 casos pendientes ni cifras sobre otro tejido según la referencia geométrica. La comparación incluye manos que motivaron el cambio y no constituye su validación independiente.

En la **réplica nueva** hubo 18 aciertos de 141 en nueve manos, error medio de 0,114 s y 0 de 384 controles con cifra en los tres lectores. En las 64 manos nuevas, 556R no aportó ningún acierto adicional. La prueba principal y esta prueba reutilizan manos. No deben sumarse sus denominadores. [Plan suplementario](Replica556.md) · [Resultados y casos de error](Replica556.json)

## Lo que sí aprendió la red

En cortes cortos, el error al anticipar el cambio de color a unos 0,4 s bajó de 0,251 a 0,156 unidades relativas frente a predecir que nada cambiaría. Para el nivel óptico de 9 a 10 s, el error en zonas de tomas con recuperación pendiente bajó de 1,196 a 0,726. Cuando el T90 ya había ocurrido, la media reciente fue mejor, con 0,370 frente a 0,627. Esa separación usa el desenlace conocido después de medir.

Se probó una combinación automática ponderada por la evidencia de cruce en las 64 manos nuevas. Sobre las recuperaciones, el error óptico fue 0,548 frente a 0,639 de la red sola y 0,542 de la media reciente. La diferencia frente a esta última tiene un intervalo por manos del 95 % entre −0,153 y +0,204. No se sustituyó la referencia del lector. [Hipótesis](Contraste556.md) · [Comparación independiente](Contraste556.json)

El siguiente ensayo de mayor valor es medir el mismo tejido con cambios de iluminación conocidos y una referencia óptica independiente, incluyendo video corto real con acuerdo sobre el inicio y el final. Los pares que comparten el comienzo sirven para probar cuándo esperar. Las capturas reales deben comprobar si esos casos se parecen a lo que graba el teléfono.
