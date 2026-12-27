# Capilar 223 · Ganancia cromática y separación de referencias

[Modelo](../train223.py) · [Inferencia](../inferir223.py) · [Entrenador](entrenar223.py) · [Banco](matrices.json) · [Pesos](pesos) · [Selección de pesos](Entrenamiento.json) · [Prueba en CPU](CPU.json) · [Sensibilidad](Estres.json) · [Recursos](Nube.json)

## Diseño

¿Puede la red leer mejor los cambios débiles del pulpejo si se realzan los componentes suaves? ¿Puede conservar el cambio local cuando una parte de la recuperación contamina la referencia de luz?

| Familia | Redes | Ganancia por ruido | Referencias adaptativas |
|---|---|---|---|
| 0 | 0 y 1 | Sin | Sin |
| 1 | 2 y 3 | Con | Sin |
| 2 | 4 y 5 | Sin | Con |
| 3 | 6 y 7 | Con | Con |

El control usa la arquitectura y la pérdida del brazo 0 del [ciclo 216](../../Ciclos216/nube). Cada variante tiene 299.833 parámetros. Las cuatro usan las mismas dos semillas de inicialización y muestreo. El lote de 96 contiene 24 pares y 48 perfiles adicionales. Se entrena conjuntamente para cruce, tiempo, probabilidad de error inferior a 0,5 y 1 s, detención cercana y evolución óptica. Se conserva el estado de menor pérdida de selección de cada réplica. Las salidas de ambas réplicas se promedian dentro de cada familia. Las cuatro familias comparten datos y arquitectura. Contarlas como observadores independientes daría demasiada confianza.

La entrada son 38 ventanas y 92 descriptores por ventana. Hay dos testigos luminosos, 13 zonas de tejido y sus gradientes espaciales. La salida de `inferir223.infer(x)` tiene dimensiones `[n,4,156]`. Incluye 38 probabilidades de tiempo, una de ausencia de cruce, dos de suficiencia, una de detención y tres cuantiles por ventana. La red recurrente bidireccional y ambas intervenciones usan la toma completa. Son estimaciones retrospectivas.

### Ganancia

Se calculan las diferencias verde menos rojo y verde menos azul tras descontar la referencia. La potencia de las segundas diferencias de su media espacial, dividida por seis, estima la varianza del ruido blanco. Se añade un piso de 0,015². La varianza temporal restante, truncada en cero, estima la señal. Se realza la tendencia común suavizada con pesos ¼, ½, ¼. El factor se fija para cada toma y contraste, entre uno y tres. Se conserva la diferencia de cada zona respecto de la media espacial antes del recorte de la entrada. Un movimiento suave también podría amplificarse y una recuperación brusca podría interpretarse como ruido.

### Referencias

La calidad y la dispersión estimadas de cada testigo aportan una ponderación de partida. Se penaliza al testigo cuya desviación cromática respecto del promedio de ambos sigue el cambio del pulpejo. La correlación positiva se regulariza para reducir la sensibilidad a fluctuaciones diminutas. Los pesos suman uno y están acotados entre 8 y 92 %. En el control cada testigo recibe el 50 %. La red sigue viendo los RGB y los descriptores originales, por lo que la invariancia a luz común de la rama corregida no se extiende automáticamente al resultado final.

## Banco y pruebas

Se comprobó la identidad del archivo y del manifiesto con los del ciclo 216. Solo se enviaron código de entrenamiento y matrices sintéticas de desarrollo a Google Cloud. Se excluyeron las grabaciones reales, los bancos de examen y la reserva 2.1.5.

| División | Perfiles | Cruces | Controles | Pares |
|---|---:|---:|---:|---:|
| Entrenamiento | 6.285 | 2.858 | 3.427 | 1.720 |
| Selección 143 | 1.915 | 862 | 1.053 | 480 |

[La prueba de sensibilidad](estres.py) vuelve a procesar los mismos perfiles de selección. Incluye cuantización a 7 bits, repetición de una ventana, ambas y seis perturbaciones ópticas. Para estas últimas se inyecta la mitad del contraste cromático medio del tejido en el halo, la falange o ambos, se reduce el contraste de las zonas a la mitad, se añade ruido independiente de desviación 0,05 en unidades de entrada o se combinan las dos últimas alteraciones. La inyección conserva el promedio RGB por testigo. La realización de ruido es la misma para cada par. Los gradientes espaciales y las calidades se mantienen fijos. Esto estudia qué ramas de la red son sensibles a un cambio aislado del descriptor. La simulación de un sensor requeriría regenerar los demás descriptores desde los fotogramas.

La ganancia media con fuga en ambos testigos es idéntica a la de reducir a la mitad el contraste del tejido, dentro del redondeo observado. En la primera intervención la diferencia entre testigos queda intacta y la señal cromática común del tejido menos la referencia se reduce a la mitad. La segunda intervención produce ese mismo efecto. Las diferencias locales y RGB originales pueden distinguir ambas situaciones, pero la ganancia por sí sola no puede hacerlo.

## Reproducción

Desde esta carpeta y en el entorno de Python con NumPy y PyTorch, `python -B pruebas223.py` verifica ocho propiedades sin credenciales ni pesos. `python -B auditar.py` comprueba las huellas y la coherencia de los resultados publicados solo con la biblioteca estándar. Para recalcular las pérdidas y las perturbaciones se requiere una copia del banco sintético local cuyo SHA-256 figura en [matrices.json](matrices.json).

```sh
python -B comprobar.py --banco /ruta/banco223.npz
python -B estres.py --banco /ruta/banco223.npz
```

Los siguientes resultados se calculan en los perfiles utilizados para seleccionar los pesos. El tiempo condicional se evalúa en los 862 cruces sin filtrar por confianza. El umbral de probabilidad del 90 % es una sonda de sensibilidad, distinta de la fracción de recuperación física del T90. Un control por encima de ese umbral indica riesgo en la salida cruda. La tasa de falsos positivos y la cobertura del producto deben evaluarse aparte con reglas completas y casos independientes.

## Resultados en selección

| Familia | MAE en segundos | Error < 0,5 s | Aciertos de 6 a 8 s | Brier de cruce | Pares ordenados | Controles con P > 90 % |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0,692 | 454 / 862 | 294 / 478 | 0,1166 | 455 / 480 | 16 / 1.053 |
| 1 | 0,718 | 450 / 862 | 300 / 478 | 0,1200 | 458 / 480 | 16 / 1.053 |
| 2 | 0,714 | 454 / 862 | 294 / 478 | 0,1195 | 457 / 480 | 11 / 1.053 |
| 3 | 0,715 | 469 / 862 | 305 / 478 | 0,1204 | 456 / 480 | 13 / 1.053 |

Los pares ordenados son aquellos en que la probabilidad del cruce supera la del control por más de 10⁻⁶. En cada celda de las últimas cuatro columnas de la tabla siguiente se indica **aciertos con error < 0,5 s / controles con probabilidad superior al 90 %**, siempre sobre 862 cruces y 1.053 controles. La ganancia y el peso medio corresponden a la familia 3.

| Alteración | Peso del halo | Ganancia | Familia 0 | Familia 1 | Familia 2 | Familia 3 |
|---|---:|---:|---:|---:|---:|---:|
| Original | 33,0 % | 1,60 | 454 / 16 | 450 / 16 | 454 / 11 | 469 / 13 |
| Cuantización | 34,1 % | 1,48 | 462 / 20 | 447 / 14 | 453 / 12 | 456 / 14 |
| Ventana repetida | 32,9 % | 1,60 | 454 / 17 | 450 / 16 | 453 / 14 | 472 / 13 |
| Ambas | 34,1 % | 1,48 | 463 / 21 | 448 / 13 | 453 / 11 | 456 / 13 |
| Fuga al halo | 22,0 % | 1,64 | 423 / 12 | 429 / 18 | 442 / 15 | 445 / 12 |
| Fuga a la falange | 57,8 % | 1,69 | 442 / 21 | 434 / 19 | 439 / 7 | 449 / 5 |
| Fuga a ambos | 33,7 % | 1,82 | 414 / 21 | 424 / 18 | 413 / 16 | 444 / 12 |
| Contraste reducido | 33,7 % | 1,82 | 433 / 28 | 443 / 22 | 427 / 17 | 439 / 20 |
| Ruido | 33,0 % | 1,55 | 453 / 18 | 455 / 15 | 455 / 11 | 467 / 11 |
| Contraste reducido y ruido | 33,8 % | 1,72 | 434 / 29 | 432 / 27 | 437 / 17 | 438 / 18 |

### Lectura de los resultados

En la selección sin alterar, la familia 3 acierta en 63 cruces que el control falla y falla en 48 que el control acierta. La ganancia neta de 15 se acompaña de un aumento del error absoluto medio. Los controles por encima de 90 % pasan de 16 a 13. Al cotejar las identidades se eliminan cinco y aparecen dos nuevos. El balance agregado ocultaría esos dos casos.

El resultado depende del tipo de alteración. Con fuga en la falange, la familia 3 reduce de 21 a 5 los controles sobre el 90 % sin incorporar otros. Con fuga en el halo ambas familias tienen 12, pero cuatro entran y cuatro salen. La cuantización reduce de 462 a 456 los aciertos al pasar de la familia 0 a la 3. La comparación por caso está en `vsFamily0` de [Estres.json](Estres.json) para cada perturbación.

Estos resultados justifican poner a prueba los modelos bajo una regla de emisión independiente. El beneficio depende de la interferencia y del criterio de error. La selección de pesos y esta prueba de sensibilidad comparten perfiles, lo que limita las conclusiones sobre nuevos videos.

## Ejecución y auditoría

Cuatro tareas de Cloud Run con una NVIDIA L4 cada una entrenaron ocho redes en dos regiones. Hubo un máximo de 2 entrenamientos simultáneos durante 176,6 segundos. Se ejecutaron 25.600 pasos, equivalentes a 2.457.600 presentaciones de perfiles con repetición. La mayor diferencia absoluta al recalcular en CPU la pérdida seleccionada fue de 1.5e-05.

El cálculo indicativo de ejecución y compilación suma USD 0,2327. Al incluir la espera desde la solicitud se obtiene USD 0,4314, con una acumulación estimada de USD 25,5106 desde el 77. Estas estimaciones se basan en las tarifas de trabajo de la serie y no incluyen un cierre de facturación. Se eliminaron ambos trabajos, dos depósitos, dos cuentas temporales y el repositorio de imágenes. Se comprobaron la lista inicial de servicios y las asignaciones IAM sin condición de las cuentas de servicio del proyecto.
