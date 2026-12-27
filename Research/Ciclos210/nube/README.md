# Capilar 213 · Cuándo ayudan dos estimadores del tiempo

[Modelo](../train213.py) · [Entrenador](entrenar213.py) · [Banco](matrices.json) · [Pesos](pesos) · [Historial](Entrenamiento.json) · [Verificación en CPU](CPU.json) · [Recursos](Nube.json)

## Diseño

Se comparan cuatro familias con dos semillas cada una. La misma semilla usa el mismo muestreo de perfiles, generado de forma independiente de la inicialización de los pesos. Cada lote de 96 observaciones incluye 24 pares de recuperación y detención de una misma mano, más 48 perfiles históricos. Los índices de los pares y las fechas de referencia intervienen solo en las pérdidas y en las comprobaciones.

| Familia | Archivos de pesos | Corrección espacial y cromática | Estimadores temporales | Parámetros |
|---|---|---|---:|---:|
| 0 | 0 y 1 | Básica | 1 | 299.833 |
| 1 | 2 y 3 | Robusta | 1 | 300.038 |
| 2 | 4 y 5 | Básica | 2 | 299.963 |
| 3 | 6 y 7 | Robusta | 2 | 300.168 |

Cada modelo analiza 38 ventanas de 92 variables. Compara el nivel actual de color de tres regiones con las ventanas de 0,5 y 1,5 s antes y después. La red es bidireccional y requiere el video ya grabado. La corrección robusta pondera dos referencias exteriores y 13 zonas del pulpejo. Limita los impulsos de color aislados mediante la mediana del residuo común y la dispersión entre zonas. Estas intervenciones espaciales se prueban juntas.

Las familias 2 y 3 estiman dos distribuciones temporales que pueden solaparse en torno a 4,5 s. La red aprende cuánto pesa cada una a partir de toda la secuencia. La probabilidad de cruce se calcula por separado. En todos los modelos se verifica que la probabilidad de acertar dentro de 0,5 s sea menor o igual que la de acertar dentro de 1 s y esta, a su vez, menor o igual que la de cruce, con tolerancia numérica de 0,000002.

El banco es idéntico al [del ciclo 207](../../Ciclos204/nube/matrices.json), incluida la supervisión óptica. Se verificaron las huellas del archivo y de sus cuatro matrices antes de la carga. Google Cloud recibió perfiles sintéticos, el modelo y el entrenador. Las imágenes, los datos personales y los exámenes independientes quedaron fuera.

| Conjunto | Perfiles | Cruces | Controles | Detenciones entre 85 y menos de 90 % | Con referencia óptica |
|---|---:|---:|---:|---:|---:|
| Entrenamiento | 6.285 | 2.858 | 3.427 | 2.054 | 5.423 |
| Selección 143 | 1.915 | 862 | 1.053 | 589 | 1.819 |

## Límites de la comparación

La campaña 143 selecciona los pesos de menor pérdida de verificación. Las métricas de esta carpeta describen el desarrollo de las redes antes de los filtros del lector. La cobertura operativa y los falsos positivos requieren una evaluación separada en casos independientes. El estudio es sintético y queda pendiente su validación clínica.

El error temporal se calcula entre los 862 cruces verdaderos, incluso cuando el modelo habría dudado del cruce. Se usa la media de la distribución condicionada al cruce. Un acierto requiere un error absoluto estrictamente inferior a 0,5 s. Se compara la ponderación aprendida con una mezcla a partes iguales de los mismos estimadores, sin reentrenar. Esa sustitución permite separar el efecto inmediato de la ponderación del resto de la arquitectura.

Dos cálculos adicionales miden el margen de mejora utilizando la respuesta conocida. El primero elige la mejor de las dos medias para cada caso. El segundo proyecta la fecha verdadera sobre el intervalo entre ambas medias. Este último mide el límite de cualquier combinación convexa de esas dos medias fijas. Si ambas fechas se adelantan o retrasan en al menos medio segundo en el mismo sentido, ajustar solo la ponderación no puede corregir ese caso. Estos límites teóricos sirven para orientar la investigación.

## Prueba de sensibilidad

Se [perturba](impulsos.py) una ventana interior de cada uno de los 1.915 perfiles de selección, primero en la zona central y después en las 13 zonas a la vez. Se mantienen las referencias exteriores, las demás variables y los pesos. El impulso de ±0,12 en el canal verde equivale a multiplicar la señal lineal más 0,012 por exp(±0,03), según el [procesamiento de color](../../Ciclos168/campo168.py). La ventana y el signo se sortean una sola vez por perfil, independientemente del T90. Es una prueba de sensibilidad a una perturbación artificial en las entradas de la red. Queda fuera el procesamiento de cámara y de video.

Tras la estabilización, la zona central conservó en promedio el 63,86 % de la magnitud del impulso aislado y el 100 % del común, medido en la propia ventana. La suma de los cambios absolutos en las dos ventanas contiguas alcanzó respectivamente el 19,83 % y el 2,62 % de la amplitud inyectada. El suavizado redistribuye parte del cambio en el tiempo. Además, las ramas robustas ven tanto la señal corregida como la original. Una atenuación en la señal corregida no garantiza por sí sola una ganancia de estabilidad en la salida.

## Reproducción

Desde esta carpeta se puede verificar la integridad de los archivos y las cuentas con la biblioteca estándar de Python. Para reproducir la inferencia se necesitan NumPy y PyTorch, y para recalcular las métricas también se requiere el banco local de 213.

```sh
python3 auditar.py
python3 -B comprobar.py
python3 -B comprobar.py --banco ../../../build/ciclos210/banco213.npz
python3 -B impulsos.py --banco ../../../build/ciclos210/banco213.npz
```

## Comprobación local en la selección 143

La [verificación en CPU](CPU.json) reprodujo la pérdida de las ocho redes con una diferencia máxima de 0,00001434 frente a las L4. Los mejores pesos se seleccionaron entre los pasos 1.000 y 1.300. No hubo inversiones entre las probabilidades de acertar dentro de 0,5 s, de 1 s y de observar el cruce. Invertir el orden de los perfiles en el lote afectó en menos de 0,00000006 a las probabilidades de cada salida.

Los recuentos siguientes son promedios de las dos semillas por familia. La puntuación RPS mide el error cuadrático medio de la probabilidad temporal acumulada. La puntuación Brier evalúa la probabilidad de cruce con fecha correcta dentro de 0,5 s. Un valor menor es mejor en ambas. Las dos últimas columnas cuentan perfiles con probabilidad bruta de cruce superior a 0,90. Ese umbral de probabilidad es distinto del 90 % de recuperación del color.

| Familia | RPS | Brier de acierto | Cruces por encima de 0,90 sobre 862 | Controles por encima de 0,90 sobre 1.053 |
|---|---:|---:|---:|---:|
| 0 | 0,06072 | 0,11244 | 428,5 | 17,5 |
| 1 | 0,05978 | 0,10991 | 467,5 | 25,5 |
| 2 | 0,06141 | 0,11486 | 424,5 | 22,5 |
| 3 | 0,05957 | 0,11710 | 467,5 | 23,0 |

Una buena puntuación temporal global puede coexistir con más controles puntuados como cruces de alta confianza. El uso de cualquiera de estas probabilidades como decisión final requeriría comprobarlo con el lector completo y casos separados.

### Efecto de la ponderación temporal

La tabla cuenta fechas con error inferior a medio segundo entre los cruces verdaderos. La última columna indica el máximo teórico de aciertos si se pudiera elegir la mejor ponderación para cada perfil conociendo de antemano la respuesta.

| Familia | T90 simulado | Casos | Mitad y mitad | Aprendida | Mejor estimador a posteriori | Mejor mezcla a posteriori |
|---|---|---:|---:|---:|---:|---:|
| 2 | <3 s | 110 | 44 | 73,5 | 83 | 83 |
| 2 | 3–<6 s | 178 | 73 | 65 | 110,5 | 141,5 |
| 2 | 6–<8 s | 478 | 262,5 | 312 | 353,5 | 413 |
| 2 | 8–<10 s | 96 | 9,5 | 23,5 | 25,5 | 26,5 |
| 3 | <3 s | 110 | 48,5 | 66,5 | 76,5 | 76,5 |
| 3 | 3–<6 s | 178 | 73,5 | 67 | 104,5 | 144 |
| 3 | 6–<8 s | 478 | 285,5 | 317 | 359 | 428,5 |
| 3 | 8–<10 s | 96 | 9,5 | 27 | 32 | 33,5 |

Las dos familias perdieron aciertos entre 3 y 6 s al ponderar. Hay margen para estudiar la combinación en torno a 4,5 s. Entre 6 y 8 s, la familia 3 ganó 111,5 aciertos y perdió 80 al cambiar la ponderación, para una ganancia neta de 31,5. Conviene estudiar qué diferencia estos dos grupos y evitar concluir que todas las tomas mejoran.

Entre 8 y 10 s, la familia 3 se adelantó 1,29 s de media. En 62,5 de 96 casos ni siquiera la mezcla ideal de fechas fijas podría acertar. Para ese intervalo resulta prioritario investigar el origen de los errores compartidos y cuándo informar solo que se ha superado el límite de observación.

### Qué perturbaciones cambian las fechas

Los [resultados por red](Impulsos.json) comparan el desplazamiento absoluto medio del T90 estimado entre las 862 recuperaciones. Las columnas P95 son el promedio de los percentiles 95 de ambas semillas. Las cifras se expresan en segundos.

| Familia | Impulso central | P95 central | Impulso en 13 zonas | P95 en 13 zonas |
|---|---:|---:|---:|---:|
| 0 | 0,0032 | 0,0119 | 0,0425 | 0,1586 |
| 1 | 0,0034 | 0,0128 | 0,0411 | 0,1466 |
| 2 | 0,0039 | 0,0159 | 0,0470 | 0,1783 |
| 3 | 0,0038 | 0,0158 | 0,0410 | 0,1468 |

El impulso central apenas cambia la fecha, incluso sin corrección robusta. El impulso compartido afecta más. Al mantenerse invariables las referencias externas, el sistema puede confundir un cambio común en el pulpejo con un cambio del tejido. Sería útil probar alteraciones persistentes que afecten en distinta proporción al pulpejo y a las referencias. Estas cifras describen sensibilidad a una intervención concreta y no estiman su frecuencia en tomas reales.

## Ejecución y presupuesto

La construcción de la imagen duró 553,49 s. Se repitió la consulta de verificación de la cuenta tras una limitación temporal de Google. Los dos trabajos de Cloud Run ejecutaron cuatro tareas con una L4 por tarea, 4 CPU y 16 GiB, sin reintentos y con un límite de 900 s por tarea. Las cuatro completaron el entrenamiento. Se registraron 25.600 pasos y 2.457.600 presentaciones de perfiles contando repeticiones. Los intervalos de las cuatro tareas se solaparon durante 80,60 s. Este valor no cuantifica la utilización de las GPU.

Según las [tarifas de cálculo asumidas](Nube.json) en las rondas anteriores, la compilación y el tiempo de servicio sumaron 0,2257 USD. Al incluir la espera de los trabajos se estiman 0,3529 USD de los 3 USD reservados para esta ronda y un acumulado de 24,6616 USD sobre el límite de 100 USD. El cálculo excluye almacenamiento, transferencia, impuestos, conversión y ajustes de factura. No representa el saldo de créditos.

Tras guardar los pesos se eliminaron los dos trabajos de Cloud Run, los dos contenedores de almacenamiento, el repositorio de imágenes y las dos cuentas de servicio temporales. Se comprobó que la lista de servicios habilitados volviera al estado inicial y que las vinculaciones de cuentas de servicio en el proyecto coincidieran con las originales, sin altas ni bajas pendientes.
