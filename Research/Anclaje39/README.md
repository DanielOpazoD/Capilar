# Capilar 39 · Estabilidad al prolongar un video del pulpejo

Estos son lectores de laboratorio para macOS. La aplicación distribuida y el proyecto de iPhone conservan su motor. Las cifras de investigación provienen de MP4 sintetizados. No hay validación clínica ni comparación nueva con observadores humanos.

## Qué se mide y qué se conserva

El origen del T90 es el primer movimiento estimado de retirada del dedo del operador. Su final es el 90 % de la recuperación del color del pulpejo presionado. El primer cuadro blanco visible puede aparecer después del origen. El tiempo de compresión no se suma al T90. El color anterior a la presión sirve como comprobación de compatibilidad. Las fórmulas de tiempo no sustituyen la meseta por ese valor.

Se distinguen tres momentos. La retirada establece el origen. Al sumarle el T90 se obtiene el instante estimado de cruce dentro del archivo. La confirmación puede llegar varios segundos después. Solo entonces se entrega la cifra. T99 es una referencia del simulador para estudiar cuánto ocurre cuando el color ya está cerca del reposo. El lector nunca recibe el T90 ni el T99 verdaderos.

Capilar 38 volvía a localizar el dedo y ajustaba los relojes a la ventana disponible. En 39 se examinan tramos cerrados a 7, 9, …, 39 s desde el inicio del archivo, con una revisión intermedia a un segundo cuando la señal lo justifica. En cada tramo se repite el seguimiento sin usar imágenes posteriores. Para considerar dos observaciones del mismo episodio se comparan el contacto, el radio aparente y la retirada. Se admiten como máximo 4 s entre observaciones y 0,12 s de diferencia en la retirada. Es una prueba geométrica de continuidad y puede confundir dedos.

Al primer resultado que supera la confirmación se fijan juntos el contacto, el comienzo de la retirada, el T90 y la banda de dispersión. Reabrir una grabación más larga reproduce la misma sucesión de decisiones sin guardar identificadores. Se presupone que los cuadros anteriores y sus tiempos se conservan, que el video tiene marcas válidas y que contiene una maniobra. El límite de lectura sigue en 40 s. El lector local aún decodifica el archivo y repite el registro en cada revisión. Falta evaluar el costo y la transferencia a iPhone.

## Cómo se hizo la comparación

Cada prueba enfrenta una regla fijada de antemano con **38 con confirmación**, el lector de referencia del Mac. Los grupos de simulación cambian entre pruebas. Se incluyen guantes, varios dedos, formas mixtas, distintos ritmos, cambios de luz, brillos, ruido y estancamientos. En cada corte se volvió a localizar y seguir el pulpejo desde los cuadros del MP4. No se usó la reserva 2.1.5, el video personal ni material clínico.

- [39](Plan.md) entrenó dos regresores y un clasificador de riesgo con 6.945 vistas de 980 videos de formación. El clasificador solo puede vetar. Se compararon variantes en desarrollo y se fijaron una regla principal y otra estricta. El examen incluyó 960 videos de 360 familias.
- [39B](PlanB.md) comprimió la señal a 0,68 y 0,56 de su duración y devolvió los tiempos a segundos. Se investigó además una regresión robusta con 1.608 vistas de 533 familias de formación. Se eligió el reloj de dos velocidades en desarrollo. Se evaluó en otros 580 videos de 220 familias.
- [39C](PlanC.md) añadió comprobaciones de concordancia con 38, con otra vista del mismo sitio o entre escalas. Se evaluó en otros 640 videos de 240 familias, incluidos 80 estancamientos. Dos algoritmos aplicados a los mismos píxeles pueden compartir sesgos.

Las pruebas B y C nacieron después de analizar los errores de las pruebas precedentes. Se seleccionaron con datos de desarrollo y recibieron familias nuevas. Los tres exámenes usan el mismo simulador. No se pueden sumar sus aciertos como si se tratase de un único modelo. Las huellas de código, pesos y datos permiten distinguir los resultados originales de una ejecución posterior.

## Resultados

Las flechas van del lector 38 con confirmación al candidato indicado. Un acierto tiene error absoluto estrictamente menor de 0,50 s. La cobertura por corte es la proporción de cortes disponibles con cifra. La precisión condicional divide los aciertos por las cifras. El error medio absoluto solo incluye mediciones. Se muestran además los videos distintos con alguna cifra para hacer visible el efecto de repetir la misma respuesta.

**Se conserva el lector de referencia.** En 39C, tras el T99, se obtuvo al menos una cifra en 40 de 142 videos elegibles frente a 19 con 38. Ambos acertaron en al menos un corte de 10 videos. Los 30 aciertos frente a 20 por corte reflejan, en parte, la repetición de la misma cifra. En los 34 cortes medidos por ambos, el error medio empeoró en 0,258 s. Tras el T90, los aciertos bajaron de 8 a 5 en 480 cortes. En el grupo de más de 16 y hasta 18 s, 39C acertó solo 1 de 7 cifras tempranas. El único falso positivo de 39C fue compartido por 38. Se detectó correctamente la retirada, pero se fijó un T90 de 10,50 s en un caso de 16,61 s.

### Rellenos de más de 10 y hasta 18 s

Se corta cada grabación 1, 3 y 4,5 s después de cada referencia. El objetivo medido sigue siendo el T90 en ambas filas.

| Prueba | Tras | Cortes | Cifras | Cobertura | Aciertos | Precisión | Error medio | Videos con cifra |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 39 | T90 | 720 | 65 → 47 | 9,0 % → 6,5 % | 20 → 9 | 30,8 % → 19,1 % | 1,380 s → 1,841 s | 45 → 25 de 240 |
| 39 | T99 | 554 | 94 → 137 | 17,0 % → 24,7 % | 40 → 43 | 42,6 % → 31,4 % | 0,783 s → 1,143 s | 49 → 48 de 199 |
| 39B | T90 | 480 | 41 → 19 | 8,5 % → 4,0 % | 8 → 8 | 19,5 % → 42,1 % | 1,539 s → 1,319 s | 25 → 13 de 160 |
| 39B | T99 | 383 | 63 → 71 | 16,4 % → 18,5 % | 11 → 35 | 17,5 % → 49,3 % | 1,168 s → 0,871 s | 28 → 24 de 135 |
| 39C | T90 | 480 | 30 → 34 | 6,25 % → 7,08 % | 8 → 5 | 26,7 % → 14,7 % | 1,543 s → 1,511 s | 21 → 23 de 160 |
| 39C | T99 | 399 | 39 → 109 | 9,8 % → 27,3 % | 20 → 30 | 51,3 % → 27,5 % | 0,837 s → 1,130 s | 19 → 40 de 142 |

Al comparar solo los mismos cortes medidos por ambos se reduce el efecto de seleccionar casos distintos. La diferencia de aciertos usa todos los cortes disponibles. Los intervalos del 95 % se obtuvieron remuestreando familias completas.

| Prueba | Tras | Comunes | Error en comunes | Aciertos adicionales por 100 cortes (IC 95 %) | Fuera de 40 s |
|---|---|---:|---:|---:|---:|
| 39 | T90 | 19 | 1,564 s → 1,575 s | -1,53 (-3,06 a -0,14) | 0 |
| 39 | T99 | 48 | 0,752 s → 0,989 s | 0,54 (-3,31 a 4,68) | 166 |
| 39B | T90 | 11 | 1,344 s → 1,160 s | 0,00 (-1,67 a 1,67) | 0 |
| 39B | T99 | 35 | 0,890 s → 0,876 s | 6,27 (1,28 a 11,81) | 97 |
| 39C | T90 | 14 | 2,059 s → 2,134 s | -0,62 (-2,08 a 0,62) | 0 |
| 39C | T99 | 34 | 0,854 s → 1,112 s | 2,51 (-1,75 a 7,04) | 81 |

### Continuidad de la cifra

Las comprobaciones de reapertura y final blanco se hicieron para todas las emisiones. En las columnas de 20 a 35 s se consideran solo rellenos de más de 10 y hasta 18 s. La demora cuenta desde el T90 verdadero entre los casos prolongados con una confirmación posterior a él.

| Prueba | Misma cifra al reabrir | Final blanco | Cifras perdidas en 38 al alargar | Cifras idénticas en el candidato al alargar | Confirmadas hasta +4,5 s | Demora mediana |
|---|---:|---:|---:|---:|---:|---:|
| 39 | 79/79 | 79/79 | 16/28 | 32/32 | 24/240 | 4,588 s |
| 39B | 40/40 | 40/40 | 8/18 | 15/15 | 13/160 | 4,539 s |
| 39C | 61/61 | 61/61 | 5/12 | 24/24 | 22/160 | 4,432 s |

### Pruebas negativas

Una alarma es emitir una cifra en un control óptico, en una recuperación que se estanca o antes del T90 simulado. Se cuentan tanto cortes como archivos. La última columna indica archivos afectados solo por el candidato.

| Prueba | Cortes negativos | Control | Estancado | Antes del T90 | Total cortes | Archivos | Nuevos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 39 | 9.734 | 0 → 0 | 10 → 0 | 4 → 3 | 14 → 3 | 4 → 3 | 2 |
| 39B | 5.630 | 0 → 0 | 3 → 9 | 1 → 0 | 4 → 9 | 2 → 1 | 1 |
| 39C | 6.466 | 0 → 0 | 0 → 0 | 1 → 1 | 1 → 1 | 1 → 1 | 0 |

### Hasta 10 s

Se agrupan los cortes tras T90 y T99 para los tiempos más cortos.

| Prueba | T90 | Cortes | Cifras | Aciertos | Error medio |
|---|---|---:|---:|---:|---:|
| 39 | ≤ 8 s | 360 | 70 → 37 | 60 → 30 | 0,419 s → 0,650 s |
| 39 | > 8 a 10 s | 360 | 54 → 36 | 28 → 8 | 0,585 s → 0,758 s |
| 39B | ≤ 8 s | 240 | 37 → 10 | 30 → 6 | 0,564 s → 0,364 s |
| 39B | > 8 a 10 s | 240 | 22 → 33 | 11 → 3 | 0,701 s → 1,165 s |
| 39C | ≤ 8 s | 240 | 22 → 18 | 13 → 12 | 0,669 s → 0,509 s |
| 39C | > 8 a 10 s | 240 | 39 → 33 | 28 → 20 | 0,496 s → 0,907 s |

La cifra estable puede ser incorrecta. En el primer examen, las tres confirmaciones prematuras detectaron bien el inicio, pero las estimaciones de 8,85, 13,90 y 13,54 s subestimaron T90 simulados de 14,32, 20,22 y 22,55 s. En B una curva que se detuvo con más de un 12 % de déficit recibió un T90 de 11,66 s. Esa decisión inicial se mantuvo durante nueve cortes negativos. La incertidumbre descriptiva de cada medición no garantiza que el valor verdadero esté dentro de la banda.

### Efecto del tiempo adicional en 39C

Con 4,5 s tras el T90, el número de cifras en 160 archivos aumentó de 16 a 23. Los aciertos bajaron de 6 a 5. Con solo un segundo tras el T99, la comparación fue de 14 a 38 cifras entre 142 archivos y de 5 a 10 aciertos. La diferencia depende de cuándo se corta el video. La referencia T99 solo está disponible en simulación y no permite indicar al operador cuándo dejar de grabar.

### Límites al cambiar el inicio

Se añadió reposo repitiendo el primer cuadro decodificado y manteniendo la comprobación previa original. Con 0,5 s al inicio, 23 de las 79 cifras del primer examen desaparecieron. De las otras 56, 12 cambiaron al menos 0,50 s. Con 2,5 s desaparecieron 23 y cambiaron al menos 0,50 s otras 13. Se desplazan los instantes de revisión y puede cambiar el registro anatómico. Una vía de trabajo es alinear las revisiones con el movimiento observado y exigir que coincidan bajo desplazamientos temporales antes de admitir una cifra.

## Archivos y ejecución local

- [Examen principal](datos/resultado.json), [segunda prueba](datos/replica.json) y [tercera prueba](datos/ultima.json). Incluyen cobertura por grupo, diferencias en los mismos cortes, intervalos por remuestreo de 5.000 grupos de familias y la auditoría de todas las confirmaciones.
- [Reapertura de 39](datos/relecturas.json), [de 39B](datos/relecturasB.json) y [de 39C](datos/relecturasC.json). Se cortó el MP4 sin recodificar hasta el cuadro de confirmación. También se sustituyeron por blanco todos los cuadros posteriores ya decodificados. Se compararon el T90, la retirada, la confirmación y el punto de contacto.
- [Lector principal](Capilar39.command), [variante B](Capilar39B.command) y [variante C](Capilar39C.command). Abren el selector local o admiten una ruta como argumento. Las bandas son descriptivas. Ningún lector indica cuándo dejar de grabar.

Desde esta carpeta, con los artefactos locales de las rondas anteriores, el entorno Python del proyecto y FFmpeg en la ruta del sistema, se puede ejecutar lo siguiente.

```bash
export PYTHON="$PWD/../../../work/env/bin/python"
./verificar.sh
"$PYTHON" publicar39.py
./interfaz.sh
```

Para generar dos ejemplos sintéticos con su corte exacto se puede usar `"$PYTHON" ejemplos39.py` en el espacio original. La última comprobación usa Chrome local sin conexión. Para repetir la generación y el entrenamiento en una copia independiente con los artefactos de 38 y sin un modelo 39, usar `./reproducir.sh`. Los pesos, los MP4 y las observaciones por cuadro permanecen en `build/r39`. La ejecución requiere los bancos de desarrollo de 37 y 38. La versión de bibliotecas y el hardware pueden alterar los cálculos. El informe se crea con `publicar39.py` y el de otro cálculo con `publicar39.py directorio --local`.

Los CSV distinguen los tiempos del simulador (`T`, `rest`, `start`), el último cuadro visto (`stop`), la situación (`flag`) y los segundos de cada lector. Las columnas `at`, `start` e `instant` seguidas por la versión dan la confirmación, la retirada estimada y el cruce estimado dentro del archivo. Una celda de tiempo vacía indica abstención o corte fuera del límite. Cada video lleva una clave sintética y cada familia un número para agrupar maniobras relacionadas.
