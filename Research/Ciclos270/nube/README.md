# Capilar 270 · ¿Cuándo dos vistas coinciden y ambas se equivocan?

El [protocolo](Protocolo.md) y el [evaluador](estres.py) se fijaron en 6bb1632 antes de recibir los pesos. Estos resultados describen la selección sintética 143. Los pasos de entrenamiento también se eligen con esa cohorte.

## Déficit canónico

Se evalúan 1.819 trayectorias. El déficit expresa la fracción de recuperación pendiente. Un error de 0,01 equivale a un punto porcentual. La zona de interés comprende 9.562 ventanas con déficit simulado entre 0,08 y 0,12. El Brier mide el error cuadrático de la probabilidad de haber recuperado al menos el 90 % en esa ventana. La cobertura indica cuántos valores de referencia quedaron dentro del intervalo predictivo nominal del 80 %.

| Familia | Error absoluto global | Error cerca del 90 % | Sesgo cerca del 90 % | Desviación predicha cerca del 90 % | Brier cerca del 90 % | Cobertura cerca del 90 % | Cobertura global |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Marginal | 0,0512 | 0,0326 | 0,0122 | 0,0523 | 0,2290 | 90,6 % | 83,2 % |
| 1 · Temporal | 0,0497 | 0,0317 | 0,0136 | 0,0540 | 0,2253 | 92,6 % | 85,0 % |
| 2 · Vistas | 0,0506 | 0,0306 | 0,0118 | 0,0476 | 0,2244 | 89,6 % | 81,9 % |
| 3 · Combinada | 0,0504 | 0,0305 | 0,0116 | 0,0543 | 0,2323 | 93,2 % | 84,0 % |

## Vistas de la misma mano

Se estudian 96 manos con T90 de 6 a menos de 8 s, cada una con cuatro recuperaciones y cuatro controles. Diferencia entre vistas mide cuánto cambia el déficit predicho cuando se cambia iluminación y movimiento. El desplazamiento de fecha aísla el cambio de movimiento con la misma condición de luz. Las dos columnas de error comparan las predicciones contra los valores simulados.

| Familia | Diferencia entre vistas | Error de déficit | Desplazamiento (s) | Error de fecha (s) | Aciertos / 384 | Orden correcto / 384 | Cobertura |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Marginal | 0,0320 | 0,0367 | 0,3589 | 0,4549 | 247 | 371 | 87,5 % |
| 1 · Temporal | 0,0301 | 0,0365 | 0,3504 | 0,4658 | 243 | 370 | 89,5 % |
| 2 · Vistas | 0,0288 | 0,0363 | 0,2775 | 0,4378 | 249 | 369 | 86,0 % |
| 3 · Combinada | 0,0266 | 0,0355 | 0,3032 | 0,4545 | 250 | 368 | 88,5 % |

### Contrastes por mano

Los valores muestran diferencia media e intervalo percentil del 95 % al remuestrear manos completas. Una reducción de las discrepancias solo es favorable si se conserva la precisión contra la verdad simulada.

| Factor | Diferencia entre vistas | Error de déficit | Desplazamiento (s) | Error de fecha (s) |
|---|---:|---:|---:|---:|
| Covarianza temporal | -0,00213 [-0,00314 a -0,00125] | -0,00048 [-0,00168 a 0,00071] | 0,00860 [-0,00748 a 0,02443] | 0,01386 [0,00027 a 0,02785] |
| Consistencia entre vistas | -0,00336 [-0,00434 a -0,00241] | -0,00067 [-0,00189 a 0,00060] | -0,06430 [-0,08897 a -0,04092] | -0,01416 [-0,03732 a 0,00858] |
| Interacción | -0,00033 [-0,00180 a 0,00111] | -0,00053 [-0,00208 a 0,00105] | 0,03413 [0,01001 a 0,05811] | 0,00582 [-0,02800 a 0,04090] |
| Combinada frente a marginal | -0,00549 [-0,00681 a -0,00424] | -0,00115 [-0,00311 a 0,00092] | -0,05569 [-0,08420 a -0,02882] | -0,00030 [-0,02237 a 0,02140] |

## Riesgo de error compartido

La columna de independencia indica qué frecuencia de coincidencias se esperaría si los errores de ambas vistas fueran independientes dentro de cada tipo de comparación. El valor constante es el Brier de predecir siempre la prevalencia observada en esta misma muestra. Un Brier menor es favorable. El área bajo la curva ROC (AUC) mide la capacidad para ordenar por riesgo. Las dos últimas columnas muestran la frecuencia real en las vistas del cuartil de riesgo predicho menor y mayor. Las dos vistas de un par comparten el desenlace y cuentan por igual.

### Ambas fechas se desvían más de 0,5 s en la misma dirección, 192 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Marginal | 15,6 % | 5,9 % | 18,6 % | 0,1331 | 0,1318 | 0,602 | 9,4 % | 20,8 % |
| 1 · Temporal | 14,6 % | 6,8 % | 21,3 % | 0,1313 | 0,1246 | 0,604 | 7,3 % | 19,8 % |
| 2 · Vistas | 18,8 % | 6,0 % | 16,8 % | 0,1549 | 0,1523 | 0,611 | 13,5 % | 25,0 % |
| 3 · Combinada | 17,7 % | 6,2 % | 21,7 % | 0,1407 | 0,1457 | 0,678 | 6,2 % | 27,1 % |

### Ambas vistas se equivocan en la decisión de cruce al umbral 0,50, 384 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Marginal | 4,2 % | 2,3 % | 5,2 % | 0,0390 | 0,0399 | 0,770 | 0,0 % | 9,4 % |
| 1 · Temporal | 3,9 % | 2,2 % | 6,5 % | 0,0379 | 0,0375 | 0,764 | 0,0 % | 8,9 % |
| 2 · Vistas | 4,7 % | 2,1 % | 3,7 % | 0,0435 | 0,0447 | 0,760 | 0,0 % | 9,4 % |
| 3 · Combinada | 4,9 % | 2,4 % | 6,0 % | 0,0454 | 0,0470 | 0,791 | 0,0 % | 12,0 % |

### Ambas vistas tienen sesgo final superior a 0,02 en la misma dirección, 384 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Marginal | 30,5 % | 19,9 % | 34,0 % | 0,1849 | 0,2119 | 0,732 | 7,3 % | 51,0 % |
| 1 · Temporal | 29,9 % | 20,8 % | 33,7 % | 0,1829 | 0,2098 | 0,737 | 8,3 % | 48,4 % |
| 2 · Vistas | 32,3 % | 19,9 % | 35,5 % | 0,1807 | 0,2186 | 0,767 | 5,2 % | 57,8 % |
| 3 · Combinada | 34,6 % | 22,4 % | 33,3 % | 0,1914 | 0,2264 | 0,740 | 12,0 % | 56,2 % |

## Reloj y detección de detenciones

Los aciertos en la selección completa requieren error absoluto inferior a 0,5 s. Se calcula la fecha condicionada al cruce incluso si el modelo le asigna baja probabilidad. El orden correcto exige más probabilidad de cruce para el positivo que para su control.

| Familia | Aciertos / 862 | Error medio (s) | Aciertos / 478 | Error en 6–8 s | Brier de cruce | Brier de detención | Orden / 480 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Marginal | 429 | 0,780 | 291 | 0,495 | 0,1418 | 0,1663 | 456 |
| 1 · Temporal | 422 | 0,800 | 288 | 0,498 | 0,1455 | 0,1661 | 455 |
| 2 · Vistas | 421 | 0,804 | 297 | 0,490 | 0,1382 | 0,1611 | 450 |
| 3 · Combinada | 417 | 0,805 | 293 | 0,494 | 0,1418 | 0,1642 | 450 |

### Balance de señales fuertes

Se usa probabilidad bruta de cruce mayor de 0,90 en 862 eventos y 1.053 controles. Los cambios por identidad se comparan con la familia 0. Los aciertos altos también cumplen la tolerancia de 0,5 s. Estos recuentos se obtienen antes de que la aplicación decida si informa una cifra.

| Familia | Cruces altos | Aciertos altos | Ganados | Perdidos | Controles altos | Nuevos | Retirados |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Marginal | 357 | 235 | 0 | 0 | 18 | 0 | 0 |
| 1 · Temporal | 364 | 237 | 27 | 25 | 21 | 7 | 4 |
| 2 · Vistas | 343 | 232 | 42 | 45 | 7 | 1 | 12 |
| 3 · Combinada | 321 | 221 | 24 | 38 | 14 | 2 | 6 |

## Qué mejoró y qué se perdió

La consistencia entre vistas disminuyó en promedio el desplazamiento atribuido al movimiento en 0,064 s. El intervalo para el cambio del error contra la fecha verdadera incluyó cero. Dar al modelo una covarianza temporal redujo el desacuerdo entre curvas, pero aumentó el error de fecha medio de las manos con vistas repetidas en unos 0,014 s.

La familia 2 obtuvo el menor error medio para 6 a menos de 8 s. Frente a la familia 0 sumó seis aciertos en ese tramo y perdió ocho al contar todos los cruces. Retiró doce controles altos e incorporó uno nuevo. El resultado favorece estudiar su señal de déficit y su riesgo de sesgo de cola como datos auxiliares. No alcanza para reemplazar el lector basal con la exigencia de preservar todos los controles.

Los intervalos cubrieron entre 89,6 % y 93,2 % de las ventanas cercanas al umbral, por encima del 80 % nominal. La incertidumbre exige revisar su calibración. Por otra parte, el desacuerdo entre vistas por sí solo no detecta los errores compartidos. Las dos vistas de la familia 2 son las que menos varían de fecha al añadir movimiento. En 18,8 % de los pares ambas fechas se alejaron más de 0,5 s hacia el mismo lado, frente a un 6,0 % bajo independencia. Para este error de fecha, únicamente la familia 3 tuvo un Brier menor que la constante de la muestra. El riesgo de sesgo final ofreció mejor separación entre cuartiles que el riesgo de fecha.

## Exploración posterior del acuerdo entre familias

Tras examinar el contraste de vistas se añadió una [prueba exploratoria](acuerdo270.py) sobre otra pregunta. Si las cuatro familias concuerdan entre sí en una misma toma, ¿pueden estar todas equivocadas hacia el mismo lado? Se definió acuerdo de fecha como una separación entre la fecha máxima y la mínima inferior a 0,5 s. Se utilizaron las fechas condicionadas al cruce independientemente de su probabilidad.

| Cruces simulados | Con acuerdo de fecha | Las cuatro fechas se alejan más de 0,5 s en la misma dirección | Frecuencia entre los acuerdos |
|---|---:|---:|---:|
| Todos | 714 de 862 | 256 | 35,9 % |
| De 6 a menos de 8 s | 443 de 478 | 115 | 26,0 % |

En otra comparación, las cuatro familias asignaron probabilidad de cruce mayor de 0,90 a 304 eventos verdaderos y a cinco controles. De esos 304 eventos, 63 tuvieron un error de fecha común.

La media de las cuatro estimaciones del riesgo temporal ordenó los errores entre familias en las tomas concordantes con AUC 0,723, y con AUC 0,701 para las duraciones de 6 a menos de 8 s. Las redes comparten datos y arquitectura. La cabeza se entrenó para detectar errores entre vistas de la misma familia. Su calibración para esta pregunta distinta sigue pendiente. [Resultados exploratorios](Acuerdo.json).

## Cómputo y trazabilidad

Se completaron 25600 pasos en ocho redes, con 4 GPU NVIDIA L4 simultáneas durante 187,8 s. Cada paso combina 96 perfiles con 24 vistas de contraste. El total fue de 2457600 presentaciones primarias y 614400 vistas de contraste adicionales. Son reutilizaciones de los 5.709 perfiles, sin incrementar el tamaño de la muestra independiente.

El coste de cómputo y construcción estimado por tiempo registrado fue de USD 0,333592. Contando la espera del cliente fue de USD 0,469015. La estimación acumulada desde 77 es de USD 29,085459 de un límite de USD 100. Las estimaciones usan las tasas registradas y no sustituyen la factura ni verifican cómo se imputan los créditos, el almacenamiento residual, el tráfico o los registros.

[Informe de ejecución](Nube.json) · [Cierre de recursos](Cierre.json) · [Pérdidas por red](Entrenamiento.json) · [Verificación CPU](CPU.json) · [Contrastes](Estres.json)

Se retiraron los dos trabajos, los dos depósitos, el repositorio de imágenes y las dos cuentas de servicio temporales. La verificación posterior encontró los mismos 37 servicios activos y las mismas cuatro asignaciones no condicionales a cuentas de servicio que antes del piloto.

## Interfaz y reproducción

[El lector](../inferir270.py) recibe únicamente perfiles finitos de forma `[n,38,92]`. La función `juntos(x)` devuelve detalle, curva y riesgo en una sola pasada por red. El orden de familias es marginal, temporal, vistas y combinada.

| Resultado | Forma | Contenido |
|---|---|---|
| Detalle | `[n,4,158]` | Distribución por tiempo y diagnósticos auxiliares |
| Curva | `[n,4,38,3]` | Media de déficit, desviación predictiva total, probabilidad de déficit ≤0,10 |
| Riesgo | `[n,4,3]` | Error de fecha compartido, decisión compartida errónea y sesgo final compartido |

El canal de error de fecha compartido se interpreta condicionado a un cruce real. Las salidas de riesgo se entrenan en pares de recuperaciones lentas y sus controles. Las probabilidades requieren calibración y contraste fuera de esta selección antes de usarse para tomar decisiones.

La función `detalle(x)` entrega solo el primer resultado. En sus índices desde cero, 0–37 son masas de probabilidad de cruce por intervalo de 0,25 s con centros desde 0,375 s, 38 es ausencia de cruce, 39 y 40 son aciertos de cruce con error inferior a 0,5 y 1 s, y 41 es detención. Los índices 42–155 contienen los cuantiles 0,1, 0,5 y 0,9 por ventana de cada normal, promediados entre semillas. No equivalen a los cuantiles de la distribución mezclada. Los índices 156 y 157 representan cruce con meseta final y sensibilidad a una deriva de verde. La función `individuales(x)` devuelve las tres salidas sin combinar las ocho redes.

La [auditoría](auditar.py) funciona con Python estándar, con aserciones activas, esta carpeta y los dos módulos en el directorio superior. Las 19 pruebas unitarias requieren NumPy y PyTorch.

```sh
python -I -S -B auditar.py
python -B pruebas270.py
```

Para verificar la reconstrucción desde los históricos y recalcular los contrastes, ejecutar desde esta carpeta. La máxima diferencia entre la pérdida del paso elegido en L4 y su reproducción en CPU fue de 0,00000690.

```sh
BASE=../../../build
python -B preparar270.py --build "$BASE" --destino banco270.npz
python -B comprobar.py --banco banco270.npz
python -B estres.py --banco banco270.npz
python -B acuerdo270.py --banco banco270.npz
```

Los archivos de datos quedan fuera del repositorio. El [entrenamiento](entrenar270.py) requiere un entorno configurado con GPU, permisos temporales y acceso al archivo de perfiles sintéticos verificado. [La definición de las redes](../train270.py) y la [imagen](Dockerfile) identifican la ejecución realizada.
