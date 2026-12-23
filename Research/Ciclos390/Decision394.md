# Decisión fijada para 394

Se mantiene el protocolo de [390](Plan.md). La combinación principal incluye las 16 redes. La puntuación del reloj ordinal y la reconstrucción de la fase final provienen de las mismas observaciones. Su acuerdo indica consistencia interna y no dos mediciones independientes. La combinación de todos los brazos y la temperatura se mantienen aun si un brazo individual rinde mejor en la prueba nueva.

## Qué descartamos en el desarrollo

Ensayamos cinco formas de recuperación por 38 tiempos hipotéticos, cuatro suelos de déficit y tres derivas de iluminación. Son 2.280 alternativas ópticas y temporales por perfil, incluidas curvas de Hill, exponenciales y recuperaciones de dos velocidades. Cada curva sin detención pasa por el 10 % de déficit en el tiempo propuesto. Los demás suelos son 10,1 %, 11 % y 12 %. Se integra sobre las distintas derivas y se reduce el peso de las observaciones temporales correlacionadas. Los pesos relativos sirven para comparar hipótesis. El 50 % de masa inicial a detenciones y la escala de incertidumbre son supuestos del experimento. No representan la distribución de pacientes.

En la primera exploración, mezclar la distribución del ajuste con la red y filtrar casos dudosos redujo los aciertos de 256 a 203 frente al mismo sistema con la red sola en el tramo de 6 a menos de 8 s. Para 394 se retiene la reconstrucción como posible veto ante una detención plausible. Queda descartada para desplazar el reloj. En la decisión definitiva, retirar solo ese veto dejó iguales los aciertos y las cifras del tramo prioritario en desarrollo. Se guardan los dos resultados del examen para comprobar si filtra alguna alarma.

Probamos distintas exigencias de calidad, probabilidad de cruce, categoría de 8 s y combinación de tiempos. Permitir rescates con cualquier reloj inferior a 8 s en el lector previo añadido aumentó de 34 a 37 las cifras lentas de la última serie de desarrollo sin aportar ningún acierto y subió el error de 0,425 a 0,602 s. Para ambos tipos de rescate exigimos un reloj nuevo de 5 a menos de 8 s. Ese margen de 1 s permite equivocarse respecto al inicio del intervalo de interés. No se recortan las predicciones hacia el intervalo objetivo.

## Política fijada

- En lecturas coincidentes de 376 y 388 se revisan el respaldo del cruce, la evidencia de final y el lado de 8 s. En las cifras potencialmente lentas se pondera al 85 % la mediana de la red condicionada a cruce antes de 8 s y al 15 % el reloj de 376. Las mediciones anteriores conservan su marca previa de comprobación como criterio conservador de auditoría. El cálculo efectivo es retrospectivo y necesita la observación completa.
- Si 376 se abstiene, 388 puede respaldar una cifra nueva cuando la red y la reconstrucción concuerdan. Si falta ese respaldo se exige una puntuación de cruce de al menos 0,92, confirmación temporal de al menos 0,80, masa desde 8 s inferior a 0,15, déficit final inferior al 10 % y comprobaciones independientes del seguimiento. Las categorías prolongadas solo pueden conservarse de los lectores anteriores. El detalle de todos los límites queda en [politica394.py](politica394.py).
- El brazo sinFisica retira el veto por reconstrucción de esta ronda. Comparte los filtros físicos históricos. Las claves normal, doble, pares y ambos identifican los cuatro grupos descritos en [393](nube/README.md).

## Desarrollo abierto

| Universo de 6 a menos de 8 s | Modelo | Cifras | Aciertos | Error medio | Falsas alarmas en el universo completo |
|---|---|---:|---:|---:|---:|
| Todos | 376 | 340 | 216 | 0,467 s | 91 |
| Todos | 388 | 366 | 252 | 0,427 s | 60 |
| Todos | 394 | 382 | 283 | 0,384 s | 24 |
| Últimos 840 | 376 | 34 | 21 | 0,543 s | 8 |
| Últimos 840 | 388 | 37 | 20 | 0,637 s | 6 |
| Últimos 840 | 394 | 34 | 25 | 0,425 s | 2 |

Son datos reutilizados para el diseño. En esos 840 se seleccionó época, se calibraron temperaturas y se exploraron reglas. En la mitad de calibración el error cambió de 0,361 a 0,374 s frente a 376. Ninguna de estas cifras constituye el resultado independiente. Ver [Desarrollo394.json](Desarrollo394.json).
