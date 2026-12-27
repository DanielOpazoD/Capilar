# Capilar 67 · Seguir el mismo tejido durante la recuperación

17 de diciembre de 2026 · Laboratorio de investigación con videos simulados

**Se recuperaron cinco mediciones lentas que antes quedaban sin cifra. Las cinco tuvieron un error inferior a 0,5 s.** En el conjunto de evaluación se conservaron todos los tiempos anteriores y los mismos 15 falsos positivos. El principal avance fue mantener cada zona en su sitio cuando el color del dedo se vuelve parecido al de sus vecinos. El límite principal sigue siendo el giro con reflejos intensos.

La cobertura de los rellenos lentos todavía es del **6,0 %**. De 384 intentos, 361 quedaron sin cifra y 10 de las 23 cifras válidas tuvieron un error de al menos medio segundo. El resultado sirve para investigar el método. Falta validarlo en grabaciones humanas con referencias independientes. La aplicación Swift y el iPhone conservan su versión anterior.

## Cómo explorar el resultado

Abre `Laboratorio.html` en la carpeta de entrega. Funciona sin conexión. En el primer ejemplo, selecciona el centro y alterna entre la red sola y la corrección por contornos. Hacia el final la red sola se aleja del objetivo. El lado derecho muestra las coordenadas conocidas por el simulador. El segundo video comparte las primeras muestras con el primero y se detiene al 89,5 %. Hay nueve ejemplos elegidos para mostrar aciertos, abstenciones y errores, incluido un falso positivo que persiste. La tabla inferior incluye todos los videos de evaluación.

En el Mac, `Ver-Zonas-67.command` permite elegir una grabación vertical 9∶16 y ver las posiciones estimadas durante los primeros 16 s de archivo. Una zona oculta o incierta puede desaparecer del visor. El gráfico local muestra desplazamiento y carece de una referencia de verdad. El visor se limita a inspeccionar el seguimiento. La salida privada contiene imágenes del archivo elegido y queda en `Capilar/build/r67/privados` con acceso restringido al usuario. Conserva ese HTML en privado.

## Qué se midió

El inicio corresponde al **primer movimiento de retirada del operador**, incluso si el pulpejo sigue parcialmente cubierto. El T90 es el tiempo hasta recuperar el 90 % del cambio ponderado en el tejido comprimido del simulador. La observación termina como máximo 10 s después de la retirada simulada. La duración del archivo incluye la maniobra previa. Las curvas que aún siguen activas al cierre son controles sin cruce observado.

Se cuenta una cifra como válida si existe un cruce y la decisión se tomó después de alcanzarlo. Un **acierto** exige además un error absoluto estrictamente menor de 0,5 s. Los promedios de error utilizan solo las cifras válidas. La cobertura utiliza todos los videos con cruce, incluidas las abstenciones. Se registran como falsos positivos las cifras sobre controles y las anticipaciones, estas últimas también por separado. El 89,5 % se eligió para poner a prueba el umbral del instrumento. Su significado pronóstico queda fuera del experimento.

### Resultados emparejados en 2.304 videos

| Indicador | Previo | 67 inicial | 67 con cinco inicios posibles |
|---|---:|---:|---:|
| Cifras válidas de 6 a 9,5 s | 18/384 | 31/384 | 23/384 |
| Cobertura de lentos | 4,69 % | 8,07 % | 5,99 % |
| Aciertos lentos sobre todos los lentos | 8/384 | 19/384 | 13/384 |
| Aciertos entre las cifras lentas válidas | 44,4 % | 61,3 % | 56,5 % |
| Error absoluto medio en lentos | 0,604 s | 0,445 s | 0,524 s |
| Cifras válidas en todas las duraciones | 144/768 | 158/768 | 149/768 |
| Cobertura en todas las duraciones | 18,75 % | 20,57 % | 19,40 % |
| Aciertos en todas las duraciones | 88/768 | 100/768 | 93/768 |
| Error absoluto medio en todas las duraciones | 0,505 s | 0,481 s | 0,496 s |
| Falsos positivos en controles | 15/1.536 | 18/1.536 | 15/1.536 |
| Anticipaciones entre los cruces | 0/768 | 0/768 | 0/768 |

La decisión inicial introdujo tres cifras falsas en videos que se detuvieron muy cerca del 90 %. Las tres desaparecieron con la comprobación de estabilidad. Esta protección descartó también nueve lecturas válidas, siete de ellas acertadas. Quedaron los mismos 15 errores del lector previo, 11 en detenciones de curva corta, 3 en los gemelos lentos y 1 en un control todavía activo al cierre. Ninguno en los controles sin cambio de absorción. Ningún acierto nuevo compensa un falso positivo en otra mano.

| Evaluación | Cifras lentas, antes → después | Aciertos lentos | Error absoluto medio en lentos | Falsos positivos | Controles |
|---|---:|---:|---:|---:|---:|
| Principal, 144 manos | 8 → 9 | 3 → 4 | 0,778 → 0,705 s | 7 → 7 | 576 |
| Otra exposición y compresión, 80 manos | 4 → 6 | 2 → 4 | 0,562 → 0,435 s | 3 → 3 | 320 |
| Réplica adicional, 160 manos | 6 → 8 | 3 → 5 | 0,399 → 0,387 s | 5 → 5 | 640 |

La ganancia de cobertura lenta fue de **1,30 puntos porcentuales**. El intervalo descriptivo del 95 % fue de +0,26 a +2,60 puntos en 10.000 remuestreos emparejados por mano. Cada réplica individual tiene incertidumbre amplia. Con cero manos que presentaron un nuevo falso positivo de 384, el límite superior unilateral del 95 % sería 0,78 % por mano de seis videos bajo el supuesto de ensayos independientes con igual riesgo. Para la réplica adicional sola es 1,85 %. Son límites del experimento sintético, sujetos a la selección de variantes y al uso del mismo generador. La tasa observada de falsos positivos totales en controles fue 0,98 %.

### Las cinco cifras adicionales

| Mano simulada | T90 programado | T90 calculado | Error absoluto | Última muestra necesaria tras la retirada real del simulador |
|---|---:|---:|---:|---:|
| 2404102 | 7,665 s | 7,541 s | 0,124 s | 9,667 s |
| 2405047 | 7,131 s | 7,279 s | 0,149 s | 9,750 s |
| 2405079 | 8,434 s | 8,221 s | 0,213 s | 9,750 s |
| 2407035 | 6,954 s | 6,524 s | 0,430 s | 9,650 s |
| 2407098 | 6,785 s | 7,054 s | 0,269 s | 9,958 s |

El error absoluto medio de las cinco fue 0,237 s. Los decimales permiten auditar las diferencias. El muestreo de la red fue de cuatro imágenes por segundo. La confirmación llegó entre 1,32 y 3,17 s después de cada cruce real. La decisión de recuperar una abstención requiere conocer el resultado del lector previo al terminar el archivo.

### Dónde funcionó y dónde falló

| Subgrupo de lentos | Videos | Cifras válidas, antes → después | Aciertos, antes → después |
|---|---:|---:|---:|
| 6 a menos de 7 s | 108 | 12 → 14 | 6 → 8 |
| 7 a menos de 8 s | 113 | 4 → 6 | 2 → 4 |
| 8 a menos de 9 s | 110 | 0 → 1 | 0 → 1 |
| 9 a 9,5 s | 53 | 2 → 2 | 0 → 0 |
| Estable | 96 | 13 → 16 | 5 → 8 |
| Movimiento habitual | 96 | 5 → 7 | 3 → 5 |
| Giro y reflejos intensos | 192 | 0 → 0 | 0 → 0 |
| Con guante | 190 | 6 → 8 | 3 → 5 |
| Sin guante | 194 | 12 → 15 | 5 → 8 |
| Dos dedos | 254 | 12 → 16 | 3 → 7 |
| Tres dedos | 130 | 6 → 7 | 5 → 6 |
| Curva simple | 136 | 6 → 8 | 5 → 7 |
| Curva con pausa | 117 | 6 → 9 | 3 → 6 |
| Curva de dos componentes | 131 | 6 → 6 | 0 → 0 |

Las filas de diferentes dimensiones se solapan. El lector adicional admite solo estimaciones de 5,70 a 8,85 s por diseño. Tiene una limitación estructural para los cruces más cercanos al final. Las cifras previas se conservaron sin aplicar ese intervalo.

## ¿Seguimos la misma piel?

Cada dedo simulado tiene una superficie con coordenadas propias. Se eligieron un centro, cuatro zonas interiores y ocho periféricas sobre la huella de compresión. Cada una tiene posición, visibilidad, cambio local y déficit de recuperación. La proyección de estas 13 zonas se recalcula a medida que la piel se deforma y la cámara se mueve. Son distintas de las 13 bandas de demora del simulador, cuya dirección cambia de una mano a otra. El T90 global se obtiene para la huella completa.

Las imágenes se procesan desde el inicio del archivo. Cuando aparecen varios dedos similares puede faltar información para saber cuál será presionado. Tras identificar la retirada, se reconstruye retrospectivamente la posición anterior. Entre el contacto y la retirada, las zonas tapadas carecen de una observación óptica directa. La red puede estimar una posición, pero se ocultan los puntos sin apoyo visual. En las simulaciones lentas el error medio de la posición inicial reconstruida fue de 0,93 píxeles sobre 4.992 posiciones. La referencia antes de presionar se utiliza para comprobar la concordancia final. Su color no define el valor del T90.

Se combinaron tres redes causales con escalas temporales distintas, entrenadas con secuencias BGR de 48 × 80 y 4 muestras por segundo. Cada modelo produce mapas de localización de 24 × 40 por zona, visibilidad, cambio local, indicadores de cruce y estimaciones temporales. En el entrenamiento se recortó aproximadamente el 30 % de los inicios hasta la fase de presión. Los miembros de una misma familia compartieron aumentos de color, reflexión horizontal y corte. El modelo recibe imágenes. La lectura posterior utiliza las marcas de captura para convertir los cambios en segundos.

El registro visual compara cada imagen con una referencia que se toma a partir de 0,5 s tras el inicio estimado. Usa flujo óptico de ida y vuelta, ajuste robusto de movimiento local y una corrección por zona. Si la red vuelve a localizar el objetivo lejos de la referencia, pierde peso. Al volver siempre a la referencia inicial se limita la acumulación de deriva.

| Error en zonas visibles después de despejarse el pulpejo | Solo red | Posición fija | Red y registro |
|---|---:|---:|---:|
| Error medio de posición, 193.282 observaciones | 2,207 px | 1,624 px | 0,847 px |
| Error desde los 6 s, 80.638 observaciones | 3,228 px | — | 0,874 px |
| Desviación mayor de 5 píxeles | 11,63 % | — | 0,34 % |

Las observaciones repetidas en una mano están correlacionadas. La referencia fija para esta métrica conserva la posición en el primer fotograma totalmente despejado según el simulador. Incluso con el registro, en el 11,3 % de las observaciones había un centro vecino de la misma huella más próximo que el centro asignado. Esto indica ambigüedad entre zonas cercanas y no prueba un cambio de dedo. El error absoluto medio del inicio de retirada estimado en los 384 videos lentos fue de 0,021 s. Al recortar el inicio a unos 1,2 s antes de la retirada, en plena presión, el error medio de posición posterior fue 0,836 px. Este ensayo evalúa seguimiento. Sin reposo suficiente se desactiva la vía de rescate.

### ¿Cuánto aporta mover los puntos?

Después de cerrar los resultados se repitió la decisión con los mismos pesos, predicciones neuronales y controles de estabilidad, cambiando dónde se muestrea el color. La referencia fija de esta prueba se obtiene a partir de la retirada estimada más 0,5 s. Las coordenadas exactas sustituyen solo al muestreo óptico en una prueba de diagnóstico separada.

| Coordenadas para el muestreo óptico | Aciertos añadidos | Falsos positivos nuevos | Error medio de las cifras añadidas |
|---|---:|---:|---:|
| Fijas | 2 | 0 | 0,372 s |
| Red sola | 2 | 0 | 0,339 s |
| Red con registro | 5 | 0 | 0,237 s |
| Coordenadas conocidas del simulador | 6 | 0 | 0,220 s |

Los mismos dos aciertos de la referencia fija se conservaron con el registro. La variante que conoce las posiciones del simulador acertó seis casos en total, cuatro compartidos con los cinco del registro. Este diagnóstico no representa un techo de rendimiento ni interviene en las decisiones de Capilar.

**Giro y reflejo intenso.** Entre 192 videos lentos, en 191 falló la comprobación del color final frente al reposo y en 186 el indicador temporal quedó bajo el umbral. Ambas razones pueden coexistir. Con las posiciones conocidas también falló la comprobación del color en 191 y no se obtuvo ninguna cifra. Por tanto, mejorar la localización por sí sola resultó insuficiente en esta variante. Giro y reflejo se combinaron en esta condición, lo que impide atribuir el fallo a uno de los dos. La próxima prueba útil sería cruzar ambos factores de forma independiente, manteniendo idénticos el tejido y la curva, y medir si la compensación de iluminación elimina la discrepancia sin confundir un cambio de luz con una recuperación. Las curvas de dos componentes merecen una prueba separada.

## Cómo se decidió cuándo informar

El comparador es el lector 63 protegido, conservado en el laboratorio después de las rondas 65 y 66. El veto de 66 no se adoptó. La extensión 67 solo examina abstenciones y mantiene cada cifra previa, su origen y su instante de disponibilidad. La reserva 2.1.5 quedó fuera de todo el trabajo.

1. Se estima la retirada por una transición persistente tras la oclusión. Se combinan umbrales de visibilidad, cromaticidad logarítmica central y periférica, referencia simultánea de falange, acuerdo espacial y dinámica tardía. El primer instante elegible se muestrea al menos 9,45 s tras la retirada estimada. Si falta suficiente evidencia, el sistema se abstiene.
2. En 352 manos adicionales se aprendieron un clasificador de cruce con 260 árboles, una regresión con 180 árboles y una regresión lineal regularizada. La cifra propuesta combina 42 % de regresión por árboles, 28 % de regresión lineal y 30 % de estimación neuronal. Esta última incluye el tiempo deducido al descontar la demora desde el cruce. El reposo puede vetar una propuesta y se evalúa con y sin compensación parcial de la falange.
3. Entre cinco indicadores comparados en desarrollo se eligió la puntuación temporal media de las redes. La regla inicial quedó registrada en `Politica.json`. Ese valor no es una probabilidad clínica calibrada. El objetivo de selección ponderó los aciertos lentos y penalizó los errores. No se ajustaron umbrales con las tres pruebas de evaluación.
4. En desarrollo, retrasar el origen unos 83 ms produjo un falso positivo adicional y retrasarlo 100 ms produjo dos. Se conservó la regla inicial como comparación y se fijó la comprobación de cinco inicios en `Replicar.md`. Deben coincidir la retirada estimada y cuatro variantes desplazadas ±0,10 y ±0,20 s, con todas las propuestas aceptables y una diferencia máxima entre tiempos de 0,50 s. Se conserva la cifra central y se espera a la última ventana utilizada. En desarrollo los cuatro ensayos externos de ±83 y ±100 ms dieron cero falsos positivos nuevos con esa protección.
5. Se comprobaron 160 secuencias sustituyendo el futuro por ruido y truncando el video. La mayor diferencia anterior al cambio fue cero con ruido y 0,00000382 al truncar. En 384 pares de videos con inicio idéntico la diferencia máxima de salida antes de la bifurcación fue cero. Al final, el indicador neuronal ordenó correctamente 308 de 384 pares. Un criterio basado solo en el reloj empataría todos. Esta comparación mide discriminación entre dos señales, separada de la emisión de una cifra.
6. Para cada una de las cinco mediciones adicionales, se decodificó de nuevo el MP4 hasta la última muestra utilizada. Se reprodujeron las cinco con diferencias inferiores a 0,001 s. Al quitar la muestra final, los cinco resultados volvieron a la abstención.

Las dos consultas a Fable 5.2 con esfuerzo máximo orientaron la prueba de gemelos y la perturbación del origen temporal. Gemini 4 Neon con esfuerzo XHigh propuso el seguimiento material, referencias simultáneas, recortes en contacto y corroboración temporal. Las decisiones finales y las cifras proceden de las pruebas reproducibles de este directorio.

## Datos y cómputo

| Partición | Manos | MP4 | Finalidad |
|---|---:|---:|---|
| Entrenamiento | 512 | 2.048 | Aprender las redes en GPU |
| Verificación | 64 | 256 | Elegir la iteración de cada red |
| Puente | 352 | 2.112 | Aprender la combinación de señales |
| Ajuste | 208 | 1.248 | Elegir la regla y someterla a perturbaciones |
| Examen principal | 144 | 864 | Medir con la regla congelada |
| Otra cámara simulada | 80 | 480 | Cambiar exposición y compresión |
| Réplica | 160 | 960 | Alternar ambas configuraciones con manos adicionales |
| **Total** | **1.520** | **7.968** | Sin contar el piloto de seis manos |

Se comprobó que las semillas de las manos y los hashes de los MP4 no se repiten entre particiones. Los estudios comparten el simulador de la ronda 65. Los parámetros de exposición modificados también aparecen en parte del conjunto puente. El ensayo de cámara mide transferencia a otras manos con esos parámetros. Las cámaras físicas y la diversidad de pacientes continúan pendientes.

Cada mano de evaluación aporta un cruce de 1,2 a 5,88 s, uno de 6 a 9,5 s y cuatro controles. Dos se quedan al 89,5 %, uno carece de cambio de absorción y otro sigue activo al cierre. El gemelo lento comparte las imágenes muestreadas hasta el punto de divergencia. Hubo fuentes a 20, 24 y 30 fps.

Tres tareas paralelas de Google Cloud Run utilizaron una **NVIDIA RTX PRO 6000 Blackwell Server Edition** cada una. Se enviaron únicamente secuencias sintéticas de entrenamiento y verificación y el código necesario. Por red se ejecutaron 5.400 pasos de 12 ejemplos con 305.261 parámetros. Hubo 194.400 presentaciones con repeticiones. Se seleccionaron los pasos 3.600, 5.400 y 5.100 por verificación. Los tiempos internos de las tareas fueron 116,45, 117,60 y 117,01 s. Los registros y hashes están en `Entrenamiento.json`.

La estimación de cómputo fue de **US$0,87** usando 309,73 s de tiempo de cliente por tarea, 20 vCPU, 80 GiB y una GPU por tarea, más 502,87 s de construcción. Se usaron las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). La estimación excluye almacenamiento, transferencias e impuestos. No se comprobó el cargo final ni la aplicación de créditos. Los recursos temporales se retiraron y se verificó la restauración de la configuración previa. Véase `Nube.json`.

## Reproducir y auditar

El archivo `Evaluacion-67.csv` de la entrega reúne las 2.304 filas de los tres exámenes. `T` es el tiempo simulado y queda vacío en controles. `start` registra el inicio simulado dentro del archivo. `onset` y `at` indican la retirada estimada y la disponibilidad de la decisión. `base_seconds`, `inicial_seconds` y `estable_seconds` son los T90 emitidos por las tres variantes. `estimate` incluye propuestas descartadas y no debe contarse como salida. Las columnas `new` y `newFP` permiten revisar cada cambio. `Resultados.json` recoge los cortes por subgrupo y el protocolo se divide en `Plan.md`, `Adenda.md` y `Replicar.md`.

La función `Lector67().medir(frames, tiempos, previo=evento)` de `lector67.py` se aplica a un archivo terminado. Recibe un arreglo uint8 BGR de forma N × 80 × 48 × 3 con hasta 64 muestras a 4 Hz desde el inicio y los segundos de captura. Devuelve el evento previo intacto si existe. Con una abstención explícita (`previo=None`) devuelve un evento con `onset`, `at` y `t90`, o bien `None`. La función no genera por sí misma el evento del lector anterior. Para usarla en el estudio se importa el resultado de referencia guardado por `referencia67.py`.

La reproducción individual en el Mac volvió a decodificar los 2.304 MP4 desde sus imágenes y utilizó las decisiones previas guardadas. Se conservaron las 159 cifras existentes, se añadieron 5 y hubo 2.140 abstenciones. Ninguna decisión difirió de la evaluación por lotes. La mayor diferencia temporal fue inferior a 0,000001 s en ese equipo. El resumen se guarda en `Reproduccion.json`.

En la carpeta de entrega, `Codigo-67.zip` contiene los fuentes y pesos de esta ronda. Para ejecutarlos en otra copia del proyecto hay que conservar la ruta `Capilar/Research/Zonas67` y las rondas anteriores. El HTML de simulación se puede abrir por sí solo. El entorno local usó Python 3.12, PyTorch 2.15, NumPy 2.5.5, OpenCV 5.1, scikit-learn 1.10 y FFmpeg con libx264. Los videos generados y las matrices intermedias ocupan unos 12 GB en `Capilar/build/r67` y están excluidos de Git.

Desde `Capilar/Research/Zonas67` se pueden ejecutar las pruebas y el visor privado.

```bash
export P="${P:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
"$P" -B pruebas67.py
./Ver-Zonas-67.command
```

Con los MP4 se ejecutan nueve pruebas. Tres dependen del banco local y se omiten cuando falta la réplica. La secuencia siguiente reconstruye el análisis con los pesos guardados. Utiliza solo cómputo local. Se recomienda usar una copia limpia para conservar los resultados de esta ejecución.

```bash
export P="${P:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
"$P" -B banco67.py piloto entrena verifica paquete ajuste
"$P" -B puente67.py
"$P" -B referencia67.py ajuste
"$P" -B inferir67.py ajuste puente corte-ajuste causal
"$P" -B registro67.py ajuste puente
"$P" -B seguimiento67.py ajuste corte-ajuste
"$P" -B relevo67.py fijar
"$P" -B evaluar67.py ajuste
"$P" -B ancla67.py ajuste
"$P" -B estabilidad67.py ajuste estres
for grupo in examen camara; do
    "$P" -B banco67.py "$grupo"
    "$P" -B referencia67.py "$grupo"
    "$P" -B inferir67.py "$grupo" "corte-$grupo"
    "$P" -B registro67.py "$grupo"
    "$P" -B seguimiento67.py "$grupo" "corte-$grupo"
    "$P" -B evaluar67.py "$grupo"
    "$P" -B ancla67.py "$grupo"
    "$P" -B estabilidad67.py "$grupo"
done
"$P" -B replica67.py
"$P" -B medir_replica67.py
"$P" -B contraste67.py
"$P" -B reproducir67.py
"$P" -B entregar67.py
"$P" -B visor67.py
"$P" -B pruebas67.py
NODE_PATH="$PWD/../../build/r46/check/node_modules" B="$PWD/../../build/r67" node verificar67.cjs ../../../outputs/Capilar-67/Laboratorio.html
```

La comprobación de navegador requiere Chrome y playwright-core. Acepta un HTML local con oclusión inicial como segundo argumento. El paso `relevo67.py fijar` verifica igualdad exacta con la política registrada. Un cambio de plataforma o códec puede modificar los decimales. En tal caso hay que documentar la diferencia y mantener la regla congelada al comparar. Para aprender de nuevo los árboles en una copia independiente se ejecuta `relevo67.py puente` después del registro del conjunto puente. Reentrenar cambia los hashes y requiere una evaluación nueva.

Para repetir el entrenamiento de las redes en un experimento separado, el contenedor requiere `red67.py`, `entrenar67.py` y `build/r67/banco67.npz` juntos, PyTorch 2.15.0 con CUDA 13.2, NumPy y google-cloud-storage. Hay tres tareas con `CLOUD_RUN_TASK_INDEX` 0, 1 y 2, un proyecto en `PILOTO_PROYECTO` y un destino nuevo en `PILOTO_SALIDA`. El programa `python entrenar67.py` verifica la GPU y sube pesos y registros sin sobrescribir resultados anteriores. El código de verificación está en `paquete67.py`. Los comandos anteriores de reproducción local no crean recursos en Google Cloud.
