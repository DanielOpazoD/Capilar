# Capilar 242 · Perturbaciones del verde y referencias simultáneas

¿Se puede reconocer una estimación inestable sin repetir el análisis de cada toma? ¿Ayuda conservar los dos testigos de iluminación por separado? ¿Se distingue la cercanía al color de reposo de una detención prematura? Estas preguntas se estudiaron antes del criterio de admisión que decide si se informa una cifra.

## Diseño y límites

Se reutilizó [el banco de desarrollo](matrices.json) de 236 con 6.285 secuencias sintéticas para entrenar y 1.915 para seleccionar los pesos. Cada secuencia aporta 38 ventanas de 92 entradas. Las 44 columnas de etiqueta quedan fuera de la inferencia. Se cotejó el contenido de la matriz con sus huellas históricas. El entrenamiento en Google Cloud recibió dos módulos Python, las dependencias y ese banco. Los videos reales, las campañas de examen y la reserva 2.1.5 quedaron excluidos.

Se entrenaron dos inicializaciones de cada familia con las mismas semillas de muestreo, el mismo tronco recurrente bidireccional y la corrección anatómica de 236. Las 13 zonas se apoyan en vecinas próximas y de buena calidad frente a anomalías locales o destellos. Oclusión, rotación de zonas y variación especular forman parte de los cuatro brazos. Los pares de cruce y control comparten los parámetros de perturbación. Una trayectoria de exposición idéntica puede tener un efecto diferente sobre cada perfil.

| Familia | Deriva verde aumentada | Contrastes paralelos y fuga aumentada | Redes |
|---|---|---|---|
| 0 · Control | Ausente | Ausentes | 0 y 1 |
| 1 · Verde | Presente | Ausentes | 2 y 3 |
| 2 · Referencias | Ausente | Presentes | 4 y 5 |
| 3 · Ambas | Presente | Presentes | 6 y 7 |

El primer factor simula rampas y pulsos de verde del pulpejo con posible gradiente espacial. El segundo conserva el contraste del parche con el halo, la falange, la corona externa y los vecinos por cuatro vías simultáneas. La referencia media conserva pesos fijos. El cambio de testigo se simula transfiriendo una fracción de la cromaticidad del pulpejo hacia una de las referencias y, en algunos casos, progresivamente hacia la otra. Se incluye deriva espacial no uniforme. El segundo factor prueba conjuntamente representación y aumentos. El diseño deja abierto cuánto aportaría cada cambio aislado.

Con los contrastes paralelos, sumar un vector RGB idéntico a cada zona y referencia deja invariantes las entradas relativas. Es una propiedad matemática limitada a la representación de cuatro veces el logaritmo de la intensidad relativa. La saturación y el procesamiento de una cámara real pueden romperla. Las perturbaciones del verde se aplican directamente sobre los perfiles y mantienen el gradiente registrado. Esto permite aislar la intervención y deja pendiente reproducir toda la cadena óptica. Tampoco se puede asumir que un cambio de verde real sea siempre un artefacto.

## Cómo leer el resultado

[El módulo de inferencia](../inferir242.py) admite un lote de forma `[n,38,92]`. La salida `infer(x)` conserva las 156 columnas de 236 para las cuatro familias. `detalle(x)` añade dos columnas, y `individuos(x)` entrega las 158 columnas para las ocho redes antes de promediar semillas. Las predicciones son retrospectivas.

| Índices desde cero | Salida |
|---|---|
| 0 a 37 | Masa de probabilidad por intervalo con centro 0,375 + 0,25 × índice, en segundos |
| 38 | Probabilidad de ausencia de cruce durante el periodo estudiado |
| 39 y 40 | Probabilidades de cruce con error menor de 0,5 y 1 s |
| 41 | Probabilidad auxiliar de detención según las etiquetas históricas |
| 42 a 155 | Tres cuantiles del déficit óptico por ventana |
| 156 | Probabilidad conjunta de cruce y meseta recuperada al cierre |
| 157 | Estimación de sensibilidad a una intervención sobre el verde |

**Meseta.** Una secuencia positiva debe tener un cruce verdadero, un déficit óptico final de valor absoluto ≤5 % de la amplitud y un rango ≤2 % entre los cinco últimos valores. Se trata de una definición experimental de estabilidad durante un segundo. Se supervisa solo cuando está disponible la curva sintética de referencia. La probabilidad conjunta queda acotada por la probabilidad de cruce. Una recuperación que sigue progresando después del cruce puede quedar fuera de esta definición. La detención se sigue entrenando con la etiqueta histórica y una pérdida binaria independiente.

**Sensibilidad.** Durante cada paso se toma un subconjunto de 12 perfiles de la parte libre del lote, se desactiva el descarte aleatorio y se calcula la respuesta de la propia red ante dos cambios de signo contrario. Se añade exclusivamente al verde de las 13 zonas una rampa de amplitud ±0,12 en la representación logarítmica, centrada a los 4 s y suavizada en 0,85 s. La variable a predecir es la media de las dos distancias de variación total respecto de la distribución original de 39 categorías. Incluye cambios de tiempo y de probabilidad de cruce. La cabeza auxiliar recibe características sin gradiente hacia el reloj. Una salida alta anticipa sensibilidad al ensayo. Su utilidad requiere contrastarla con la intervención directa, porque la propia red cambia durante el entrenamiento.

## Comprobaciones reproducibles

Desde esta carpeta se pueden ejecutar `python -B pruebas242.py` y `python -B auditar.py`. La primera orden requiere NumPy y PyTorch y verifica doce propiedades sin pesos. La segunda verifica el paquete con Python y aserciones activas usando la copia local de los resultados históricos. Se necesitan la carpeta nube y los dos módulos train242.py e inferir242.py en su carpeta superior. Los programas de evaluación siguientes aceptan `--banco` con la ubicación de la matriz histórica identificada en el manifiesto.

- [comprobar.py](comprobar.py) reproduce en CPU la pérdida usada para seleccionar los ocho estados de la red, verifica sus huellas y prueba la permutación de lotes y la sensibilidad temporal.
- [estres.py](estres.py) calcula las predicciones en 25 condiciones, incluidas seis nuevas intervenciones del verde y las 19 condiciones de [236](Estres236.json).
- [comparar236.py](comparar236.py) requiere las ocho redes originales de 236 y las vuelve a ejecutar sobre los mismos perfiles sin perturbación y las seis intervenciones nuevas. Se cotejan los resultados originales antes de comparar la caída de rendimiento.

El entrenamiento distribuido usa [entrenar242.py](entrenar242.py), [train242.py](../train242.py) y [Dockerfile](Dockerfile). Los dos grupos de dos tareas procesan una red por vez por GPU. Los pesos se seleccionan por la pérdida de cruce y distribución temporal en las mismas secuencias que se describen a continuación.

## Resultados de selección

Los 862 cruces incluyen 478 rellenos de 6 a menos de 8 segundos. Hay 1.053 controles, incluidos 589 de detención. El T90 condicional se calcula como la media temporal de los 38 intervalos dado el cruce, incluso si la probabilidad de cruce es muy baja. El recuento de controles con probabilidad de cruce superior al 90 % permite detectar un riesgo previo a la regla de admisión. Este umbral exploratorio es distinto del 90 % de recuperación del color.

| Familia | Error absoluto medio (s) | Aciertos <0,5 s de 862 | Aciertos de 6 a <8 s de 478 | Brier de cruce | Controles altos de 1.053 | Nuevos / retirados frente a 0 |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0,718 | 452 | 308 | 0,1235 | 10 | 0 / 0 |
| 1 | 0,719 | 465 | 301 | 0,1304 | 7 | 3 / 6 |
| 2 | 0,785 | 460 | 296 | 0,1331 | 2 | 1 / 9 |
| 3 | 0,756 | 448 | 301 | 0,1442 | 7 | 5 / 8 |

Estas perturbaciones se repiten sobre las mismas secuencias. Las parejas de cifras muestran **aciertos con error <0,5 s / controles altos**. La última columna incluye las predicciones de la familia combinada histórica con el mismo tratamiento de los datos.

| Condición | Control | Verde | Referencias | Ambas | Ambas en 236 |
|---|---:|---:|---:|---:|---:|
| Original | 452 / 10 | 465 / 7 | 460 / 2 | 448 / 7 | 453 / 6 |
| Aumento del verde | 337 / 1 | 407 / 1 | 360 / 0 | 415 / 3 | 326 / 1 |
| Descenso del verde | 303 / 176 | 438 / 23 | 394 / 92 | 410 / 34 | 383 / 153 |
| Pulso verde central | 445 / 10 | 450 / 7 | 447 / 5 | 443 / 10 | 435 / 6 |
| Verde en el halo | 450 / 11 | 430 / 3 | 450 / 9 | 448 / 9 | 453 / 15 |
| Verde en la falange | 439 / 28 | 475 / 11 | 421 / 50 | 406 / 35 | 411 / 94 |
| Verde y cambio de testigo | 372 / 2 | 425 / 3 | 377 / 0 | 428 / 4 | 407 / 3 |
| Cuantización | 447 / 14 | 462 / 5 | 419 / 6 | 416 / 11 | 423 / 15 |
| Ventana repetida | 451 / 11 | 465 / 7 | 465 / 2 | 448 / 7 | 456 / 6 |
| Cuantización y repetición | 453 / 13 | 461 / 5 | 420 / 6 | 420 / 10 | 420 / 13 |
| Fuga al halo | 436 / 7 | 423 / 2 | 455 / 2 | 446 / 6 | 450 / 8 |
| Fuga a la falange | 441 / 12 | 456 / 8 | 465 / 6 | 428 / 13 | 440 / 5 |
| Fuga a ambos | 433 / 9 | 432 / 6 | 445 / 6 | 403 / 11 | 430 / 20 |
| Del halo a la falange | 430 / 21 | 431 / 12 | 438 / 5 | 418 / 9 | 373 / 32 |
| De la falange al halo | 412 / 4 | 419 / 3 | 455 / 2 | 439 / 5 | 426 / 2 |
| Contraste reducido | 409 / 7 | 411 / 5 | 439 / 5 | 423 / 8 | 437 / 11 |
| Ruido | 443 / 13 | 474 / 8 | 455 / 2 | 443 / 7 | 444 / 8 |
| Contraste reducido y ruido | 410 / 6 | 405 / 5 | 439 / 5 | 409 / 9 | 432 / 10 |
| Deriva global | 253 / 139 | 255 / 100 | 460 / 2 | 448 / 7 | 453 / 6 |
| Gradiente de color | 448 / 15 | 456 / 7 | 417 / 9 | 425 / 17 | 399 / 21 |
| Destello | 386 / 22 | 378 / 10 | 389 / 14 | 367 / 17 | 384 / 18 |
| Giro | 449 / 10 | 456 / 6 | 450 / 3 | 450 / 5 | 436 / 6 |
| Destello y giro | 374 / 20 | 372 / 7 | 373 / 10 | 360 / 14 | 378 / 14 |
| Oclusión marcada | 346 / 43 | 347 / 34 | 260 / 61 | 234 / 80 | 276 / 86 |
| Oclusión sin aviso | 305 / 57 | 301 / 51 | 216 / 102 | 208 / 109 | 229 / 134 |

## ¿Qué mide la cabeza de sensibilidad?

Se compara la estimación con la intervención directa en cada red y luego se promedian las dos semillas. Los cuartiles ordenan los 1.915 perfiles según la sensibilidad **predicha**. Las columnas inferior y superior muestran el cambio efectivamente medido en esos grupos. La referencia constante para el error cuadrático medio (ECM) es la sensibilidad media observada del mismo conjunto. Cuanto menor es el ECM, mejor.

| Familia | Predicha | Observada | Correlación | ECM | ECM constante | Cuartil inferior | Cuartil superior |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0,269 | 0,270 | 0,974 | 0,00265 | 0,05013 | 0,024 | 0,565 |
| 1 | 0,124 | 0,127 | 0,952 | 0,00116 | 0,01214 | 0,014 | 0,281 |
| 2 | 0,229 | 0,222 | 0,962 | 0,00220 | 0,02859 | 0,032 | 0,444 |
| 3 | 0,125 | 0,120 | 0,931 | 0,00102 | 0,00740 | 0,021 | 0,229 |

## Meseta, detención y cruce

Hay 583 mesetas según la definición experimental entre las 1.819 curvas conocidas. Las 96 sin curva se excluyen de ese cálculo. El Brier de asignar siempre la proporción observada de mesetas sería 0,2178. El análisis de la etiqueta de detención abarca las 1.915 secuencias. Las dos columnas centrales cuentan predicciones de meseta superiores al 90 % que coinciden con la etiqueta y las que no coinciden. La última identifica las detenciones que la red considera cruces con alta probabilidad.

| Familia | Brier de meseta | Mesetas altas correctas de 583 | Mesetas altas incorrectas de 1.236 | Brier de detención | Cruce alto en 589 detenciones |
|---|---:|---:|---:|---:|---:|
| 0 | 0,1267 | 149 | 3 | 0,1544 | 10 |
| 1 | 0,1350 | 128 | 6 | 0,1602 | 7 |
| 2 | 0,1339 | 141 | 3 | 0,1584 | 2 |
| 3 | 0,1426 | 135 | 12 | 0,1661 | 7 |

## Ejecución y costes

Cuatro tareas de Google Cloud Run, con una NVIDIA L4 cada una en dos regiones, entrenaron ocho redes. El máximo de 4 entrenamientos simultáneos duró 131,5 segundos. Se completaron 25.600 pasos y 2.457.600 presentaciones de entrenamiento con repetición. Estas cifras excluyen los pases auxiliares para estimar sensibilidad. La mayor diferencia absoluta de la pérdida seleccionada al recalcularla en CPU fue 2e-05.

La estimación por ejecución y compilación fue de USD 0,3030. Al contar la espera desde la solicitud llegó a USD 0,4347, con USD 26,7188 acumulados desde el ciclo 77 sobre el límite de USD 100. Son estimaciones con las tarifas de trabajo de la serie, sujetas al cierre de facturación. Se verificó la eliminación de los dos trabajos, dos depósitos, dos cuentas de servicio temporales y un repositorio de imagen, junto con la restauración de servicios y permisos.

[La comprobación de cierre](Cierre.json) resume una segunda consulta de solo lectura al proyecto. El primer paso de restauración dejó pendiente una asignación explícita del rol de agente de Artifact Registry. La etapa siguiente la retiró a las 02:41:44 UTC del 22 de diciembre de 2026. A las 02:41:56 UTC se verificó la igualdad de los conjuntos de servicios y de asignaciones incondicionales de cuentas de servicio. La segunda consulta confirmó los mismos 37 servicios, las mismas cuatro asignaciones, ninguna asignación temporal restante y cero depósitos del piloto. La retirada de los trabajos, el repositorio y las cuentas de servicio se comprobó antes de restablecer los servicios.

## Decisión

La dirección del cambio de verde importa. Al reducirlo, la familia 1 pasó de 303 a 438 aciertos frente a la 0. Su desplazamiento medio absoluto con respecto a su propio resultado original bajó de 0,633 a 0,307 s. Aunque los controles altos pasaron de 176 a 23, hubo uno nuevo y 154 retirados. En la entrada original, esa familia ganó 13 aciertos y perdió siete en el tramo de 6 a menos de 8 s. El error absoluto medio global apenas cambió.

La familia 2 mantuvo sus resultados ante una deriva uniforme y respondió mejor al intercambio de referencia que la combinación anterior de 236. Con oclusión marcada bajó a 260 aciertos frente a los 346 del control de 242. La familia 3 fue la menos sensible a la rampa de verde y aun así produjo más controles altos que la familia 1 en el descenso. Una predicción estable puede ser errónea.

Conviene conservar los especialistas para comparar su comportamiento con la intervención directa. Las correlaciones de sensibilidad miden la capacidad de anticipar una respuesta de la propia red ante la perturbación definida. No estiman la certeza del T90 ni la calibración en otras cámaras. Ninguna de estas comparaciones internas demuestra por sí sola una mejora de cobertura o ausencia de falsos positivos nuevos en el lector.
