# Capilar 282 · Cómo recuperar el nivel absoluto sin borrar diferencias entre curvas

**La combinación corrigió gran parte del error común. Su señal bruta todavía introdujo tres falsas alarmas nuevas.** En las ventanas donde ya se observaba una diferencia entre los perfiles, el error cuadrático del punto medio bajó de 12,78 a 8,06 puntos porcentuales al cuadrado. El error de separación subió de 3,18 a 4,69. El balance fue favorable en esas ventanas. En toda la banda del 80 al 98 %, el error cuadrático aumentó y el error absoluto bajó ligeramente.

En la selección de la campaña 143 la familia 3 pasó de 423 a 442 fechas acertadas de 862 y de 299 a 310 en 478 recuperaciones de 6 a menos de 8 segundos. Su probabilidad de cruce superó 0,90 en ocho controles frente a catorce en la familia 0. Se eliminaron nueve casos y aparecieron tres nuevos. Ninguna variante reúne por sí sola la condición de conservar las identidades de los controles sin señales falsas nuevas.

El [protocolo](Protocolo.md), las [métricas](estres.py), la [descomposición de errores](descomponer.py) y la [referencia anterior](Referencia.json) se registraron en 5cec07e0 antes del entrenamiento en L4. Se entrenó con 5.709 perfiles sintéticos y se evaluó en 1.915 de la campaña 143. Esta campaña también seleccionó los pasos de cada red, por lo que los resultados describen el desarrollo y carecen de validación independiente.

## Dos referencias para juzgar el cambio

La familia 0 de 276 es la referencia original sin aprendizaje de contraste. La familia 1 de 276 ya aprendía a preservar la diferencia entre recuperación y detención. El experimento 282 repite esta última como control y agrega dos formas de reforzar la medición del déficit. Una enseña el punto medio de cada par. La otra enseña el nivel individual de todas las tomas con curva válida. Ambas usan una pérdida de Bregman con cuatro veces más curvatura en el intervalo de recuperación del 80 al 98 %.

| Familia | Error en 80–98 % | Sesgo en 80–98 % | Error de punto medio en pares | Error de semidiferencia en pares | Fechas acertadas / 862 | Controles altos / 1.053 |
|---|---:|---:|---:|---:|---:|---:|
| 276 · Original | 0,03540 | 0,00821 | 8,49 | 5,41 | 421 | 7 |
| 276 · Contraste | 0,03645 | 0,01035 | 12,78 | 3,18 | 423 | 14 |

El error y sesgo de nivel se expresan en fracción de déficit. Un valor 0,01 corresponde a un punto porcentual. El punto medio y la semidiferencia se miden en puntos porcentuales al cuadrado sobre las 7.403 ventanas con divergencia canónica y perfiles distinguibles.

## Nivel absoluto entre el 80 y el 98 % de recuperación

En 31.079 ventanas de esta banda se comparan el error absoluto, el sesgo, la desviación predictiva, el Brier del estado de recuperación ≥90 % y la cobertura del intervalo nominal del 80 %. El sesgo positivo indica que el modelo estima más recuperación pendiente de la que existe en la simulación.

| Familia | Error absoluto | Sesgo | Desviación | Brier | Cobertura |
|---|---:|---:|---:|---:|---:|
| 0 · Contraste | 0,03645 | 0,01035 | 0,05531 | 0,14026 | 88,2 % |
| 1 · Punto medio | 0,03579 | 0,00993 | 0,05136 | 0,14088 | 86,9 % |
| 2 · Individual | 0,03577 | 0,00856 | 0,04988 | 0,14187 | 85,4 % |
| 3 · Ambos | 0,03570 | 0,00794 | 0,04685 | 0,14218 | 84,1 % |

## Separación de curvas y error compartido

El control y el cruce de un mismo par pueden desplazarse juntos incluso si la diferencia entre ambos está bien estimada. Se descompone el error cuadrático de las dos trayectorias en el del punto medio y el de la semidiferencia. Se destacan las 2.851 ventanas difíciles en las que el control tiene déficit superior a 0,10 y hasta 0,12.

| Familia | Punto medio | Semidiferencia | Total | Parte común | Parte común en difíciles |
|---|---:|---:|---:|---:|---:|
| 0 · Contraste | 12,78 | 3,18 | 15,96 | 80,1 % | 87,2 % |
| 1 · Punto medio | 7,84 | 4,98 | 12,82 | 61,2 % | 77,4 % |
| 2 · Individual | 9,98 | 3,76 | 13,74 | 72,6 % | 81,3 % |
| 3 · Ambos | 8,06 | 4,69 | 12,75 | 63,2 % | 76,6 % |

La siguiente tabla parte de los 480 pares. Antes de diferenciarse, sus déficits canónicos coincidían en 10.772 ventanas. En 65 ya diferían sin que los perfiles acumulados pudieran distinguirse. Las ventanas restantes son las 7.403 activas. La columna de brecha recuperada compara la suma de las diferencias estimadas y verdaderas. El primer segundo incluye las cuatro primeras ventanas activas por par.

| Familia | Error antes | Error activo | Signo correcto | Brecha recuperada | Primer segundo | Difíciles |
|---|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 0,00770 | 0,02524 | 93,7 % | 69,5 % | 77,5 % | 69,8 % |
| 1 · Punto medio | 0,01131 | 0,03299 | 90,1 % | 57,5 % | 58,7 % | 61,2 % |
| 2 · Individual | 0,00828 | 0,02783 | 92,6 % | 69,1 % | 79,7 % | 69,2 % |
| 3 · Ambos | 0,01170 | 0,03177 | 90,5 % | 59,8 % | 60,0 % | 61,9 % |

### Efectos emparejados en 96 manos de 6 a menos de 8 segundos

Se promedian las diferencias por mano y se remuestrean manos completas 4.096 veces. Los intervalos percentiles del 95 % describen variación dentro de la selección, sin reflejar variación por reentrenamiento. Las medidas del punto medio y la semidiferencia de esta tabla se expresan en fracción al cuadrado e incluyen diferencias canónicas todavía invisibles.

| Factor | Error de nivel | Sesgo de nivel | Error de punto medio | Error de semidiferencia |
|---|---:|---:|---:|---:|
| Punto medio | -0,00055 [-0,00160 a 0,00050] | 0,00187 [0,00052 a 0,00323] | -0,00019 [-0,00028 a -0,00010] | 0,00011 [0,00008 a 0,00015] |
| Individual | -0,00046 [-0,00109 a 0,00021] | -0,00167 [-0,00257 a -0,00079] | -0,00007 [-0,00013 a -0,00001] | 0,00002 [0,00001 a 0,00003] |
| Interacción | -0,00079 [-0,00220 a 0,00057] | -0,00650 [-0,00802 a -0,00495] | 0,00004 [-0,00007 a 0,00014] | -0,00005 [-0,00007 a -0,00003] |
| Ambos frente a contraste | -0,00100 [-0,00243 a 0,00038] | 0,00020 [-0,00170 a 0,00214] | -0,00026 [-0,00039 a -0,00014] | 0,00013 [0,00009 a 0,00017] |

## Marcadores basados en el prefijo del perfil

Se usa el Brier, donde menor es mejor. La referencia conoce la prevalencia por instante en esta selección. La rama de marcadores no entra en el reloj. Las familias con idéntica semilla y paso pueden compartir los marcadores. Esta restricción temporal se verifica en el perfil ya extraído, sin establecer causalidad en el seguimiento previo del video.

| Familia | Ya cruzó | Cruzó en el último segundo | Casi plano sin cruce |
|---|---:|---:|---:|
| Prevalencia por tiempo | 0,12447 | 0,04306 | 0,10721 |
| 0 · Contraste | 0,08430 | 0,03862 | 0,08096 |
| 1 · Punto medio | 0,08567 | 0,03930 | 0,08274 |
| 2 · Individual | 0,08340 | 0,03855 | 0,08203 |
| 3 · Ambos | 0,08253 | 0,03788 | 0,08013 |

## Déficit canónico

Se evalúan 1.819 trayectorias. El déficit expresa la fracción de recuperación pendiente. Un error de 0,01 equivale a un punto porcentual. La zona de interés comprende 9.562 ventanas con déficit simulado entre 0,08 y 0,12. El Brier mide el error cuadrático de la probabilidad de haber recuperado al menos el 90 % en esa ventana. La cobertura indica cuántos valores de referencia quedaron dentro del intervalo predictivo nominal del 80 %.

| Familia | Error absoluto global | Error cerca del 90 % | Sesgo cerca del 90 % | Desviación predicha cerca del 90 % | Brier cerca del 90 % | Cobertura cerca del 90 % | Cobertura global |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 0,0506 | 0,0355 | 0,0128 | 0,0534 | 0,2303 | 90,3 % | 84,5 % |
| 1 · Punto medio | 0,0496 | 0,0296 | 0,0136 | 0,0498 | 0,2139 | 89,6 % | 83,2 % |
| 2 · Individual | 0,0485 | 0,0324 | 0,0104 | 0,0487 | 0,2302 | 87,2 % | 82,5 % |
| 3 · Ambos | 0,0483 | 0,0303 | 0,0101 | 0,0456 | 0,2316 | 87,0 % | 79,8 % |

## Vistas de la misma mano

Se estudian 96 manos con T90 de 6 a menos de 8 s, cada una con cuatro recuperaciones y cuatro controles. Diferencia entre vistas mide cuánto cambia el déficit predicho cuando se cambia iluminación y movimiento. El desplazamiento de fecha aísla el cambio de movimiento con la misma condición de luz. Las dos columnas de error comparan las predicciones contra los valores simulados.

| Familia | Diferencia entre vistas | Error de déficit | Desplazamiento (s) | Error de fecha (s) | Aciertos / 384 | Orden correcto / 384 | Cobertura |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 0,0304 | 0,0371 | 0,2926 | 0,4355 | 250 | 373 | 87,8 % |
| 1 · Punto medio | 0,0294 | 0,0343 | 0,2867 | 0,4334 | 250 | 367 | 89,3 % |
| 2 · Individual | 0,0299 | 0,0349 | 0,3316 | 0,4273 | 257 | 365 | 87,1 % |
| 3 · Ambos | 0,0313 | 0,0339 | 0,3029 | 0,4274 | 258 | 369 | 84,4 % |

### Contrastes por mano

Los valores muestran diferencia media e intervalo percentil del 95 % al remuestrear manos completas. Una reducción de las discrepancias solo es favorable si se conserva la precisión contra la verdad simulada.

| Factor | Diferencia entre vistas | Error de déficit | Desplazamiento (s) | Error de fecha (s) |
|---|---:|---:|---:|---:|
| Punto medio | 0,00020 [-0,00094 a 0,00140] | -0,00188 [-0,00317 a -0,00055] | -0,01736 [-0,03328 a -0,00123] | -0,00097 [-0,01946 a 0,01762] |
| Individual | 0,00069 [-0,00031 a 0,00178] | -0,00129 [-0,00219 a -0,00038] | 0,02759 [0,00956 a 0,04481] | -0,00707 [-0,02223 a 0,00827] |
| Interacción | 0,00240 [0,00052 a 0,00437] | 0,00180 [-0,00032 a 0,00397] | -0,02281 [-0,05910 a 0,01244] | 0,00211 [-0,03351 a 0,03610] |
| Ambos frente a contraste | 0,00089 [-0,00103 a 0,00294] | -0,00317 [-0,00497 a -0,00127] | 0,01022 [-0,01702 a 0,03654] | -0,00805 [-0,03455 a 0,01876] |

## Riesgo de error compartido

La columna de independencia indica qué frecuencia de coincidencias se esperaría si los errores de ambas vistas fueran independientes dentro de cada tipo de comparación. El valor constante es el Brier de predecir siempre la prevalencia observada en esta misma muestra. Un Brier menor es favorable. El área bajo la curva ROC (AUC) mide la capacidad para ordenar por riesgo. Las dos últimas columnas muestran la frecuencia real en las vistas del cuartil de riesgo predicho menor y mayor. Las dos vistas de un par comparten el desenlace y cuentan por igual.

### Ambas fechas se desvían más de 0,5 s en la misma dirección, 192 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 16,1 % | 5,7 % | 21,9 % | 0,1258 | 0,1354 | 0,724 | 4,2 % | 29,2 % |
| 1 · Punto medio | 19,3 % | 6,0 % | 23,1 % | 0,1632 | 0,1556 | 0,563 | 9,4 % | 24,0 % |
| 2 · Individual | 16,1 % | 5,0 % | 18,7 % | 0,1406 | 0,1354 | 0,579 | 7,3 % | 20,8 % |
| 3 · Ambos | 15,1 % | 5,3 % | 15,3 % | 0,1256 | 0,1282 | 0,661 | 7,3 % | 25,0 % |

### Ambas vistas se equivocan en la decisión de cruce al umbral 0,50, 384 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 5,2 % | 2,2 % | 6,8 % | 0,0475 | 0,0494 | 0,791 | 0,5 % | 14,1 % |
| 1 · Punto medio | 6,0 % | 3,2 % | 6,1 % | 0,0540 | 0,0563 | 0,764 | 0,0 % | 15,1 % |
| 2 · Individual | 5,2 % | 2,2 % | 6,3 % | 0,0476 | 0,0494 | 0,793 | 0,0 % | 12,0 % |
| 3 · Ambos | 4,4 % | 2,4 % | 3,7 % | 0,0414 | 0,0423 | 0,768 | 0,0 % | 10,9 % |

### Ambas vistas tienen sesgo final superior a 0,02 en la misma dirección, 384 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 23,2 % | 14,9 % | 24,2 % | 0,1636 | 0,1781 | 0,699 | 5,2 % | 41,7 % |
| 1 · Punto medio | 31,8 % | 20,7 % | 28,4 % | 0,1957 | 0,2168 | 0,704 | 8,9 % | 50,0 % |
| 2 · Individual | 25,8 % | 16,3 % | 23,7 % | 0,1737 | 0,1913 | 0,705 | 8,9 % | 45,3 % |
| 3 · Ambos | 26,0 % | 16,2 % | 21,3 % | 0,1738 | 0,1926 | 0,718 | 9,9 % | 45,8 % |

## Reloj y detección de detenciones

Los aciertos en la selección completa requieren error absoluto inferior a 0,5 s. Se calcula la fecha condicionada al cruce incluso si el modelo le asigna baja probabilidad. El orden correcto exige más probabilidad de cruce para el positivo que para su control.

| Familia | Aciertos / 862 | Error medio (s) | Aciertos / 478 | Error en 6–8 s | Brier de cruce | Brier de detención | Orden / 480 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 423 | 0,805 | 299 | 0,477 | 0,1410 | 0,1623 | 457 |
| 1 · Punto medio | 432 | 0,789 | 300 | 0,465 | 0,1427 | 0,1668 | 448 |
| 2 · Individual | 432 | 0,791 | 300 | 0,477 | 0,1409 | 0,1627 | 445 |
| 3 · Ambos | 442 | 0,772 | 310 | 0,471 | 0,1383 | 0,1633 | 448 |

### Balance de señales fuertes

Se usa probabilidad bruta de cruce mayor de 0,90 en 862 eventos y 1.053 controles. Los cambios por identidad se comparan con la familia 0. Los aciertos altos también cumplen la tolerancia de 0,5 s. Estos recuentos se obtienen antes de que la aplicación decida si informa una cifra.

| Familia | Cruces altos | Aciertos altos | Ganados | Perdidos | Controles altos | Nuevos | Retirados |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 326 | 221 | 0 | 0 | 14 | 0 | 0 |
| 1 · Punto medio | 252 | 166 | 20 | 75 | 5 | 1 | 10 |
| 2 · Individual | 360 | 238 | 50 | 33 | 13 | 4 | 5 |
| 3 · Ambos | 324 | 215 | 30 | 36 | 8 | 3 | 9 |

### Cambios frente al control original sin contraste de 276

Este segundo balance mantiene la referencia inicial de siete controles con señal elevada. Los cambios se cuentan por identidad de la toma. Un saldo similar puede contener controles falsamente señalados por primera vez.

| Familia | Aciertos altos | Ganados | Perdidos | Controles altos | Nuevos | Retirados |
|---|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 221 | 25 | 36 | 14 | 8 | 1 |
| 1 · Punto medio | 166 | 15 | 81 | 5 | 2 | 4 |
| 2 · Individual | 238 | 39 | 33 | 13 | 8 | 2 |
| 3 · Ambos | 215 | 21 | 38 | 8 | 3 | 2 |

## ¿Se repite el resultado con ambas inicializaciones?

El [análisis por semilla](Semillas.json) se añadió al protocolo en c4a65d8f. Cada casilla doble sigue el orden de las dos inicializaciones emparejadas entre familias. El error de nivel se mide en puntos porcentuales al cuadrado. La reducción mide cuánto disminuye el error frente a la media de ambos errores individuales por el solo hecho de promediar dos predicciones. No prueba una mejora si las dos semillas son peores que la referencia.

| Familia | Nivel 1 y 2 | Nivel combinado | Reducción | Fechas acertadas 1 y 2 | Aciertos lentos 1 y 2 | Controles altos 1 y 2 |
|---|---:|---:|---:|---:|---:|---:|
| 0 · Contraste | 33,35 / 24,37 | 27,20 | 1,66 | 423 / 423 | 299 / 298 | 12 / 21 |
| 1 · Punto medio | 30,82 / 27,08 | 27,74 | 1,21 | 425 / 422 | 283 / 302 | 6 / 12 |
| 2 · Individual | 30,43 / 27,11 | 26,55 | 2,22 | 436 / 412 | 284 / 293 | 19 / 18 |
| 3 · Ambos | 27,03 / 34,16 | 29,23 | 1,37 | 448 / 411 | 299 / 294 | 19 / 9 |

## Interpretación

Los 71 tensores de cada red de la familia 0 de 282 son idénticos a los de la familia 1 de 276 para la misma inicialización. En las 96 manos completas de selección, el efecto de aplicar ambos refuerzos frente a este control fue una reducción de 2,55 puntos porcentuales al cuadrado en el componente común, con intervalo del 95 % de −3,88 a −1,41. El componente de separación empeoró en 1,32, con intervalo de +0,91 a +1,74. El error de fecha se redujo 0,008 s, con intervalo de −0,035 a +0,019 s. La mejora de fecha de estas manos sigue siendo incierta.

Las 7.403 ventanas de divergencia visible y las 31.079 ventanas con recuperación del 80 al 98 % representan poblaciones distintas. En las primeras, la suma de los dos componentes de error cuadrático bajó de 15,96 a 12,75 puntos porcentuales al cuadrado. En las segundas, la familia 3 redujo el error absoluto de 3,64 a 3,57 puntos porcentuales, pero su error cuadrático subió de 27,20 a 29,23. Sus semillas rindieron de manera desigual. Una acertó 448 fechas y la otra 411. El conjunto acertó 310 fechas lentas frente a 299 y 294 en cada red por separado.

La familia 2 conservó el 69,1 % de la brecha frente al 69,5 % del control, redujo el error cuadrático de nivel y obtuvo 238 aciertos altos frente a 221. También señaló cuatro controles nuevos. La familia 1 redujo las falsas alarmas brutas a cinco a costa de bajar a 166 aciertos altos. Para investigar un mejor equilibrio conviene comprobar en más inicializaciones si el refuerzo individual puede combinarse con una corrección moderada del punto medio. Los indicadores brutos no sustituyen la regla de admisión del programa ni evalúan su cobertura en videos reales.

## Cómputo y trazabilidad

Se completaron 25600 pasos en ocho redes, con 4 GPU NVIDIA L4 simultáneas durante 154,5 s. Cada paso combina 96 perfiles con 24 vistas de contraste. El total fue de 2457600 presentaciones primarias y 614400 vistas de contraste adicionales. Son reutilizaciones de los 5.709 perfiles, sin incrementar el tamaño de la muestra independiente.

El coste de cómputo y construcción estimado por tiempo registrado fue de USD 0,414432. Contando la espera del cliente fue de USD 0,546275. La estimación acumulada desde 77 es de USD 30,225889 de un límite de USD 100. Las estimaciones usan las tasas registradas y no sustituyen la factura ni verifican cómo se imputan los créditos, el almacenamiento residual, el tráfico o los registros.

[Informe de ejecución](Nube.json) · [Cierre de recursos](Cierre.json) · [Pérdidas por red](Entrenamiento.json) · [Verificación CPU](CPU.json) · [Contrastes](Estres.json) · [Descomposición](Partes.json)

Se retiraron los dos trabajos, los dos depósitos, el repositorio de imágenes y las dos cuentas de servicio temporales. La verificación posterior encontró los mismos 37 servicios activos y las mismas cuatro asignaciones no condicionales a cuentas de servicio que antes del piloto.

## Interfaz y reproducción

[El lector](../inferir282.py) recibe únicamente perfiles finitos de forma `[n,38,92]`. La función `juntos(x)` devuelve detalle, curva y riesgo en una sola pasada por red. El orden de familias es contraste, punto medio, individual y ambos. La función `completa(x)` añade un cuarto resultado en la misma pasada. `marcadores(x)` permite leer únicamente ese resultado.

| Resultado | Forma | Contenido |
|---|---|---|
| Detalle | `[n,4,158]` | Distribución por tiempo y diagnósticos auxiliares |
| Curva | `[n,4,38,3]` | Media de déficit, desviación predictiva total, probabilidad de déficit ≤0,10 |
| Riesgo | `[n,4,3]` | Error de fecha compartido, decisión compartida errónea y sesgo final compartido |
| Marcadores | `[n,4,38,3]` | Cruce hasta t, cruce en el último segundo y déficit cercano casi plano sin cruce |

El canal de error de fecha compartido se interpreta condicionado a un cruce simulado verdadero. Las salidas de riesgo se entrenan en pares de recuperaciones lentas y sus controles. Las probabilidades requieren calibración y contraste fuera de esta selección antes de usarse para tomar decisiones.

La función `detalle(x)` entrega solo el primer resultado. En sus índices desde cero, 0–37 son masas de probabilidad de cruce por intervalo de 0,25 s con centros desde 0,375 s, 38 es ausencia de cruce, 39 y 40 son aciertos de cruce con error inferior a 0,5 y 1 s, y 41 es detención. Los índices 42–155 contienen los cuantiles 0,1, 0,5 y 0,9 por ventana de cada normal, promediados entre semillas. No equivalen a los cuantiles de la distribución mezclada. Los índices 156 y 157 representan cruce con meseta final y sensibilidad a una deriva de verde. La función `individuales(x)` devuelve las tres salidas sin combinar las ocho redes.

La [auditoría](auditar.py) funciona con Python estándar, con aserciones activas, esta carpeta y los dos módulos en el directorio superior. Las 27 pruebas unitarias requieren NumPy y PyTorch.

```sh
python -I -S -B auditar.py
python -B pruebas282.py
```

La reconstrucción desde los históricos reprodujo el banco empleado en las GPU byte a byte. Para repetirla y recalcular los contrastes, ejecutar desde esta carpeta. La generación de la referencia también requiere disponer del directorio de 276. La máxima diferencia entre la pérdida del paso elegido en L4 y su reproducción en CPU fue de 0,00001286.

```sh
BASE=../../../build
python -B preparar270.py --build "$BASE" --destino banco282.npz
python -B comprobar.py --banco banco282.npz
python -B referencia.py --banco banco282.npz --anterior ../../Ciclos276
python -B estres.py --banco banco282.npz
python -B descomponer.py --banco banco282.npz
python -B semillas.py --banco banco282.npz
```

Los archivos de datos quedan fuera del repositorio. El [entrenamiento](entrenar282.py) requiere un entorno configurado con GPU, permisos temporales y acceso al archivo de perfiles sintéticos verificado. [La definición de las redes](../train282.py) y la [imagen](Dockerfile) identifican la ejecución realizada.
