# Capilar 252 · ¿Se puede refutar un cruce sin desplazar el reloj?

El ensayo separa dos tareas. Un reloj estima la distribución temporal condicionada a que exista cruce. Otro clasificador revisa si los perfiles se explican mejor por un cruce, una detención o un control de otro tipo. El objetivo es identificar el desacuerdo cuando la recuperación queda cerca del 90 %. Los resultados pertenecen al desarrollo sintético y preceden a la decisión de emitir una cifra.

## Modelo

La referencia histórica es la rama de contraste de 250, redes 2 y 3. Se conservan la representación relativa del color, la normalización por zona, el grafo de trece zonas, el aumento de señales tenues y los cambios de reflejo, verde y orientación. Los perfiles se procesan de forma retrospectiva con una red recurrente bidireccional.

La segunda red recibe una copia de las características del reloj y de sus probabilidades. Aprende tres correcciones aditivas en la escala logarítmica. Tras normalizarlas, obtiene tres probabilidades que suman uno. Mantiene la distribución condicional de las 38 fechas y modifica su masa total según la evidencia de cruce. Los gradientes del clasificador adicional quedan separados de los del reloj. También se recortan por separado. El criterio de selección es la pérdida del reloj sin la corrección. Así se evita elegir el paso por el comportamiento del nuevo clasificador en los pares próximos al umbral.

| Familia | Evidencia por zona | Pérdida adicional en predicciones altas y pares difíciles | Redes |
|---|---|---|---|
| 0 · Global | Ausente | Ausente | 0 y 1 |
| 1 · Regional | Presente | Ausente | 2 y 3 |
| 2 · Pares | Ausente | Presente | 4 y 5 |
| 3 · Ambas | Presente | Presente | 6 y 7 |

La rama regional representa por separado cada zona con seis resúmenes temporales. El primero cubre el inicio y los siguientes se concentran en la segunda parte de la toma. La red combina el centro, las dos coronas y la dispersión espacial. De este modo puede estudiar si persiste la evidencia en varios lugares del mismo mapa. El ensayo parte del perfil ya extraído y no verifica la identidad anatómica de un video real.

Las cuatro familias usan entropía cruzada para las tres clases. Los brazos 2 y 3 añaden dos objetivos. La divergencia de Bregman de la función convexa `F(p) = p⁴` da más importancia al exceso de confianza en las probabilidades de cruce y detención. Una segunda pérdida penaliza que el control pareado supere a la recuperación en probabilidad de cruce. Pesa uno para el par general, dos para las detenciones y cuatro si la curva del control termina entre 89 y menos de 90 % de recuperación. Las etiquetas intervienen en las pérdidas y la evaluación. El lector analiza cada perfil aislado.

## Datos y alcance del cegamiento

Se cotejó la [matriz histórica](matrices.json) con sus huellas anteriores. Contiene 6.285 perfiles de entrenamiento y 1.915 de selección, con 38 ventanas de 92 entradas y 44 columnas de etiquetas por toma. Solo el banco sintético y el código de entrenamiento se llevaron al entorno de cálculo. Los videos reales, las campañas de examen y la reserva 2.1.5 quedaron excluidos.

En el entrenamiento hay 821 controles con curva conocida y recuperación final de 89 a menos de 90 %, de los cuales 478 forman parte de un par. En la selección hay 284 controles de ese tipo y 178 emparejados. El tiempo del cruce real de sus parejas está entre 3 y menos de 6 s en 12, entre 6 y menos de 8 s en 158 y entre 8 y menos de 10 s en 8.

El protocolo, los contrastes y los resultados del comparador se fijaron en el commit e96ecc1 antes de observar los resultados de 252. La inferencia consume solo perfiles. El evaluador usa las identidades de pares para aplicarles las mismas perturbaciones y luego emplea las etiquetas para analizar los errores. La reutilización del conjunto que selecciona los pesos limita las conclusiones. Esto es un ensayo interno de sensibilidad y carece de validación externa.

## Interfaz y verificación

[El lector](../inferir252.py) conserva `detalle(x)` de forma `[n,4,158]` para lotes `[n,38,92]`. `infer(x)` devuelve las primeras 156 columnas e `individuos(x)` conserva las ocho redes por separado. `base(x)` devuelve la salida sin corrección para comparar. La cabeza de sensibilidad se entrenó frente a la decisión corregida y no se recalibró para esta última función.

| Índices desde cero | Salida |
|---|---|
| 0–37 | Masa de cruce por intervalo centrado en 0,375 + 0,25 × índice, en segundos |
| 38 | Probabilidad de ausencia de cruce |
| 39 y 40 | Probabilidades de cruce con error menor de 0,5 y 1 s |
| 41 | Probabilidad conjunta de ausencia de cruce y detención |
| 42–155 | Tres cuantiles del déficit óptico por ventana |
| 156 | Probabilidad conjunta de cruce y meseta recuperada al cierre |
| 157 | Sensibilidad prevista ante la rampa de verde de ±0,12 en cuatro veces el logaritmo de intensidad relativa |

Desde esta carpeta, `python -B pruebas252.py` verifica dieciocho propiedades sin pesos ni credenciales. `python -B auditar.py` verifica el paquete con Python y aserciones activas. Requiere esta carpeta y los módulos train252.py e inferir252.py en su directorio superior. La auditoría usa una [copia de los resultados de 250](Estres250.json).

El recálculo requiere NumPy, PyTorch y el banco histórico mediante `--banco`. Las comparaciones directas también requieren las dos redes de contraste de 250 en su ubicación original.

1. [comprobar.py](comprobar.py) reproduce la pérdida usada para seleccionar los pesos en CPU y verifica los controles de cada red.
2. [referencia250.py](referencia250.py) guarda mediante `--destino` las predicciones del comparador histórico. Coteja las 29 condiciones comunes y añade tres intervenciones tardías. Su informe queda en [Referencia.json](Referencia.json).
3. [estres.py](estres.py) recibe las predicciones anteriores mediante `--referencia`, analiza las 32 condiciones y compara las identidades de casos que cambian.
4. [parejas252.py](parejas252.py) mide qué información separa a las parejas al igualar segmentos de sus perfiles.
5. [entrenar252.py](entrenar252.py), [train252.py](../train252.py) y [Dockerfile](Dockerfile) definen el entrenamiento en dos grupos de dos tareas.

## Resultados internos de selección

Los 862 cruces incluyen 478 de 6 a menos de 8 s. De los 1.053 controles, 589 son detenciones. Se usa la media temporal condicional al cruce para medir aciertos con error absoluto estrictamente menor de 0,5 s. Un control alto tiene probabilidad de cruce superior al 90 %. Ese umbral de probabilidad exploratorio es independiente del corte de recuperación del color. Los recuentos siguientes se calculan antes de la política de admisión del lector.

| Familia | Error absoluto medio (s) | Aciertos de 862 | Aciertos de 6 a <8 s de 478 | Brier de cruce | Brier de detención | Controles altos de 1.053 | Nuevos / retirados frente a 250 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 250 contraste | 0,740 | 441 | 292 | 0,1363 | 0,1630 | 8 | — |
| 0 | 0,763 | 456 | 301 | 0,1380 | 0,1625 | 6 | 0 / 2 |
| 1 | 0,760 | 459 | 303 | 0,1371 | 0,1610 | 6 | 0 / 2 |
| 2 | 0,762 | 455 | 301 | 0,1386 | 0,1638 | 8 | 2 / 2 |
| 3 | 0,761 | 457 | 303 | 0,1363 | 0,1628 | 14 | 8 / 2 |

## Frontera de 89 a menos de 90 %

Un par está ordenado si la probabilidad de cruce supera a la del control por más de una millonésima. La separación con acierto requiere que la recuperación supere el umbral de probabilidad, que su tiempo sea acertado y que el control no supere el umbral. La refutación explícita exige además que la probabilidad de detención del control sea superior al 90 %.

| Familia | Controles altos de 284 | Nuevos / retirados | Ordenados de 178 | Tiempos acertados | Separación con acierto | Refutación explícita | Brier de cruce en 356 perfiles |
|---|---:|---:|---:|---:|---:|---:|---:|
| 250 contraste | 4 | — | 163 | 106 | 54 | 18 | 0,1587 |
| 0 | 4 | 0 / 0 | 162 | 114 | 61 | 21 | 0,1596 |
| 1 | 4 | 0 / 0 | 164 | 115 | 64 | 24 | 0,1588 |
| 2 | 4 | 0 / 0 | 161 | 115 | 63 | 23 | 0,1615 |
| 3 | 7 | 3 / 0 | 164 | 115 | 70 | 25 | 0,1609 |

En la siguiente tabla cada pareja de cifras muestra **separaciones con acierto de 178 / controles altos de 284**. Son observaciones repetidas sobre las mismas secuencias.

| Condición | 250 contraste | Global | Regional | Pares | Ambas |
|---|---:|---:|---:|---:|---:|
| Original | 54 / 4 | 61 / 4 | 64 / 4 | 63 / 4 | 70 / 7 |
| Contraste reducido | 46 / 4 | 51 / 5 | 52 / 5 | 54 / 5 | 58 / 7 |
| Contraste reducido y ruido | 38 / 3 | 41 / 6 | 44 / 6 | 45 / 6 | 52 / 8 |
| Contraste 25 % | 37 / 5 | 47 / 6 | 47 / 7 | 47 / 8 | 50 / 9 |
| Contraste 25 % y ruido | 32 / 5 | 39 / 6 | 39 / 6 | 40 / 8 | 47 / 11 |
| Contraste decreciente | 47 / 26 | 48 / 32 | 53 / 29 | 53 / 33 | 57 / 43 |
| Contraste 50 % y verde bajo | 50 / 12 | 58 / 15 | 59 / 16 | 63 / 22 | 65 / 28 |
| Descenso del verde | 57 / 15 | 57 / 20 | 68 / 19 | 63 / 21 | 65 / 26 |
| Destello y giro | 31 / 7 | 36 / 8 | 37 / 9 | 36 / 9 | 38 / 9 |
| Oclusión marcada | 30 / 31 | 30 / 28 | 31 / 31 | 30 / 29 | 33 / 37 |
| Verde central tardío hacia arriba | 42 / 4 | 51 / 4 | 54 / 4 | 53 / 4 | 58 / 5 |
| Verde central tardío hacia abajo | 58 / 6 | 62 / 9 | 64 / 11 | 66 / 10 | 70 / 14 |
| Cola congelada | 26 / 6 | 33 / 6 | 33 / 6 | 34 / 8 | 32 / 10 |

## ¿Cambió el T90 al revisar la probabilidad de cruce?

La salida de cada semilla se compara con su propio reloj antes de la corrección en seis condiciones. Se conserva la distribución condicional. Al promediar las dos distribuciones conjuntas, la probabilidad de cruce cambia el peso relativo de cada semilla. Las diferencias de tiempo de la mezcla se describen por separado. Los cambios de alertas se cuentan respecto al propio reloj sin corrección en perfiles originales.

| Familia | Mayor cambio por red en seis condiciones (s) | Cambio absoluto medio de la mezcla en originales (s) | Máximo de la mezcla en originales (s) | Alertas nuevas / retiradas | Aciertos ganados / perdidos |
|---|---:|---:|---:|---:|---:|
| 0 | 0,0000010 | 0,0099 | 0,8196 | 0 / 0 | 1 / 0 |
| 1 | 0,0000008 | 0,0276 | 1,6931 | 0 / 0 | 4 / 0 |
| 2 | 0,0000015 | 0,0175 | 1,1356 | 2 / 0 | 1 / 1 |
| 3 | 0,0000010 | 0,0329 | 1,6834 | 8 / 0 | 3 / 1 |

## ¿Dónde está la señal que separa a las parejas?

Se reemplaza el segmento elegido de ambos miembros por su media común. Se estudia la diferencia media de probabilidad de cruce entre la recuperación y su control en 178 pares. Un valor menor al igualar una zona indica que sus diferencias contribuían a separar las predicciones. Esta intervención puede introducir discontinuidades y no identifica por sí sola el origen fisiológico de la señal.

| Porción igualada | Pares idénticos | 250 contraste | Global | Regional | Pares | Ambas |
|---|---:|---:|---:|---:|---:|---:|
| Ninguna | 0 | 0,3852 | 0,3953 | 0,4042 | 0,4061 | 0,4215 |
| Primeras 22 ventanas | 0 | 0,3853 | 0,3955 | 0,4044 | 0,4063 | 0,4216 |
| Últimas 16 ventanas | 158 | 0,0001 | 0,0000 | 0,0000 | 0,0001 | 0,0001 |
| Últimas 8 ventanas | 13 | -0,0296 | -0,0369 | -0,0363 | -0,0371 | -0,0380 |
| Halo y falange | 0 | 0,4010 | 0,4131 | 0,4241 | 0,4241 | 0,4430 |
| Centro y primera corona | 0 | 0,3037 | 0,3010 | 0,3042 | 0,3086 | 0,3091 |
| Corona externa | 0 | 0,1159 | 0,1181 | 0,1186 | 0,1210 | 0,1355 |
| Perfil completo | 178 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |

## Sensibilidad a las perturbaciones

Cada celda muestra **aciertos de 862 / controles altos de 1.053**. Los cambios tardíos del verde aplican una rampa de ±0,08 a las cinco zonas centrales hacia los 7,4 s. La cola congelada repite en las últimas seis ventanas el último perfil anterior. Se conservan las etiquetas originales para cuantificar sensibilidad, incluso cuando la intervención oculta información necesaria para observar el final.

| Condición | 250 contraste | Global | Regional | Pares | Ambas |
|---|---:|---:|---:|---:|---:|
| Original | 441 / 8 | 456 / 6 | 459 / 6 | 455 / 8 | 457 / 14 |
| Aumento del verde | 382 / 3 | 399 / 3 | 401 / 3 | 400 / 3 | 399 / 3 |
| Descenso del verde | 445 / 36 | 437 / 47 | 438 / 49 | 437 / 54 | 439 / 58 |
| Pulso verde central | 435 / 11 | 429 / 15 | 429 / 14 | 431 / 18 | 429 / 25 |
| Verde en el halo | 429 / 6 | 429 / 6 | 429 / 6 | 431 / 6 | 432 / 12 |
| Verde en la falange | 428 / 54 | 422 / 68 | 422 / 65 | 421 / 78 | 421 / 79 |
| Verde y cambio de testigo | 378 / 47 | 377 / 59 | 377 / 55 | 377 / 70 | 379 / 61 |
| Cuantización | 427 / 8 | 424 / 8 | 424 / 8 | 424 / 10 | 426 / 14 |
| Ventana repetida | 444 / 8 | 455 / 6 | 460 / 7 | 456 / 7 | 455 / 13 |
| Cuantización y repetición | 425 / 8 | 425 / 7 | 424 / 8 | 425 / 8 | 426 / 15 |
| Fuga al halo | 439 / 7 | 441 / 8 | 442 / 11 | 444 / 10 | 442 / 12 |
| Fuga a la falange | 401 / 33 | 413 / 36 | 414 / 38 | 413 / 45 | 416 / 48 |
| Fuga a ambos | 420 / 25 | 433 / 33 | 435 / 36 | 433 / 42 | 433 / 48 |
| Del halo a la falange | 345 / 101 | 333 / 144 | 332 / 135 | 333 / 164 | 331 / 147 |
| De la falange al halo | 301 / 6 | 324 / 5 | 328 / 7 | 325 / 6 | 329 / 8 |
| Contraste reducido | 438 / 7 | 445 / 13 | 449 / 13 | 449 / 16 | 446 / 17 |
| Ruido | 447 / 8 | 452 / 6 | 455 / 6 | 455 / 7 | 450 / 13 |
| Contraste reducido y ruido | 423 / 7 | 434 / 13 | 435 / 14 | 437 / 16 | 437 / 18 |
| Deriva global | 441 / 8 | 456 / 6 | 459 / 6 | 455 / 8 | 457 / 14 |
| Gradiente de color | 395 / 30 | 398 / 42 | 397 / 39 | 398 / 43 | 401 / 42 |
| Destello | 394 / 14 | 389 / 17 | 388 / 17 | 390 / 19 | 387 / 21 |
| Giro | 437 / 7 | 445 / 6 | 445 / 6 | 446 / 7 | 443 / 13 |
| Destello y giro | 389 / 14 | 380 / 14 | 384 / 15 | 381 / 17 | 383 / 18 |
| Oclusión marcada | 292 / 96 | 276 / 77 | 276 / 98 | 276 / 82 | 276 / 117 |
| Oclusión sin aviso | 252 / 124 | 244 / 101 | 247 / 132 | 244 / 109 | 249 / 159 |
| Contraste 25 % | 419 / 13 | 414 / 15 | 414 / 16 | 415 / 19 | 414 / 20 |
| Contraste 25 % y ruido | 401 / 13 | 392 / 17 | 394 / 16 | 392 / 22 | 393 / 25 |
| Contraste decreciente | 432 / 52 | 437 / 72 | 439 / 65 | 436 / 78 | 439 / 89 |
| Contraste 50 % y verde bajo | 417 / 35 | 414 / 44 | 417 / 42 | 415 / 54 | 412 / 60 |
| Verde central tardío hacia arriba | 451 / 7 | 456 / 6 | 460 / 6 | 455 / 6 | 456 / 9 |
| Verde central tardío hacia abajo | 445 / 10 | 455 / 18 | 455 / 20 | 454 / 20 | 454 / 26 |
| Cola congelada | 464 / 15 | 451 / 14 | 458 / 13 | 452 / 22 | 453 / 20 |

## Ejecución y costes

Cuatro tareas de Google Cloud Run con una NVIDIA L4 cada una entrenaron ocho redes en dos regiones. El máximo de 4 entrenamientos simultáneos duró 165,7 segundos. Se completaron 25.600 pasos y 2.457.600 presentaciones de entrenamiento con repetición. Estas cifras excluyen los pases auxiliares para estimar sensibilidad. La mayor diferencia absoluta de la pérdida seleccionada al recalcularla en CPU fue 7.5e-06.

La estimación por ejecución y compilación fue de USD 0,3418. Incluida la espera desde la solicitud alcanza USD 0,4652, con USD 27,6140 acumulados desde el ciclo 77 sobre el límite de USD 100. Son estimaciones con las tarifas de trabajo de la serie, sujetas a la facturación final. Se verificó la eliminación de los dos trabajos, dos depósitos, dos cuentas de servicio temporales y un repositorio de imagen. [Cierre.json](Cierre.json) documenta el recuento de servicios y asignaciones de cuentas de servicio antes y después del piloto.

El segundo control de solo lectura confirmó los mismos 37 servicios y cuatro asignaciones incondicionales de cuentas de servicio antes y después del piloto. Se retiró la asignación temporal de Artifact Registry. No quedaron depósitos del piloto.

## Qué se aprendió

La rama regional logró 64 separaciones con acierto entre los 178 pares cercanos al umbral frente a 54 con el comparador histórico y 61 con la nueva rama global. En los 284 controles de la frontera mantuvo los mismos cuatro casos con probabilidad de cruce superior al 90 %. En el total de 1.053 controles originales bajó de ocho a seis sin añadir casos. La combinación de corrección regional y pérdida adicional logró 70 separaciones con acierto, a costa de ocho controles altos nuevos y dos retirados en el panel completo.

La aparente ventaja en número de aciertos tiene límites. La rama regional subió de 441 a 459 aciertos entre 862 cruces, mientras el error absoluto medio empeoró de 0,740 a 0,760 s. Frente a su propio reloj sin corrección ganó cuatro aciertos. Con contraste decreciente subió de 52 a 65 controles altos respecto al comparador de 250. Estos resultados desaconsejan sustituir el lector de forma general.

Al igualar las últimas 16 ventanas desapareció prácticamente la separación media. En 158 de los 178 pares las primeras 22 ventanas ya eran idénticas. Al igualar solo las últimas ocho se invirtió la diferencia media. La región externa parece aportar información, pero contiene ocho zonas y la región central cinco. El contraste no aísla el efecto de la localización del efecto de la cantidad de tejido que se modificó.

## Análisis posterior del desplazamiento

Después de observar el cambio máximo en la mezcla, [mezcla252.py](mezcla252.py) separó los perfiles con y sin cruce y volvió a calcular las fechas sobre la entrada original. Los [resultados](Mezcla.json) son exploratorios. En la rama regional, los 14 desplazamientos de al menos medio segundo pertenecían a controles. Entre los 357 cruces con probabilidad superior al 90 % la mayor variación fue de 0,0152 s. Usar la probabilidad corregida y conservar la fecha del reloj original dio los mismos 268 aciertos en ese subgrupo.

La auditoría coteja los tensores del reloj entre los cuatro brazos de cada semilla. Coincidieron exactamente, con selección en los pasos 1.800 y 2.000. La equivalencia se aplica a los cuatro brazos de 252. Las diferencias con 250 también recogen cambios de entrenamiento. Las observaciones en estas matrices de desarrollo no acreditan un aumento de cobertura ni la ausencia de falsos positivos en videos reales.
