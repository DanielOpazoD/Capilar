# Capilar 183 · Entrenamiento de cuatro variantes en L4

## Qué aprendió cada familia

El programa compara dos resoluciones espaciales y dos formas de seleccionar el lote. Cada combinación utiliza las mismas dos semillas. Los modelos procesan la toma completa con capas recurrentes bidireccionales y devuelven una distribución en 38 intervalos y una clase sin cruce dentro del horizonte. Solo permiten evaluación retrospectiva.

| Índices | Entradas visibles | Elección del cuarto perturbado |
|---|---:|---|
| 0 y 1 | 66 | Uniforme |
| 2 y 3 | 192 | Uniforme |
| 4 y 5 | 66 | Mayor incertidumbre entre cuatro candidatos |
| 6 y 7 | 192 | Mayor incertidumbre entre cuatro candidatos |

Cada lote incluye 96 secuencias. De ellas, 72 se eligen al azar y 24 proceden de un grupo de 96 perfiles perturbados. La rama activa elige dentro de grupos de cuatro mediante la incertidumbre del modelo actual, con la red en modo de evaluación. Es un muestreo adaptativo de ejemplos ya etiquetados. La selección no requiere etiquetar casos clínicos.

En los dos brazos de 66 entradas, se anulan 126 variables antes de codificar el tejido. Se conservan las medias RGB y la calidad de las 13 zonas junto con 14 variables de referencia. Las ramas densas mantienen además medidas locales de cada zona y nueve descriptores globales. Ambas comparten la arquitectura. [Extracción de los descriptores](../atlas181.py) · [Definición y entrenamiento](../train183.py).

## Integridad y límites de la comprobación

Se cotejaron las cuatro matrices con los perfiles sintéticos locales y se comprobó que no compartían manos entre campañas. Las campañas 125, 131 y 137 aportaron 5.709 perfiles. La verificación usó 1.915 de 143. Las cuatro reúnen 956 manos con perfiles. Se excluyeron nombres de archivo, variables de identidad, imágenes y semillas de las matrices subidas. [Huellas y dimensiones](matrices.json) · [Procedencia](../Banco183.json).

Cada tarea entrenó dos modelos en una GPU L4 y guardó los pesos con la menor pérdida de verificación registrada. La campaña 143 participó en esa selección. Sus métricas sirven para identificar problemas técnicos, sin estimar el desempeño independiente del lector. La selección de pesos se verifica mediante [las fichas](Entrenamiento.json). La [comprobación local](CPU.json) contrasta la pérdida y la sensibilidad al orden temporal, a la permutación de los elementos del lote y a la inversión del detalle.

## Reproducir las verificaciones

Desde Research/Ciclos180/nube con Python 3.12 y las aserciones habilitadas. La primera orden requiere únicamente la biblioteca estándar. Las siguientes necesitan NumPy, PyTorch y las matrices del desarrollo local.

```sh
python3.12 -B auditar.py
python3.12 -B comprobar.py --banco ../../../build/ciclos180/banco183.npz
python3.12 -B sondas.py ../../../build/ciclos180/banco183.npz ../../../build/ciclos180/celdas143.npz
```

La [imagen de trabajo](Dockerfile) ejecuta el [entrenador](entrenar183.py). La carpeta de solo lectura contiene entrenar183.py, train183.py y banco183.npz. Las dos regiones usan GRUPO 0 y 1. Los índices de tarea 0 y 1 por región definen de forma única la pareja de modelos. Se requiere un bucket privado de resultados bajo PILOTO_SALIDA y su proyecto bajo PILOTO_PROYECTO. La cuenta temporal puede leer los insumos y crear objetos únicamente bajo resultado/. Los límites fueron dos tareas por región, 900 s por tarea, cero reintentos y 1.200 s de compilación.

## Sensibilidad de los modelos entrenados

Cada red completó 2.700 pasos. Las 8 redes sumaron 21.600 pasos y 2.073.600 presentaciones de perfiles con repeticiones. Cada red tiene 209.210 parámetros. Los puntos elegidos por pérdida se situaron entre los pasos 1.000 y 1.600. La diferencia máxima de pérdida al repetir el cálculo en CPU fue de 0,00002265. Invertir el orden del lote y restaurar el orden original de las salidas reprodujo todas las probabilidades.

La [prueba de sensibilidad](Sondas.json) promedia las probabilidades de las dos semillas por familia. Se calcula la puntuación de probabilidad ordenada (RPS) como media del error cuadrático de la probabilidad acumulada para cada uno de los 38 instantes. Un valor menor representa una distribución más cercana a la etiqueta del simulador. Los casos sin cruce conservan su masa en la clase 39.

| Entradas | Muestreo | Original | Invertir el detalle | Invertir las referencias | Invertir la secuencia | Rotar la corona |
|---|---|---:|---:|---:|---:|---:|
| 66 | Uniforme | 0,05712 | 0,05712 | 0,06633 | 0,17715 | 0,05712 |
| 192 | Uniforme | 0,05788 | 0,08166 | 0,06917 | 0,17196 | 0,05788 |
| 66 | Activo | 0,05810 | 0,05810 | 0,06497 | 0,16761 | 0,05810 |
| 192 | Activo | 0,05985 | 0,08288 | 0,07126 | 0,17065 | 0,05985 |

Invertir solo el detalle significa invertir el orden temporal de sus 126 variables y mantener fijas las 66 de base. Esta intervención cambió las 1.915 salidas en cada red densa. En los brazos de 66 entradas se mantuvieron todas las salidas. La inversión de las dos referencias de iluminación también empeoró la RPS en los cuatro brazos. Estas alteraciones pueden producir señales incompatibles entre sí. Cuantifican dependencia de la señal. Para determinar qué opción es más útil conviene comparar directamente las predicciones de las cuatro familias sobre los videos intactos del examen nuevo.

La última columna aplica el mismo desplazamiento circular de tres posiciones a las ocho trayectorias de la corona, en todas las ventanas. La diferencia absoluta máxima de cualquier probabilidad promediada por familia quedó por debajo de 0,00000066. La arquitectura comparte codificador por zona y agrega la periferia mediante media y máximo. Retiene las trayectorias y las agrupaciones radiales, pero una permutación coherente entre sectores externos no altera el resumen. La prueba se realiza en descriptores y no equivale a girar el dedo delante de la cámara.

## Cómputo y gasto

Las cuatro tareas L4 se repartieron entre us-east4 y us-central1. El entrenamiento de dos tareas se solapó durante 109,2 s en total. Esta estimación se basa en los intervalos registrados por los procesos, sin medir utilización real de los núcleos. La compilación duró 464,64 s.

La estimación por duración de los trabajos y compilación es de 0,1961 USD. Con la espera completa del cliente para cada trabajo asciende a 0,3090 USD y el acumulado desde el ciclo 77 alcanza 22,8663 USD. Se mantienen los supuestos de costo del ciclo anterior. El cálculo no incluye almacenamiento, transferencia, conversión, impuestos o ajustes de la factura. [Registro de ejecución y cierre](Nube.json).

Se verificó la eliminación de los dos trabajos, los dos contenedores de almacenamiento, el repositorio de imágenes y las dos cuentas temporales. Los servicios habilitados y las vinculaciones de cuentas de servicio coincidieron con los inventarios previos al cierre.
