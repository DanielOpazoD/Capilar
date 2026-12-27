# Capilar 207 · Ensayo de detenciones cercanas al T90

[Modelo](../train207.py) · [Entrenador](entrenar207.py) · [Manifiesto del banco](matrices.json) · [Pérdidas de entrenamiento](Entrenamiento.json) · [Comprobaciones locales](CPU.json) · [Ejecución y coste](Nube.json)

## Diseño de entrenamiento

Las cuatro familias utilizan dos semillas. El muestreo dispone de un generador separado que mantiene los mismos índices de entrenamiento entre las familias para cada semilla. Se reutilizan las observaciones sintéticas del 201. Se comprobó la igualdad exacta de las entradas de 38 ventanas y 92 variables, y de las primeras cuatro columnas de etiquetas. Las nuevas columnas aportan supervisión durante el entrenamiento. El lector de una toma recibe únicamente las observaciones.

| Pesos | Referencia e integración zonal | Penalización adicional de detenciones | Parámetros |
|---|---|---|---:|
| 0 y 1 | Media | Desactivada | 298.681 |
| 2 y 3 | Adaptativa | Desactivada | 298.886 |
| 4 y 5 | Media | Activa | 298.681 |
| 6 y 7 | Adaptativa | Activa | 298.886 |

La condición adaptativa pondera por canal las dos referencias según ruido y seguimiento. También incorpora información temporal a dos escalas y pesos espaciales aprendidos para las 13 zonas del tejido. Las dos intervenciones se prueban juntas en este factor.

Las cuatro familias aprenden a predecir el T90, la suficiencia a dos márgenes, las detenciones cercanas y el déficit de color. El coste adicional de las familias 2 y 3 refuerza la distinción entre recuperación y control emparejados al penalizar el exceso de confianza en el cruce del control. La incertidumbre de la fecha y las bandas del déficit óptico se calculan por separado. El lector sigue siendo retrospectivo.

| Banco | Perfiles | Cruces | Controles con recuperación entre 85 y menos de 90 % | Perfiles con trayectoria de referencia |
|---|---:|---:|---:|---:|
| Entrenamiento | 6.285 | 2.858 | 2.054 | 5.423 |
| Selección 143 | 1.915 | 862 | 589 | 1.819 |

La [generación de etiquetas](../datos204.py) usa la detención simulada y el déficit residual. Los casos nulos y la campaña 192 quedan fuera de la pérdida por trayectoria. Se verificó que sus 38 columnas de déficit estuvieran a cero al desactivar la máscara. Las observaciones y etiquetas son sintéticas. No se enviaron imágenes, datos identificativos o casos del examen a Google Cloud.

## Cómo interpretar las métricas

La campaña 143 selecciona los pesos con menor pérdida de verificación. Los números de esta carpeta son controles de desarrollo que requieren contraste en un examen independiente. Los resultados por familia son promedios de las métricas individuales de ambas semillas.

La salida de cruce estima si se recuperará el 90 % del color en el horizonte considerado. La puntuación de probabilidad ordenada (RPS) resume el error cuadrático de las probabilidades temporales acumuladas. El Brier cuantifica el error cuadrático de una probabilidad respecto del desenlace binario. El margen de 0,50 s al evaluar la suficiencia se aplica a la media temporal condicionada al cruce. Para los tres errores, una cifra menor es mejor.

La pérdida óptica estima tres cuantiles 0,1, 0,5 y 0,9 con pesos mayores cerca del déficit de 0,10. Al depender del valor simulado, la ponderación modifica la distribución que aprende la red. Se informa la frecuencia observada con que la referencia queda dentro de la banda y su ancho en unidades de déficit. No se presupone una cobertura del 80 %. El análisis del subconjunto de déficit 0,08–0,12 usa la verdad de referencia solo para clasificar ventanas y es descriptivo. Las ventanas de una secuencia no son observaciones independientes.

## Reproducción

La [auditoría](auditar.py) funciona con la biblioteca estándar y las aserciones activas. El segundo comando requiere PyTorch, NumPy y la matriz local. Las diferencias de redondeo pueden variar entre equipos.

```sh
python3.12 -B auditar.py
python3.12 -B comprobar.py --banco ../../../build/ciclos204/banco207.npz
```

La [imagen de trabajo](Dockerfile) recibe dos programas y la matriz sintética en una carpeta de lectura. El programa comprueba la huella del banco y la disponibilidad de CUDA. Dos trabajos de Cloud Run tienen GRUPO 0 y 1, con dos tareas por trabajo. Se usa CLOUD_RUN_TASK_INDEX para asignar dos redes a cada tarea. PILOTO_SALIDA y PILOTO_PROYECTO identifican el contenedor privado y el proyecto. El trabajador únicamente puede crear objetos bajo el prefijo de resultados.

## Diagnóstico en la campaña 143

Los pesos de menor pérdida de verificación se seleccionaron entre los pasos 1.100 y 1.800. El error máximo al recalcular esa pérdida en CPU fue 0,00001372. Las 15.320 predicciones de suficiencia respetaron el orden de los dos márgenes y la cota de cruce. Al invertir el orden del lote y restaurar las predicciones, el cambio máximo en la salida fue menor de 0,0000001.

| Familia | RPS | Brier acierto <0,50 s | Puntuación media de cruce en 589 detenciones cercanas | Detenciones cercanas con puntuación >0,90 | Recuperaciones con puntuación >0,90 de 862 |
|---|---:|---:|---:|---:|---:|
| 0 · Media | 0,06116 | 0,11403 | 0,258 | 22,5 | 446,5 |
| 1 · Adaptativa | 0,05851 | 0,11198 | 0,282 | 20,5 | 456,0 |
| 2 · Media y penalización | 0,06326 | 0,10864 | 0,237 | 25,5 | 430,5 |
| 3 · Adaptativa y penalización | 0,06065 | 0,10928 | 0,228 | 25,0 | 421,5 |

La penalización redujo la probabilidad media asignada a un cruce en detenciones cercanas, pero el número medio de detenciones que superaron 0,90 aumentó en las dos comparaciones. El recuento por red varió entre 18 y 32. Estas son puntuaciones neuronales antes de aplicar los filtros del lector. El valor 0,90 de esta columna es un corte de probabilidad, distinto del umbral del 90 % de recuperación del color.

| Familia | Error medio absoluto del déficit | Referencias dentro de banda | Ancho medio | Referencias dentro de banda con déficit 0,08–0,12 | Ancho medio en 0,08–0,12 |
|---|---:|---:|---:|---:|---:|
| 0 | 0,05112 | 77,42 % | 0,15588 | 87,83 % | 0,10276 |
| 1 | 0,05995 | 69,92 % | 0,15129 | 89,06 % | 0,09724 |
| 2 | 0,05690 | 74,56 % | 0,16017 | 85,10 % | 0,10609 |
| 3 | 0,05590 | 73,75 % | 0,15196 | 90,81 % | 0,09962 |

La primera comparación abarca 69.122 ventanas de 1.819 perfiles con referencia, y el subconjunto próximo a 0,10 incluye 9.541 ventanas. La banda cubrió con mayor frecuencia la referencia cerca de ese déficit. Las diferencias entre réplicas también fueron importantes. En la familia 1, las dos redes cubrieron respectivamente el 76,83 % y el 63,00 % de las referencias globales. Estas comprobaciones no aseguran calibración en otras manos.

## Ejecución y presupuesto

La primera solicitud de construcción fue rechazada por permisos y no generó una compilación. Se repitió la misma solicitud después de esperar, sin ampliar permisos. Se comprobó que solo se registró una compilación, de 510,80 s.

Las cuatro tareas L4 terminaron 25.600 pasos en total, con 2.457.600 presentaciones de perfiles contando repeticiones. Los cuatro intervalos de entrenamiento se solaparon durante 81,22 s. Este dato no cuantifica la ocupación de las GPU. Cada tarea tenía un límite de 900 s con cero reintentos.

El cálculo por duración del servicio y compilación fue de 0,2315 USD. Al incluir la espera de cada trabajo asciende a 0,4288 USD de los 3 USD previstos como límite adicional. El acumulado estimado es de 24,3086 USD sobre un presupuesto de 100 USD. Se mantienen los supuestos de coste de la ronda anterior sin almacenamiento, transferencia, impuestos, conversión ni ajustes de la factura.

Se confirmó la retirada de los dos trabajos de Cloud Run, los dos contenedores privados de almacenamiento, las dos cuentas de servicio temporales y el repositorio de imágenes. El inventario final de servicios habilitados y vinculaciones del proyecto para cuentas de servicio coincidió con el inventario inicial.
