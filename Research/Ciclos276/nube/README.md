# Capilar 276 · ¿Cuánta diferencia entre recuperación y detención conserva el modelo?

**El contraste recuperó más de la diferencia entre curvas, pero aumentó el error que ambas compartían.** Con la familia 1 el porcentaje de brecha recuperada subió de 51,3 % a 69,5 % y el error en las ventanas previas bajó de 1,52 a 0,77 puntos porcentuales. Las señales de cruce por encima de 0,90 en controles aumentaron de 7 a 14. La estimación del nivel absoluto sigue siendo una limitación.

El [protocolo](Protocolo.md) y el [evaluador](estres.py) están en 277506c, anterior a la descarga de los ocho pesos. Se usaron 5.709 perfiles sintéticos de entrenamiento y 1.915 de selección de la campaña 143. Los resultados siguientes son internos. La misma campaña eligió el paso de cada red y se usó para medir su comportamiento. No constituyen validación clínica. El control reprodujo exactamente los 61 tensores compartidos de cada una de las dos redes de la familia 2 de Capilar 270.

## Diferencia entre curvas

Se mide la diferencia entre el déficit del control y el de su recuperación emparejada. Había 480 pares con 38 ventanas cada uno. En 10.772 ventanas la referencia coincidía dentro de la tolerancia, en 65 ya difería mientras los perfiles seguían idénticos y en 7.403 diferían tanto la referencia como los perfiles acumulados. Las 2.851 ventanas difíciles corresponden a 238 pares cuyo déficit de control superó el 10 % sin rebasar el 12 %. La fracción recuperada compara la suma de brechas predichas con la suma de las verdaderas. El primer segundo reúne las cuatro primeras ventanas activas de cada par.

| Familia | Error antes | Error activo | Signo correcto | Recuperada | Primer segundo | Difíciles |
|---|---:|---:|---:|---:|---:|---:|
| 0 · Control | 0,01516 | 0,03539 | 88,0 % | 51,3 % | 31,8 % | 55,8 % |
| 1 · Contraste | 0,00770 | 0,02524 | 93,7 % | 69,5 % | 77,5 % | 69,8 % |
| 2 · Marcadores | 0,01314 | 0,03904 | 87,7 % | 45,6 % | 31,0 % | 52,0 % |
| 3 · Combinada | 0,00667 | 0,02670 | 93,0 % | 65,3 % | 69,3 % | 64,7 % |

En las 96 manos con ocho vistas completas, el efecto factorial medio del contraste por ventana fue de **+18,27 puntos porcentuales** de brecha recuperada, con intervalo percentil de +14,64 a +22,00 al remuestrear manos. Este análisis por mano incluye también diferencias aún invisibles. La fecha no mejoró de manera concluyente en ese grupo. El cambio de error absoluto medio fue de +0,003 s con intervalo de −0,010 a +0,016 s.

### ¿Por qué una mejor separación no garantiza una fecha fiable?

Tras observar los resultados se añadió una [descomposición exploratoria](descomponer.py) del error cuadrático de cada par. Si los errores del cruce y el control son a y b, el promedio de sus cuadrados se descompone como `(a² + b²)/2 = ((a+b)/2)² + ((b−a)/2)²`. El primer término mide el error del punto medio y el segundo el error de la semidiferencia. La tabla usa puntos porcentuales al cuadrado en ventanas activas. La última columna restringe el cálculo a las difíciles.

| Familia | Punto medio | Semidiferencia | Total | Parte común | Parte común en difíciles |
|---|---:|---:|---:|---:|---:|
| 0 · Control | 8,49 | 5,41 | 13,91 | 61,1 % | 75,6 % |
| 1 · Contraste | 12,78 | 3,18 | 15,96 | 80,1 % | 87,2 % |
| 2 · Marcadores | 7,67 | 6,27 | 13,94 | 55,0 % | 74,4 % |
| 3 · Combinada | 10,93 | 3,47 | 14,40 | 75,9 % | 84,2 % |

La familia 1 redujo el error de separación, pero el del punto medio aumentó más. Esto orienta a probar una pérdida explícita para el punto medio o una referencia absoluta que se mantenga estable durante el aprendizaje del contraste. El análisis describe un patrón de errores y no establece una causa óptica concreta.

## ¿Qué puede inferirse leyendo solo el perfil hasta cada instante?

Se puntúan los tres marcadores con Brier. Menor es mejor. La referencia temporal sabe la prevalencia en 143 para cada instante. La última columna evalúa una pausa local con déficit todavía superior al 10 %. Una recuperación que continúa lentamente también puede cumplirla. El marcador reciente aporta una mejora menor respecto a su referencia.

| Familia | Ya cruzó | Cruzó en el último segundo | Casi plano sin cruce |
|---|---:|---:|---:|
| Prevalencia por tiempo | 0,12447 | 0,04306 | 0,10721 |
| 0 · Control | 0,08322 | 0,03808 | 0,08148 |
| 1 · Contraste | 0,08430 | 0,03862 | 0,08096 |
| 2 · Marcadores | 0,08563 | 0,03958 | 0,08236 |
| 3 · Combinada | 0,08499 | 0,03880 | 0,08176 |

En las 65 ventanas con diferencia fisiológica pero sin diferencia observable, los marcadores de cruce coincidieron dentro de una tolerancia de dos millonésimas. También se verificó su invariancia al invertir el sufijo de 80 perfiles. Esto solo verifica la dependencia del prefijo dentro de la rama de marcadores. El seguimiento previo y el reloj principal pueden utilizar el resto de la secuencia.

## Déficit canónico

Se evalúan 1.819 trayectorias. El déficit expresa la fracción de recuperación pendiente. Un error de 0,01 equivale a un punto porcentual. La zona de interés comprende 9.562 ventanas con déficit simulado entre 0,08 y 0,12. El Brier mide el error cuadrático de la probabilidad de haber recuperado al menos el 90 % en esa ventana. La cobertura indica cuántos valores de referencia quedaron dentro del intervalo predictivo nominal del 80 %.

| Familia | Error absoluto global | Error cerca del 90 % | Sesgo cerca del 90 % | Desviación predicha cerca del 90 % | Brier cerca del 90 % | Cobertura cerca del 90 % | Cobertura global |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Control | 0,0506 | 0,0306 | 0,0118 | 0,0476 | 0,2244 | 89,6 % | 81,9 % |
| 1 · Contraste | 0,0506 | 0,0355 | 0,0128 | 0,0534 | 0,2303 | 90,3 % | 84,5 % |
| 2 · Marcadores | 0,0508 | 0,0298 | 0,0175 | 0,0507 | 0,2002 | 90,8 % | 83,7 % |
| 3 · Combinada | 0,0504 | 0,0327 | 0,0116 | 0,0502 | 0,2261 | 88,1 % | 83,1 % |

## Vistas de la misma mano

Se estudian 96 manos con T90 de 6 a menos de 8 s, cada una con cuatro recuperaciones y cuatro controles. Diferencia entre vistas mide cuánto cambia el déficit predicho cuando se cambia iluminación y movimiento. El desplazamiento de fecha aísla el cambio de movimiento con la misma condición de luz. Las dos columnas de error comparan las predicciones contra los valores simulados.

| Familia | Diferencia entre vistas | Error de déficit | Desplazamiento (s) | Error de fecha (s) | Aciertos / 384 | Orden correcto / 384 | Cobertura |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Control | 0,0288 | 0,0363 | 0,2775 | 0,4378 | 249 | 369 | 86,0 % |
| 1 · Contraste | 0,0304 | 0,0371 | 0,2926 | 0,4355 | 250 | 373 | 87,8 % |
| 2 · Marcadores | 0,0254 | 0,0374 | 0,2908 | 0,4455 | 252 | 366 | 88,6 % |
| 3 · Combinada | 0,0292 | 0,0388 | 0,3217 | 0,4535 | 254 | 366 | 85,4 % |

### Contrastes por mano

Los valores muestran diferencia media e intervalo percentil del 95 % al remuestrear manos completas. Una reducción de las discrepancias solo es favorable si se conserva la precisión contra la verdad simulada.

| Factor | Diferencia entre vistas | Error de déficit | Desplazamiento (s) | Error de fecha (s) |
|---|---:|---:|---:|---:|
| Contraste | 0,00272 [0,00144 a 0,00403] | 0,00110 [-0,00050 a 0,00270] | 0,02303 [0,00980 a 0,03696] | 0,00284 [-0,01031 a 0,01617] |
| Marcadores | -0,00232 [-0,00335 a -0,00134] | 0,00141 [0,00033 a 0,00248] | 0,02119 [-0,00407 a 0,04880] | 0,01285 [-0,01084 a 0,03810] |
| Interacción | 0,00230 [0,00099 a 0,00368] | 0,00061 [-0,00105 a 0,00227] | 0,01582 [-0,01276 a 0,04358] | 0,01029 [-0,02134 a 0,04271] |
| Combinada frente al control | 0,00040 [-0,00147 a 0,00224] | 0,00251 [0,00035 a 0,00473] | 0,04423 [0,01404 a 0,07617] | 0,01569 [-0,01354 a 0,04570] |

## Riesgo de error compartido

La columna de independencia indica qué frecuencia de coincidencias se esperaría si los errores de ambas vistas fueran independientes dentro de cada tipo de comparación. El valor constante es el Brier de predecir siempre la prevalencia observada en esta misma muestra. Un Brier menor es favorable. El área bajo la curva ROC (AUC) mide la capacidad para ordenar por riesgo. Las dos últimas columnas muestran la frecuencia real en las vistas del cuartil de riesgo predicho menor y mayor. Las dos vistas de un par comparten el desenlace y cuentan por igual.

### Ambas fechas se desvían más de 0,5 s en la misma dirección, 192 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Control | 18,8 % | 6,0 % | 16,8 % | 0,1549 | 0,1523 | 0,611 | 13,5 % | 25,0 % |
| 1 · Contraste | 16,1 % | 5,7 % | 21,9 % | 0,1258 | 0,1354 | 0,724 | 4,2 % | 29,2 % |
| 2 · Marcadores | 18,8 % | 5,8 % | 27,9 % | 0,1574 | 0,1523 | 0,608 | 10,4 % | 27,1 % |
| 3 · Combinada | 16,7 % | 5,9 % | 20,8 % | 0,1365 | 0,1389 | 0,650 | 8,3 % | 28,1 % |

### Ambas vistas se equivocan en la decisión de cruce al umbral 0,50, 384 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Control | 4,7 % | 2,1 % | 3,7 % | 0,0435 | 0,0447 | 0,760 | 0,0 % | 9,4 % |
| 1 · Contraste | 5,2 % | 2,2 % | 6,8 % | 0,0475 | 0,0494 | 0,791 | 0,5 % | 14,1 % |
| 2 · Marcadores | 4,7 % | 2,0 % | 5,3 % | 0,0442 | 0,0447 | 0,761 | 0,0 % | 10,4 % |
| 3 · Combinada | 4,4 % | 2,2 % | 4,5 % | 0,0427 | 0,0423 | 0,764 | 0,0 % | 10,4 % |

### Ambas vistas tienen sesgo final superior a 0,02 en la misma dirección, 384 pares

| Familia | Observado | Bajo independencia | Predicho | Brier | Constante | AUC | Cuartil menor | Cuartil mayor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Control | 32,3 % | 19,9 % | 35,5 % | 0,1807 | 0,2186 | 0,767 | 5,2 % | 57,8 % |
| 1 · Contraste | 23,2 % | 14,9 % | 24,2 % | 0,1636 | 0,1781 | 0,699 | 5,2 % | 41,7 % |
| 2 · Marcadores | 41,4 % | 26,5 % | 33,9 % | 0,2197 | 0,2426 | 0,711 | 17,2 % | 61,5 % |
| 3 · Combinada | 27,1 % | 17,7 % | 19,8 % | 0,1972 | 0,1975 | 0,626 | 13,0 % | 36,5 % |

## Reloj y detección de detenciones

Los aciertos en la selección completa requieren error absoluto inferior a 0,5 s. Se calcula la fecha condicionada al cruce incluso si el modelo le asigna baja probabilidad. El orden correcto exige más probabilidad de cruce para el positivo que para su control.

| Familia | Aciertos / 862 | Error medio (s) | Aciertos / 478 | Error en 6–8 s | Brier de cruce | Brier de detención | Orden / 480 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Control | 421 | 0,804 | 297 | 0,490 | 0,1382 | 0,1611 | 450 |
| 1 · Contraste | 423 | 0,805 | 299 | 0,477 | 0,1410 | 0,1623 | 457 |
| 2 · Marcadores | 431 | 0,779 | 295 | 0,505 | 0,1415 | 0,1660 | 449 |
| 3 · Combinada | 443 | 0,777 | 297 | 0,519 | 0,1415 | 0,1635 | 447 |

### Balance de señales fuertes

Se usa probabilidad bruta de cruce mayor de 0,90 en 862 eventos y 1.053 controles. Los cambios por identidad se comparan con la familia 0. Los aciertos altos también cumplen la tolerancia de 0,5 s. Estos recuentos se obtienen antes de que la aplicación decida si informa una cifra.

| Familia | Cruces altos | Aciertos altos | Ganados | Perdidos | Controles altos | Nuevos | Retirados |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Control | 343 | 232 | 0 | 0 | 7 | 0 | 0 |
| 1 · Contraste | 326 | 221 | 25 | 36 | 14 | 8 | 1 |
| 2 · Marcadores | 296 | 201 | 31 | 62 | 8 | 6 | 5 |
| 3 · Combinada | 323 | 212 | 35 | 55 | 14 | 9 | 2 |

La familia combinada reduce el error medio de fecha de 0,804 a 0,777 s y alcanza 443 aciertos frente a 421. En las recuperaciones de 6 a menos de 8 s mantiene 297 aciertos pero aumenta el error medio de 0,490 a 0,519 s. Además añade nueve controles con señales altas y retira dos. Las tres variantes introducen nuevas señales altas en al menos seis controles. Este ensayo no justifica reemplazar directamente el reloj de referencia. Un resultado de cobertura segura requiere comprobar la regla de admisión final y los cambios por identidad fuera de esta selección.

## Cómputo y trazabilidad

Se completaron 25600 pasos en ocho redes, con 4 GPU NVIDIA L4 simultáneas durante 203,7 s. Cada paso combina 96 perfiles con 24 vistas de contraste. El total fue de 2457600 presentaciones primarias y 614400 vistas de contraste adicionales. Son reutilizaciones de los 5.709 perfiles, sin incrementar el tamaño de la muestra independiente.

El coste de cómputo y construcción estimado por tiempo registrado fue de USD 0,438276. Contando la espera del cliente fue de USD 0,594155. La estimación acumulada desde 77 es de USD 29,679614 de un límite de USD 100. Las estimaciones usan las tasas registradas y no sustituyen la factura ni verifican cómo se imputan los créditos, el almacenamiento residual, el tráfico o los registros.

[Informe de ejecución](Nube.json) · [Cierre de recursos](Cierre.json) · [Pérdidas por red](Entrenamiento.json) · [Verificación CPU](CPU.json) · [Contrastes](Estres.json) · [Descomposición](Partes.json)

Se retiraron los dos trabajos, los dos depósitos, el repositorio de imágenes y las dos cuentas de servicio temporales. La verificación posterior encontró los mismos 37 servicios activos y las mismas cuatro asignaciones no condicionales a cuentas de servicio que antes del piloto.

## Interfaz y reproducción

[El lector](../inferir276.py) recibe únicamente perfiles finitos de forma `[n,38,92]`. La función `juntos(x)` devuelve detalle, curva y riesgo en una sola pasada por red. El orden de familias es control, contraste, marcadores y combinada. La función `completa(x)` añade un cuarto resultado en la misma pasada. `marcadores(x)` permite leer únicamente ese resultado.

| Resultado | Forma | Contenido |
|---|---|---|
| Detalle | `[n,4,158]` | Distribución por tiempo y diagnósticos auxiliares |
| Curva | `[n,4,38,3]` | Media de déficit, desviación predictiva total, probabilidad de déficit ≤0,10 |
| Riesgo | `[n,4,3]` | Error de fecha compartido, decisión compartida errónea y sesgo final compartido |
| Marcadores | `[n,4,38,3]` | Cruce hasta t, cruce en el último segundo y déficit cercano casi plano sin cruce |

El canal de error de fecha compartido se interpreta condicionado a un cruce simulado verdadero. Las salidas de riesgo se entrenan en pares de recuperaciones lentas y sus controles. Las probabilidades requieren calibración y contraste fuera de esta selección antes de usarse para tomar decisiones.

La función `detalle(x)` entrega solo el primer resultado. En sus índices desde cero, 0–37 son masas de probabilidad de cruce por intervalo de 0,25 s con centros desde 0,375 s, 38 es ausencia de cruce, 39 y 40 son aciertos de cruce con error inferior a 0,5 y 1 s, y 41 es detención. Los índices 42–155 contienen los cuantiles 0,1, 0,5 y 0,9 por ventana de cada normal, promediados entre semillas. No equivalen a los cuantiles de la distribución mezclada. Los índices 156 y 157 representan cruce con meseta final y sensibilidad a una deriva de verde. La función `individuales(x)` devuelve las tres salidas sin combinar las ocho redes.

La [auditoría](auditar.py) funciona con Python estándar, con aserciones activas, esta carpeta y los dos módulos en el directorio superior. Las 23 pruebas unitarias requieren NumPy y PyTorch.

```sh
python -I -S -B auditar.py
python -B pruebas276.py
```

Se reconstruyó la matriz desde los históricos y se verificó su igualdad byte a byte con el archivo usado en las GPU. Para repetir el cálculo, ejecutar desde esta carpeta con el banco histórico en el directorio de compilación. La máxima diferencia entre la pérdida del paso elegido en L4 y su reproducción en CPU fue de 0,00001438.

```sh
BASE=../../../build
python -B preparar270.py --build "$BASE" --destino banco276.npz
python -B comprobar.py --banco banco276.npz
python -B estres.py --banco banco276.npz
python -B descomponer.py --banco banco276.npz
```

Los archivos de datos quedan fuera del repositorio. El [entrenamiento](entrenar276.py) requiere un entorno configurado con GPU, permisos temporales y acceso al archivo de perfiles sintéticos verificado. [La definición de las redes](../train276.py) y la [imagen](Dockerfile) identifican la ejecución realizada.
