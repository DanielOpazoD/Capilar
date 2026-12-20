# Capilar 90–94 · Recuperación, luz y movimiento

**Decisión. Mantener el comparador experimental 85.** El 91 pasó su ronda pero la mejora no se reprodujo en la confirmación. El lector 92 abrió mediciones y también introdujo un falso en su ronda. Ninguna de estas variantes se incorpora a iPhone o macOS. Los resultados describen videos sintéticos. El modelo estima recuperación de color y no mide directamente flujo de sangre.

[Abrir el laboratorio interactivo](Panel.html) · [Método y reproducción](Metodo.md) · [Reglas fijadas antes del examen](Protocolo.md) · [Comparar los siete lectores por video](r95/Comun.csv)

## Qué se comprobó

Se generaron 4.512 videos de 480 manos simuladas. Se usaron 2.400 en las cinco rondas de desarrollo, 960 para confirmar al lector elegido y 384 para aislar la iluminación y el movimiento. Otros 768 sirvieron para ampliar el entrenamiento. Se excluyeron dos de estos últimos con etiquetas incompatibles y los mismos 411 fotogramas decodificados. El aprendizaje se apoyó también en los perfiles históricos 84–89. No se usaron pacientes, el video personal ni la reserva 2.1.5.

| Confirmación, mismas 96 manos | 82B | 85, comparador | 91, elegido antes de abrir los resultados |
|---|---:|---:|---:|
| Cifras válidas entre 384 cruces | 93 | 96 | 96 |
| Aciertos con error < 0,50 s | 78 | 81 | 81 |
| Error absoluto medio en cifras válidas | 0,271 s | 0,266 s | 0,269 s |
| Falsos entre 576 controles | 2 | 2 | 2 |
| Aciertos desde 6 s entre 128 cruces | 14 | 16 | 16 |

La cobertura de 91 fue del 25,0 % entre los cruces reales del simulador. Acertó el 84,4 % de las cifras válidas, equivalente al 21,1 % de todos los cruces. En lentos acertó sus 16 cifras, pero dejó sin cifra 112 de 128. Cambió 53 fechas sin convertir un fallo en acierto ni perder un acierto. El cambio de error medio fue +0,0028 s, con intervalo del 95 % por remuestreo de manos de −0,0049 a +0,0111 s. La diferencia es compatible con cero. Los dos falsos compartidos corresponden a una detención rápida y a una detención larga con cambio cromático aparente. [Auditoría completa](r95/Pares.json)

## Cinco decisiones consecutivas

Cada fila compara dos lectores sobre los mismos 480 videos del ciclo. Los conjuntos de filas distintas son independientes por mano. Los falsos nuevos se cuentan por video frente al anterior. Se revisan también frente a 85 y 82B. Pasar una ronda es una decisión de desarrollo.

| Ciclo | Qué se probó | Cifras válidas | Aciertos | Error medio en segundos | Falsos | Decisión |
|---|---|---:|---:|---:|---:|---|
| [90](r90/Hipotesis.md) | Contraste del tejido sin perturbación añadida | 53 → 53 | 46 → 47 | 0,293 → 0,268 | 1 → 1 | Descartado. El error lento subió de 0,495 a 0,562 s |
| [91](r91/Hipotesis.md) | Gradientes y corrección rápida | 60 → 60 | 48 → 48 | 0,338 → 0,330 | 2 → 2 | Pasa en conjunto, sin repetirse en ambos brazos |
| [92](r92/Hipotesis.md) | Preferencia por el cruce frente a la detención | 45 → 48 | 33 → 35 | 0,290 → 0,297 | 2 → 3 | Descartado. Un falso nuevo |
| [93](r93/Hipotesis.md) | Separar estado e intervención | 55 → 55 | 45 → 45 | 0,336 → 0,336 | 2 → 2 | Empate. Se conserva el 91 |
| [94](r94/Hipotesis.md) | Incertidumbre y corrección limitada | 51 → 51 | 42 → 42 | 0,288 → 0,295 | 1 → 1 | Descartado. Mayor error |

Al comparar después todas las versiones en la confirmación, 92 obtuvo 107 cifras válidas, 88 aciertos y dos falsos. Su error fue de 0,290 s. Ese hallazgo merece investigación. No cambia su descarte por un falso nuevo en la ronda 92. Cambiar de ganador a la vista del examen invalidaría su carácter confirmatorio.

## Qué hace perder la señal

En el [reto factorial](r95/Reto.csv) cada una de las mismas 48 manos aporta una recuperación y una detención, repetidas en cuatro condiciones. Cada fila incluye 48 positivos y 48 controles. No se detectó ningún falso en estos 192 controles ni con 85 ni con 91.

| Intervención añadida | Válidas 85 y 91 | Aciertos 85 → 91 | Error medio 85 → 91 |
|---|---:|---:|---:|
| Ninguna | 14 | 12 → 12 | 0,346 → 0,351 s |
| Luz móvil | 5 | 5 → 5 | 0,230 → 0,243 s |
| Movimiento | 14 | 12 → 13 | 0,225 → 0,215 s |
| Ambos | 4 | 3 → 3 | 0,190 → 0,208 s |

La luz móvil eliminó 9 de 14 cifras con la mano quieta y 10 de 14 con la mano en movimiento. Ninguna pérdida coincidió con falta de perfil de entrada. El lector aún obtenía los colores y después se abstenía. El movimiento por sí solo mantuvo 14, pero perdió cuatro manos y ganó otras cuatro. Solo tres manos obtuvieron cifra en las cuatro condiciones y solo dos acertaron siempre. Esto impide interpretar el menor error de las filas con luz como una ventaja. Cambia el conjunto que recibe una cifra. [Transiciones por condición](r95/Cambios.json)

## Qué aprendieron las redes antes de decidir

- En comparaciones emparejadas sobre las mismas películas de confirmación, la red 93 asignó mayor voto al cruce que a la falsa recuperación cromática en 82 de 96 pares frente a 65 de 96 en la 90. En los destellos pasó de 80 a 89 pares correctos. Las redes difieren en más de un aspecto. Ordenar correctamente dos videos no demuestra que la red sepa aceptar uno aislado. [Datos de separación](r95/Orden.csv)
- En la [comparación de familias dentro de 93](r95/Ablacion.json), entrenar para conservar el estado redujo la variación media del déficit estimado bajo luz de 0,031 a 0,027 y bajo movimiento de 0,035 a 0,031. Aun así la fecha interna del reloj varió de media 0,427 s con luz y 0,760 s con movimiento. El margen medio de votos entre recuperación y detención cayó de 0,564 a 0,554. Son familias con semillas distintas y un generador compartido.
- En el [reloj interno de 94](r95/Incertidumbre.json), los 63 casos con error previsto inferior a 0,25 s tuvieron error medio de 0,231 s. Los 112 con previsión desde 0,75 s tuvieron error de 1,358 s frente a 1,007 s previsto. La señal de duda ordena la dificultad pero es optimista en los casos difíciles. Se evaluaron aquí todas las recuperaciones, incluso aquellas en las que la regla final se abstuvo.

## Próximo experimento

En las [19 pérdidas emparejadas por luz](r95/Perdidas.json), la etapa 82B se quedó por debajo de su margen en 18 y falló el requisito de pico en una. La etapa 85 no recuperó diez por margen y nueve por desacuerdo o evidencia rival. Las 19 comparaciones incluyen repeticiones de la misma mano. La pérdida se concentra en la decisión posterior a obtener el perfil.

Comparar el mismo tejido antes y después de retirar la iluminación estimada, con una referencia independiente de la falange y conservación local de textura. Hacerlo sobre nuevos contrafactuales donde también se altere el color en positivos. Exigir recuperación de cifras sin nuevos falsos por identidad y mantener separado el error del inicio y del final. Antes de trasladar una mejora a la app, repetir con grabaciones reales independientes y un método de referencia acordado.

## Ejecución

Se realizaron cinco consultas a Gemini Neon con esfuerzo xhigh y se entrenaron 60 redes en 30 tareas de Google Cloud con GPU NVIDIA L4, hasta seis simultáneas. Total de 180.000 pasos y 17.280.000 presentaciones con repeticiones. El cálculo de esta serie se estima en USD 1,35 incluidas compilación y esperas, con USD 10,64 estimados acumulados desde la ronda 77. No incluye impuestos, almacenamiento ni transferencia y no acredita factura ni saldo de créditos. Se verificó la retirada de recursos temporales y la restauración de los servicios y permisos. [Registro de nube](Nube.json)


## Lectura de un video individual

La [primera relectura](r95/Relectura.json) cambió una admisión entre 118 videos, que incluyen todas las emisiones de 82B, 85 y 91, además de una muestra de abstenciones. El [diagnóstico](r95/Concordancia.json) reprodujo el cambio en 82B con los mismos datos de imagen. Al procesar un único perfil, una variación numérica cambió el voto de un clasificador y provocó una abstención. Al procesar dos copias del mismo perfil se reprodujo la decisión del lote. El lector experimental ahora fuerza esa ruta de inferencia en 82B sin recurrir a otro video. La [repetición posterior](r95/RelecturaEstable.json) obtuvo las mismas 118 decisiones y la diferencia máxima de tiempo entre las cifras comparadas fue de 0,0154 s redondeando hacia arriba. El examen original permanece sin cambios. El lector individual usa 85 por defecto. Para investigar 91 se debe seleccionarlo explícitamente.
