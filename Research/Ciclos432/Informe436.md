# Primer examen de Capilar 436

**Decisión. Se descarta la promoción.** Se mantiene intacta la referencia experimental 376. Se comparó el candidato con 430 y con las referencias históricas usando las mismas tomas. Hay 48 manos nuevas simuladas, 20 archivos por mano. La evaluación incluye 384 recuperaciones, 384 detenciones y 192 controles sin evento. Las 192 recuperaciones lentas se reparten en 24 manos.

| Medida en el mismo banco | 376 | 430 | 436 |
|---|---:|---:|---:|
| Cifras de 6 a menos de 8 s | 42/192 | 39/192 | 38/192 |
| Aciertos en esas 192 tomas | 31 | 28 | 25 |
| Proporción de cifras lentas acertadas | 73,8 % | 71,8 % | 65,8 % |
| Error absoluto medio entre las cifras lentas | 0,412 s | 0,419 s | 0,418 s |
| Aciertos de 6 a menos de 7 s | 16/96 | 18/96 | 17/96 |
| Aciertos de 7 a menos de 8 s | 15/96 | 10/96 | 8/96 |
| Error medio de 7 a menos de 8 s | 0,367 s | 0,315 s | 0,286 s |
| Aciertos por debajo de 6 s | 23/96 | 26/96 | 27/96 |
| Prolongados bien identificados | 2/96 | 5/96 | 5/96 |
| Prolongados leídos como anteriores a 8 s | 15/96 | 5/96 | 5/96 |
| Falsos positivos en controles | 17/576 | 2/576 | 2/576 |
| Respuestas útiles globales | 56/384 | 59/384 | 57/384 |

Una cifra se considera acertada si queda a menos de 0,5 s de la referencia y del lado correcto de 8 s. Un prolongado bien clasificado suma una respuesta útil. Un control con respuesta y una declaración anterior al cruce cuentan como falsas alarmas. No hubo declaraciones prematuras en estos tres métodos. Las confusiones de lado se registran aparte.

**El error medio bajó ligeramente, pero la proporción de aciertos empeoró.** En las 38 cifras lentas comunes, el error medio fue 0,4203 s frente a 0,4181 s. Con 10.000 remuestreos por mano, serie y banda, el intervalo percentil del 95 % para la diferencia de error de 436 menos 430 fue de −0,047 a +0,043 s en esas cifras comunes. La variación de aciertos fue de −6 a 0 y la de cifras emitidas de −3 a 0. Las diferencias de falsas alarmas fueron siempre cero al comparar con 430 porque fallaron los mismos archivos. Esto no garantiza una tasa nula en nuevas manos.

## Por qué falló la selección

- En la mano 31008002 se retiró por compresión una cifra de 6,185 s frente a 6,567 s de referencia.
- En 31007019 la lectura cambió de 7,347 a 7,535 s con referencia de 7,033 s. El error terminó apenas por encima de medio segundo.
- En 31008011 el cambio de 7,258 a 7,193 s alejó la estimación de los 7,733 s de referencia.

De las 154 abstenciones lentas, 138 quedaron sin evidencia suficiente de cruce, 11 se atribuyeron al riesgo de pérdida, tres a incertidumbre de lado y dos a respaldo espacial insuficiente. Entre las 154, en 123 había algún reloj interno dentro del margen y en 31 fallaban los siete. De las 13 cifras erróneas, ocho tenían alguna alternativa acertada. Esta mirada retrospectiva usa el T90 verdadero y omite los controles. No es un lector ni una promesa de rendimiento. En 7 a menos de 8 s el mejor reloj elegido conociendo la referencia acertaría en 89 de 96. El lector completo acertó en ocho.

## Qué aportó cada ciclo

**432 · Predecir si la mediana de 430 acierta.** La puntuación de Brier, en la que menos es mejor, fue 0,0670 frente a 0,1023 con la proporción constante del banco y 0,2027 usando directamente el puntaje de evento de 430. El brazo de veinte resúmenes logró 0,0648. No hay evidencia aquí de que añadir toda la secuencia produzca una mejor calibración. En el intervalo del 60 al 80 % hubo solo 32 casos con 67,0 % previsto y 78,1 % observado. Ninguna previsión llegó al 80 %. La etiqueta corresponde a la mediana interna de 430, no a la precisión de las cifras seleccionadas por 436.

**433 · Extensión y pico.** De 384 parejas, la extensión persistente ordenó correctamente 219, empató 151 e invirtió 14. El pico ordenó 225, empató 11 e invirtió 148. El estimador espacial completo ordenó 340 y el puntaje de evento de 430 ordenó 362. Evitar inversiones a costa de muchos empates no equivale a identificar mejor el final. Los puntos no garantizan identidad anatómica.

**434 · Compresión.** En 13 de 192 parejas CRF 28 no se pudo distinguir ningún cuadro en los 15 que empiezan en el T90. En CRF 18 fueron cero. El modelo estimó una prevalencia agregada de 3,27 % frente al 3,39 % observado. Brier de 0,0290 frente a 0,0327 constante. Cuatro parejas fueron idénticas durante toda la película. La igualdad hasta el cruce y la igualdad en los 15 cuadros siguientes son criterios distintos. Retirar juntas las comprobaciones 433–434 produjo 41 cifras y 28 aciertos lentos, con dos falsos positivos. Es una comparación secundaria sin selección posterior.

**435 · Reloj.** En las 384 recuperaciones, el indicador de prolongación de 435 tuvo Brier 0,1514, frente a 0,1296 para 432. Al quitar 435 se obtuvieron 41 cifras lentas, 29 aciertos y error de 0,431 s. El reloj condicional aislado acertó 115 de 192 suponiendo de antemano que hubo recuperación antes de 8 s. Esa suposición le quita precisamente el problema de los controles.

**436 · Seguridad.** Los dos falsos positivos se conservaron frente a 430. La comparación por archivo con toda la historia encontró una alarma que 334R evitaba y un caso de lado equivocado que 376 evitaba. Ninguna mejora de promedio anula esos cambios. Entre 7,8 y 8,2 s hubo seis respuestas útiles y cuatro clasificaciones de lado incorrectas en 104 recuperaciones.

## Las dos falsas alarmas

Ambas correspondieron a curvas dobles en CRF 28 con guante. La coincidencia de esos factores en dos manos no identifica su causa.

| Identificador de control | Detención | Cifra de 436 | Puntaje de cruce de 432 en llegada / control |
|---|---:|---:|---:|
| 82236f6dfd992c437668dd16 | 89,9 % | 3,466 s | 0,961 / 0,922 |
| 239e91899506a5141d348b42 | 89 % | 6,464 s | 0,8975 / 0,8976 |

En el primer par, la imagen es idéntica hasta el T90 de la llegada. Después difieren nueve de los quince cuadros. Se aceptó el control y se omitió la llegada. En el segundo par difieren los quince cuadros y se aceptaron ambos desenlaces. Aquí existe información visual que el modelo no supo aprovechar. El análisis no demuestra que esa información proceda específicamente de la perfusión.

[Datos del diagnóstico](Limites436.json) · [Calibración](Auditoria436.json) · [Todas las métricas](Resultados436.json) · [Decisiones por video](Evaluacion436.csv)

## Testigo de iluminación

El cálculo espacial incluye la corrección de referencia externa de 392 y un contraste con la falange. Para comprobar la disponibilidad del testigo, se volvieron a extraer sus salidas de las 38 ventanas. En 32 de 192 tomas lentas no hubo apoyo utilizable en ninguna de las seis últimas ventanas. En 159 hubo apoyo en las seis y una tuvo apoyo parcial. Las dos falsas alarmas tenían apoyo en las seis. Que el algoritmo considere utilizable una referencia no garantiza que el tejido de control esté libre de presión o reciba exactamente la misma iluminación que el centro. Hace falta contrastarlo con observación real independiente.

[Disponibilidad por video](Testigo436.json)
