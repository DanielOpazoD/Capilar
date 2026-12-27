# Capilar 201 · Integración adaptativa y distribución temporal

[Modelo](../train201.py) · [Entrenador](entrenar201.py) · [Entradas](matrices.json) · [Pesos y pérdidas de selección](Entrenamiento.json) · [Comprobación en CPU](CPU.json) · [Registro de cómputo](Nube.json)

## Comparación

El ensayo usa dos semillas por familia y un diseño factorial. Las ocho redes emplean las mismas 38 ventanas, las dos referencias exteriores y la información de 13 zonas del pulpejo, con dos componentes de gradiente por zona. Un generador separado para el muestreo mantiene emparejados los índices de los lotes entre las cuatro familias de cada semilla. Los cambios de tamaño de las capas impiden interpretar esta condición como igualdad de las inicializaciones o de todas las operaciones aleatorias.

| Archivos de pesos | Agregación | Distribuciones temporales | Parámetros por modelo |
|---|---|---:|---:|
| 0 y 1 | Media | 1 | 263.829 |
| 2 y 3 | Adaptativa | 1 | 264.034 |
| 4 y 5 | Media | 4 | 264.219 |
| 6 y 7 | Adaptativa | 4 | 264.424 |

La integración adaptativa añade resúmenes temporales de tres y siete ventanas, ruido local y desviación espacial, junto con pesos aprendidos por zona. La mezcla temporal combina cuatro distribuciones de fecha con pesos estimados sobre la propia secuencia. El resumen usa una red recurrente bidireccional. La inferencia es retrospectiva.

El [manifiesto de las matrices](matrices.json) coincide byte por byte con el del ciclo 195. Se verificaron la huella del banco completo, los cuatro arreglos de datos y las parejas de etiquetas antes de la transferencia. La matriz de entrenamiento incluye 6.285 perfiles sintéticos, con 5.709 históricos y 576 nuevos de 144 manos con cuatro tomas por mano. Todas las familias pueden extraer perfiles de los dos rangos de duración agregados en el 195. El lote de 96 reúne 12 parejas históricas, 12 parejas adicionales y 48 perfiles históricos de muestreo aleatorio.

Los 1.915 perfiles de 143 se usaron para elegir los pesos de menor pérdida de verificación. Las métricas sobre ellos informan del desarrollo del modelo y no permiten estimar el rendimiento en manos independientes.

## Reproducción

La [auditoría](auditar.py) coteja pesos, código, manifiesto, presupuesto y registro de cierre sin conexiones ni dependencias externas. El segundo comando requiere el banco sintético local, NumPy y PyTorch. Puede usarse la matriz original del 195, que comparte la misma huella. Las diferencias de redondeo dependen del equipo.

```sh
python3.12 -B auditar.py
python3.12 -B comprobar.py --banco ../../../build/ciclos198/banco201.npz
```

La [imagen de ejecución](Dockerfile) recibe el banco y dos scripts en una carpeta de solo lectura. El programa comprueba la disponibilidad de CUDA y la huella del archivo. Usa PILOTO_SALIDA y PILOTO_PROYECTO para el almacenamiento privado y el proyecto. En los dos trabajos, GRUPO e índice de tarea CLOUD_RUN_TASK_INDEX identifican las redes correspondientes. Cada tarea entrena dos modelos sucesivos. Los trabajadores tienen permiso para crear objetos solo bajo el prefijo de resultados. No se enviaron videos, datos personales ni perfiles de examen a la nube.

## Comprobaciones

Las ocho redes completaron 3.200 pasos cada una. Los mínimos de pérdida de selección se registraron entre los pasos 1.300 y 1.600. En CPU se reprodujeron las pérdidas de cada modelo con una diferencia absoluta máxima de 0,00001536. Al invertir el orden de los videos en el lote y restaurar el orden de las predicciones, la diferencia máxima de probabilidad fue menor de 0,0000001. Invertir la secuencia temporal alteró la salida en los 1.915 perfiles de las ocho redes. Cambiar de signo los 26 componentes de gradiente afectó a entre 1.908 y 1.915 perfiles por red, usando una variación de probabilidad superior a una millonésima como criterio de sensibilidad.

Las salidas auxiliares se ordenaron en las 15.320 combinaciones de red y perfil. En todas se cumplió que la probabilidad de acertar con menos de medio segundo de error fue menor o igual a la de acertar con menos de un segundo, a su vez menor o igual a la probabilidad de cruce. Esta comprobación de coherencia deja abierta la cuestión de la calibración en otras poblaciones.

Las columnas siguientes son promedios de las métricas de cada semilla por separado. RPS es el error cuadrático medio de las probabilidades acumuladas a lo largo del tiempo. Brier mide el error cuadrático de las probabilidades de acertar dentro del margen indicado. Menor es mejor. Los desenlaces de suficiencia usan la media condicional de la red como estimación del T90.

| Agregación y distribuciones | RPS | Brier <0,50 s | Brier <1 s |
|---|---:|---:|---:|
| Media, una | 0,06201 | 0,11090 | 0,11089 |
| Adaptativa, una | 0,06000 | 0,11025 | 0,11115 |
| Media, cuatro | 0,06283 | 0,10437 | 0,11238 |
| Adaptativa, cuatro | 0,06015 | 0,10734 | 0,11108 |

En esta comprobación interna, la integración adaptativa redujo el RPS en ambos grupos. La mezcla de cuatro distribuciones tuvo un Brier menor para el margen de 0,50 s en los dos tipos de agregación. Los datos de 143 se usan para elegir los pesos, por lo que estas diferencias requieren un examen independiente.

## Cómputo y gasto

Las cuatro tareas L4 sumaron 25.600 pasos y 2.457.600 presentaciones de perfiles contando repeticiones. Los cuatro intervalos de entrenamiento se solaparon durante 14,38 s. Esta medida describe la concurrencia de los procesos y no cuantifica la ocupación de las GPU. La compilación tardó 555,13 s. Cada tarea tenía un límite de 900 s, con cero reintentos.

El coste estimado según la duración del servicio y la compilación fue de 0,1815 USD. Incluyendo toda la espera del cliente en cada región se calculan 0,3735 USD, por debajo de los 3 USD de esta ronda. La estimación acumulada alcanzó 23,8798 USD sobre el presupuesto de 100 USD. Se mantienen las tarifas supuestas en la ronda anterior, sin incluir transferencia, almacenamiento, impuestos, conversión o ajustes de factura.

Se retiraron los dos trabajos de Cloud Run, los dos contenedores privados de almacenamiento, las dos cuentas temporales y el repositorio de imágenes. Se comprobó la restauración de servicios habilitados y de las vinculaciones del proyecto para cuentas de servicio frente al inventario previo.
