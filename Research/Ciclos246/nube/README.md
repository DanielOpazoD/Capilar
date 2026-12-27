# Capilar 250 · Cruces entre 6 y 8 s y bajo contraste

¿Se conserva el T90 cuando la misma recuperación apenas cambia de color? ¿Puede el lector diferenciar esa recuperación de una detención próxima al 90 %? La comparación separa la intensidad óptica de la duración. Todas las cifras de este informe pertenecen al desarrollo sintético y son anteriores a la regla de admisión del lector.

## Diseño

Se cotejó [la matriz histórica](matrices.json) con las huellas de 242. Las 6.285 secuencias de entrenamiento contienen 2.858 cruces y 1.720 pares de recuperación y control. En la selección de pesos se reutilizaron 1.915 secuencias. Los perfiles contienen 38 ventanas de 92 entradas y 44 columnas de etiqueta por toma. Las etiquetas quedan fuera de la inferencia. Google Cloud recibió solo el banco sintético de desarrollo, los dos módulos de entrenamiento y sus dependencias. Las campañas de examen, los videos reales y la reserva 2.1.5 quedaron excluidos.

Se tomó como referencia histórica el especialista de verde de 242, correspondiente a sus redes 2 y 3. Se mantuvieron sus aumentos de verde, giro, reflejo y oclusión, y la ponderación anatómica de trece zonas. Todos los modelos de 250 incluyen dos cambios compartidos. Primero, aprenden detención entre los controles y meseta entre los cruces que tienen curva sintética. Segundo, devuelven la probabilidad conjunta de cada condición. Así, la probabilidad de detención queda acotada por la de ausencia de cruce. La probabilidad de meseta queda acotada por la de cruce. Esta coherencia algebraica deja pendiente comprobar la calibración.

| Familia | Contraste tenue | Aprendizaje de pares lentos | Redes |
|---|---|---|---|
| 0 · Control | Desactivado | Desactivado | 0 y 1 |
| 1 · Contraste | Activado | Desactivado | 2 y 3 |
| 2 · Pares | Desactivado | Activado | 4 y 5 |
| 3 · Ambas | Activado | Activado | 6 y 7 |

**Contraste tenue.** En el 60 % esperado de las perturbaciones de esta rama se atenúa solo la componente cromática respecto al promedio de halo y falange. Se mantiene la media de los tres canales en la representación logarítmica. La ganancia de base varía de 0,28 a 0,90 con una pequeña pendiente espacial y un límite inferior de 0,20. En la mitad de esas simulaciones también se atenúa el gradiente registrado. El brazo añade una segunda escala de análisis. Cada zona centra los contrastes verde-rojo y verde-azul en su propia media temporal ponderada por calidad. Su ganancia inversa incluye un suelo de 0,10 para limitar la amplificación de ruido. La amplitud física y la versión normalizada se conservan en paralelo. Los contrastes relativos también eliminan un cambio aditivo RGB idéntico en todas las zonas y testigos. Esta propiedad se limita al dominio transformado. Se evalúa conjuntamente la representación y el aumento de entrenamiento.

**Pares lentos.** Se conserva el muestreo y se añade una pérdida que favorece una mayor probabilidad de cruce en la recuperación respecto a su control. Cada par tiene peso uno, dos si el cruce cae entre 6 y menos de 8 s, y cuatro si además el control es una detención. Sobre los cruces emparejados de ese tramo se penaliza también el error de tiempo con una pérdida L1 suave. El lote contiene 24 pares y 48 perfiles libres. Las dos secuencias de un par reciben los mismos parámetros externos, y el lector analiza cada una por separado. La pareja solo interviene en el entrenamiento y en la evaluación posterior.

El control 250 y el especialista verde histórico 242 difieren en el aprendizaje de las probabilidades condicionales y la semilla de las perturbaciones. El efecto de cada factor se estudia entre brazos de 250 con semillas de inicialización, muestreo y perturbación iguales. Las dos inicializaciones de cada brazo se promedian antes de puntuar.

## Contrato y verificación

[El lector](../inferir250.py) conserva `detalle(x)` de forma `[n,4,158]` para entradas `[n,38,92]`. La función `infer(x)` devuelve las primeras 156 columnas e `individuos(x)` las 158 para cada una de las ocho redes. El análisis es retrospectivo.

| Índices desde cero | Predicción |
|---|---|
| 0–37 | Masa de cruce por intervalo centrado en 0,375 + 0,25 × índice, en segundos |
| 38 | Probabilidad de ausencia de cruce |
| 39 y 40 | Probabilidades de cruce con error menor de 0,5 y 1 s |
| 41 | Probabilidad conjunta de ausencia de cruce y detención |
| 42–155 | Tres cuantiles del déficit óptico por ventana |
| 156 | Probabilidad conjunta de cruce y meseta al cierre |
| 157 | Sensibilidad prevista ante la rampa de verde de ±0,12 en cuatro veces el logaritmo de intensidad relativa |

La referencia de meseta exige cruce, déficit final absoluto ≤5 % y un rango ≤2 % entre las últimas cinco ventanas de la curva conocida. La sensibilidad anticipa la media de las distancias de variación total respecto de las dos intervenciones en las 39 probabilidades de cruce y ausencia. Estas tareas conservaron las definiciones operativas de 242.

Desde esta carpeta, `python -B pruebas250.py` comprueba quince propiedades sin credenciales ni pesos. `python -B auditar.py` verifica el paquete con Python y aserciones activas. Requiere esta carpeta y los módulos train250.py e inferir250.py en el directorio superior. La auditoría usa la [copia local de resultados históricos](Estres242.json).

Los programas para recalcular el estudio requieren NumPy, PyTorch, la matriz histórica mediante `--banco` y, para la comparación directa, los dos pesos de 242 en su ubicación original.

1. [comprobar.py](comprobar.py) reproduce en CPU la pérdida seleccionada de cada red.
2. [referencia242.py](referencia242.py) guarda las tres predicciones necesarias por perfil en la ruta de `--destino`. Contrasta las 25 condiciones comunes con el historial. Su salida JSON queda en [Referencia.json](Referencia.json).
3. [estres.py](estres.py) acepta esa matriz de predicciones en `--referencia` y coteja las 29 intervenciones por perfil.
4. [trayectoria250.py](trayectoria250.py) mide el cambio de las mismas parejas a siete intensidades de color.
5. [entrenar250.py](entrenar250.py), [train250.py](../train250.py) y [Dockerfile](Dockerfile) definen el entrenamiento en dos grupos de dos tareas.

## Resultados de selección

El panel incluye 862 cruces con 478 entre 6 y menos de 8 s, y 1.053 controles con 589 detenciones. Los aciertos exigen un error absoluto estrictamente menor de 0,5 s. El T90 se calcula como la media condicional dado que hay cruce, incluso cuando se le asigna muy poca probabilidad. Un control alto tiene probabilidad de cruce superior al 90 %. Este umbral exploratorio debe distinguirse del corte de recuperación del color. El recuento se hace antes de decidir si el sistema informa una cifra.

| Familia | Error absoluto medio (s) | Aciertos de 862 | Aciertos de 6 a <8 s de 478 | Brier de cruce | Controles altos de 1.053 | Nuevos / retirados frente a 242 verde |
|---|---:|---:|---:|---:|---:|---:|
| 242 verde | 0,719 | 465 | 301 | 0,1304 | 7 | — |
| 0 | 0,703 | 463 | 306 | 0,1347 | 3 | 1 / 5 |
| 1 | 0,740 | 441 | 292 | 0,1363 | 8 | 3 / 2 |
| 2 | 0,756 | 431 | 301 | 0,1323 | 11 | 5 / 1 |
| 3 | 0,759 | 447 | 309 | 0,1410 | 11 | 6 / 2 |

En la tabla siguiente cada celda muestra **aciertos de 862 / controles altos de 1.053**. Las condiciones son intervenciones repetidas en las mismas secuencias. En la prueba decreciente, la ganancia cromática cambia de 0,90 a 0,30 con una transición hacia los 6,5 s. La última condición aplica la rampa de verde negativa después de atenuar el contraste al 50 %.

| Condición | 242 verde | Control | Contraste | Pares | Ambas |
|---|---:|---:|---:|---:|---:|
| Original | 465 / 7 | 463 / 3 | 441 / 8 | 431 / 11 | 447 / 11 |
| Aumento del verde | 407 / 1 | 419 / 0 | 382 / 3 | 381 / 2 | 405 / 2 |
| Descenso del verde | 438 / 23 | 418 / 18 | 445 / 36 | 426 / 40 | 421 / 44 |
| Pulso verde central | 450 / 7 | 474 / 3 | 435 / 11 | 423 / 16 | 442 / 12 |
| Verde en el halo | 430 / 3 | 445 / 2 | 429 / 6 | 415 / 7 | 435 / 7 |
| Verde en la falange | 475 / 11 | 462 / 8 | 428 / 54 | 436 / 17 | 404 / 54 |
| Verde y cambio de testigo | 425 / 3 | 443 / 3 | 378 / 47 | 409 / 9 | 375 / 39 |
| Cuantización | 462 / 5 | 451 / 6 | 427 / 8 | 435 / 12 | 425 / 12 |
| Ventana repetida | 465 / 7 | 461 / 3 | 444 / 8 | 437 / 11 | 447 / 13 |
| Cuantización y repetición | 461 / 5 | 453 / 6 | 425 / 8 | 434 / 12 | 427 / 10 |
| Fuga al halo | 423 / 2 | 439 / 2 | 439 / 7 | 417 / 11 | 447 / 16 |
| Fuga a la falange | 456 / 8 | 448 / 5 | 401 / 33 | 420 / 23 | 422 / 31 |
| Fuga a ambos | 432 / 6 | 421 / 5 | 420 / 25 | 383 / 18 | 414 / 33 |
| Del halo a la falange | 431 / 12 | 400 / 7 | 345 / 101 | 400 / 29 | 330 / 106 |
| De la falange al halo | 419 / 3 | 428 / 1 | 301 / 6 | 401 / 7 | 339 / 3 |
| Contraste reducido | 411 / 5 | 406 / 3 | 438 / 7 | 351 / 16 | 428 / 15 |
| Ruido | 474 / 8 | 467 / 3 | 447 / 8 | 437 / 14 | 444 / 11 |
| Contraste reducido y ruido | 405 / 5 | 409 / 2 | 423 / 7 | 360 / 20 | 417 / 17 |
| Deriva global | 255 / 100 | 254 / 63 | 441 / 8 | 251 / 125 | 447 / 11 |
| Gradiente de color | 456 / 7 | 461 / 5 | 395 / 30 | 431 / 15 | 399 / 39 |
| Destello | 378 / 10 | 382 / 11 | 394 / 14 | 363 / 20 | 396 / 27 |
| Giro | 456 / 6 | 464 / 3 | 437 / 7 | 417 / 9 | 451 / 9 |
| Destello y giro | 372 / 7 | 375 / 7 | 389 / 14 | 356 / 18 | 388 / 24 |
| Oclusión marcada | 347 / 34 | 314 / 30 | 292 / 96 | 359 / 47 | 284 / 111 |
| Oclusión sin aviso | 301 / 51 | 283 / 49 | 252 / 124 | 323 / 62 | 247 / 137 |
| Contraste 25 % | 339 / 5 | 359 / 3 | 419 / 13 | 314 / 22 | 391 / 24 |
| Contraste 25 % y ruido | 344 / 6 | 354 / 4 | 401 / 13 | 307 / 27 | 384 / 27 |
| Contraste decreciente | 432 / 38 | 408 / 23 | 432 / 52 | 393 / 64 | 431 / 60 |
| Contraste 50 % y verde bajo | 379 / 17 | 347 / 18 | 417 / 35 | 346 / 49 | 418 / 49 |

## Cruce lento frente a detención cercana

Entre las 478 recuperaciones lentas, 288 disponen de un control emparejado que se detuvo. Cada celda muestra **aciertos de 288 en la recuperación / controles altos de 288**. Los indicadores de identidad y las diferencias con los controles se calculan después de obtener las predicciones.

| Condición | 242 verde | Control | Contraste | Pares | Ambas |
|---|---:|---:|---:|---:|---:|
| Original | 189 / 3 | 189 / 2 | 177 / 3 | 185 / 6 | 183 / 4 |
| Contraste reducido | 179 / 5 | 161 / 2 | 183 / 3 | 164 / 10 | 178 / 7 |
| Contraste reducido y ruido | 174 / 5 | 160 / 1 | 182 / 2 | 170 / 15 | 174 / 8 |
| Contraste 25 % | 149 / 4 | 128 / 2 | 175 / 3 | 154 / 17 | 168 / 9 |
| Contraste 25 % y ruido | 149 / 5 | 130 / 3 | 172 / 3 | 154 / 20 | 166 / 12 |
| Contraste decreciente | 188 / 25 | 160 / 15 | 175 / 29 | 179 / 41 | 185 / 30 |
| Contraste 50 % y verde bajo | 162 / 10 | 122 / 12 | 165 / 11 | 159 / 26 | 168 / 18 |
| Descenso del verde | 175 / 9 | 159 / 7 | 177 / 13 | 179 / 18 | 175 / 18 |
| Destello y giro | 154 / 3 | 154 / 3 | 158 / 6 | 158 / 9 | 161 / 13 |
| Oclusión marcada | 120 / 10 | 102 / 8 | 105 / 29 | 127 / 13 | 94 / 27 |

## ¿Se conserva la medición en los mismos pares?

En [Trayectoria.json](Trayectoria.json) cada miembro del par pasa por siete ganancias de contraste de 100 a 25 % en pasos de 12,5 puntos porcentuales. La amplitud temporal es la diferencia entre el T90 condicional mayor y el menor. Un control se cuenta si en algún nivel supera el 90 % de probabilidad de cruce. La última columna exige en los siete niveles tiempo acertado, probabilidad de cruce superior al 90 % y control emparejado que no supere ese umbral.

| Familia | Acierto en los siete niveles | Mediana de amplitud (s) | Percentil 90 (s) | Controles altos alguna vez | Nuevos / retirados frente a 242 | Pares con separación y acierto siempre |
|---|---:|---:|---:|---:|---:|---:|
| 242 verde | 111 | 0,365 | 0,950 | 5 | 0 / 0 | 48 |
| 0 | 107 | 0,392 | 0,920 | 3 | 0 / 2 | 42 |
| 1 | 142 | 0,196 | 0,568 | 4 | 1 / 2 | 62 |
| 2 | 119 | 0,292 | 0,663 | 21 | 16 / 0 | 60 |
| 3 | 149 | 0,169 | 0,446 | 11 | 7 / 1 | 75 |

## Coherencia y calibración

La incoherencia se cuenta en los 1.915 perfiles originales si la suma de las probabilidades de cruce y de detención supera uno por más de 0,000002. Se comprueban por separado los Brier de ambas tareas y el de meseta entre las 1.819 curvas conocidas. Un Brier menor indica menor error cuadrático de la probabilidad.

| Familia | Incoherencias | Brier de cruce | Brier de detención | Brier de meseta | Mesetas altas incorrectas |
|---|---:|---:|---:|---:|---:|
| 242 verde | 204 | 0,1304 | 0,1602 | 0,1350 | 6 |
| 0 | 0 | 0,1347 | 0,1608 | 0,1371 | 3 |
| 1 | 0 | 0,1363 | 0,1630 | 0,1416 | 5 |
| 2 | 0 | 0,1323 | 0,1628 | 0,1389 | 6 |
| 3 | 0 | 0,1410 | 0,1660 | 0,1392 | 8 |

## Ejecución y costes

Cuatro tareas de Google Cloud Run con una NVIDIA L4 cada una entrenaron ocho redes en dos regiones. El máximo de 4 entrenamientos simultáneos duró 114,7 segundos. Se completaron 25.600 pasos y 2.457.600 presentaciones de entrenamiento con repetición. Estas cifras excluyen los pases auxiliares para estimar sensibilidad. La mayor diferencia absoluta de la pérdida seleccionada al recalcularla en CPU fue 1.2e-05.

La estimación por ejecución y compilación fue de USD 0,3067. Incluida la espera desde la solicitud alcanza USD 0,4300, con USD 27,1488 acumulados desde el ciclo 77 sobre el límite de USD 100. Son estimaciones con las tarifas de trabajo de la serie, sujetas a la facturación final. Se verificó la eliminación de los dos trabajos, dos depósitos, dos cuentas de servicio temporales y un repositorio de imagen. [Cierre.json](Cierre.json) documenta el recuento de servicios y asignaciones de cuentas de servicio antes y después del piloto.

Una segunda lectura del proyecto tras el cierre constató que los 37 servicios coincidían con el conjunto inicial. También coincidían las cuatro asignaciones incondicionales de cuentas de servicio. Se verificó la retirada del rol temporal de Artifact Registry y la ausencia de depósitos del piloto.

## Decisión

La rama de contraste mejoró la estabilidad ante una atenuación fija. A un cuarto del contraste inicial pasó de 339 a 419 aciertos frente al especialista verde de 242. Los controles altos aumentaron de 5 a 13, con 11 nuevos y tres retirados. En los 288 pares de recuperación lenta y detención, con esa misma atenuación, ganó 26 aciertos. En los originales perdió doce. Una mejora restringida al contraste bajo puede pasar inadvertida si se considera solo el tiempo de recuperación o solo el promedio de todas las perturbaciones.

La combinación de ambas intervenciones redujo el percentil 90 de la amplitud temporal de 0,950 a 0,446 s en los siete niveles. Sin embargo, aparecieron siete controles altos nuevos en este panel y desapareció uno. Una señal de contraste progresivamente decreciente merece atención especial. En el conjunto amplio llevó los controles altos a 38 con el verde histórico, 52 con el brazo de contraste y 60 con la combinación. La pérdida temporal de contraste puede confundirse con la recuperación misma.

El diseño condicional elimina por construcción las contradicciones entre detención y cruce. Ninguna de las cuatro familias mejora simultáneamente los Brier de cruce, detención y meseta del verde de 242 en originales. Conviene comprobar primero si la ganancia cromática permanece estable antes de confiar en una rama especializada. La repetición sobre datos de selección no constituye validación clínica ni permite atribuir un cambio de cobertura o de falsos positivos al lector completo.
