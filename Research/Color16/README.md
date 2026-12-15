# Capilar 2.1.15 · Incertidumbre del cruce y reflejos

La app analiza el color de cuatro sectores del pulpejo. El reloj empieza con la retirada del operador. El resultado principal sigue siendo el cruce observado del 90 %. Este modelo local entra después de la decisión. Puede señalar un posible reflejo fijo y ofrecer un rango adicional dentro de **Ver T90 y motores → Rango experimental**. Los botones permiten inspeccionar los límites en la grabación cuando están disponibles.

Todo el entrenamiento y las pruebas se hicieron con simulaciones. No se usaron vídeos personales, respuestas de observadores ni la reserva 2.1.5. Estos resultados no establecen rendimiento clínico ni superioridad frente al conteo humano.

## Resultados sobre los mismos vídeos

La referencia del simulador es el tiempo desde el primer cuadro de retirada hasta el cruce continuo programado. En cada una de las dos series generales hay 480 recuperaciones completas, 240 controles sin recuperación válida y 80 cortes anteriores al T90. Cada tramo de duración aporta 96 recuperaciones al reunir ambas series. El primero va de 0,5 a menos de 1 s y los siguientes tienen un segundo de ancho hasta llegar a 10 s.

| Dos series generales | Original | Con el modelo |
|---|---:|---:|
| Vídeos completos con lectura | 332/960 (34,6 %) | 332/960 (34,6 %) |
| Solo intervalo | 308 | 308 |
| Cifra puntual | 24 | 24 |
| Cifras dentro del mayor de 0,15 s o el 5 % de la referencia | 18/24 | 18/24 |
| Lecturas falsas sobre controles | 4/480 | 4/480 |
| Cifras en vídeos cortados | 0/160 | 0/160 |
| Intervalos que incluyen la referencia | 303/332 (91,3 %) | 315/332 (94,9 %) |
| Anchura mediana | 4,59 s | 2,84 s |

Se comparó el intervalo de cada lectura, incluidas aquellas con cifra. Para 298 hubo un rango experimental y en 34 se conservó el anterior. Entre las 298 con cálculo se pasó de 274 a 286 aciertos. Hubo 18 ganancias y 6 pérdidas. Los cuatro falsos positivos fueron intervalos. En 53 de los 160 cortes se obtuvo una lectura sin cifra.

| Grupo | Lecturas | Incluían la referencia | Con la alternativa |
|---|---:|---:|---:|
| Guante | 162/480 | 149/162 | 153/162 |
| Sin guante | 170/480 | 154/170 | 162/170 |
| Varios dedos | 161/480 | 150/161 | 154/161 |
| Solo intervalo | 308 | 279/308 | 292/308 |
| Meseta sin confirmar o cambiante | 125 | 104/125 | 119/125 |
| Meseta estable | 207 | 199/207 | 196/207 |

Los grupos se superponen. La mejora se concentró en las lecturas sin meseta confirmada. Hubo un retroceso en las estables. En una **serie independiente de 5 a 10 s** hubo 176 lecturas entre 240 recuperaciones. De las 36 cifras, 33 quedaron en margen. Se pasó de 176 a 175 intervalos que contenían la referencia, con anchura mediana de 5,98 a 2,21 s. Hubo una lectura falsa entre 120 controles y ninguna cifra en 40 cortes.

## Qué se aprende

Se fijó un [plan](Plan.md) antes de evaluar los lotes de prueba. El desarrollo usó 2.194 lecturas sintéticas de las rondas 13 a 15 y 217 obtenidas de 600 vídeos nuevos de refuerzo. Cada una de las 2.092 semillas de entrenamiento aporta el mismo peso. El archivo histórico comprimido solo lleva variables y etiquetas sintéticas. Las etiquetas intervienen en el entrenamiento y la evaluación y quedan fuera de las entradas del modelo.

Los árboles de gradiente estiman dos cuantiles del error logarítmico relativo. Las 43 variables describen los tiempos, la estabilidad, la calidad de la señal y el cambio de los canales RGB en cuatro sectores. La calibración separó la meseta estable del resto y usó 392 lecturas de 960 escenas independientes. El [ajuste](resultados/ajuste.json) registra los factores y la huella SHA-256 que se comprobó antes de evaluar. En las dos series generales, usar solo tiempos incluía más referencias (323/332) con intervalos más anchos (mediana de 4,03 s).

El criterio previo penaliza la anchura y suma 40 veces la distancia fuera del intervalo. La pérdida media bajó de 6,71 a 4,69 en las generales. En 5.000 remuestreos pareados por escena el intervalo del 95 % para la diferencia fue de −2,83 a −1,37. La inclusión de la referencia fue del 94,6 % en la primera prueba y del 95,1 % en la réplica. Estas proporciones dependen del simulador y de la selección de vídeos con lectura. No expresan la probabilidad de acertar para una persona concreta.

## Reflejos y errores que pasaron inadvertidos

El detector se entrenó con 181 lecturas con reflejo fijo y 1.080 explícitamente sin reflejo. Se excluyeron las etiquetas desconocidas y los reflejos móviles. El umbral se fijó con 324 lecturas de calibración sin reflejo localizado. Si hay aviso y se calcula otro intervalo, este abarca también el original.

La prueba específica emparejó 240 escenas con y sin reflejo. Hubo lectura en ambas tomas de 48 pares, solo en la limpia de 110, solo con reflejo de 3 y en ninguna de 79. Las tasas de aviso se calculan sobre las tomas con lectura.

* Con reflejo fijo se avisó en 38 de 51. El intervalo contenía la referencia en 37 casos antes y 42 al usar la alternativa. Seis de los 38 rangos con aviso y tres de los 13 sin aviso fallaron. En uno de esos tres el intervalo anterior sí acertaba.
* Sin reflejo hubo 6 avisos equivocados entre 158 lecturas emparejadas y 6 entre 305 de las series generales. Son alertas sobre una lectura, distintas de medir una recuperación inexistente.
* Solo hubo una lectura general con reflejo móvil. No permite estimar el rendimiento en ese contexto.

Tras analizar los fallos se decidió mantener el rango cerrado por defecto y dejar visible una advertencia antes de abrirlo. El rango puede excluir el tiempo real incluso sin aviso de reflejo. No se reajustaron los parámetros con estas pruebas.

## Exportación

Las cuatro columnas finales del CSV del pulpejo y de revisión son `modelo_color_min_s`, `modelo_color_max_s`, `modelo_color_reflejo` y `modelo_color_estado`. Los tiempos están en segundos desde la retirada. La vista redondea hacia fuera a centésimas. La evaluación usa la precisión interna.

* `rango_experimental` indica que se calcularon ambos extremos. El indicador de reflejo vale 1 si se emitió aviso y 0 en caso contrario.
* `solo_luz` conserva el indicador y deja ambos tiempos vacíos si el color sigue cambiando o el extremo superior excede 40 s o el doble del anterior.
* `sin_evaluacion` deja los otros tres campos vacíos. Ocurre, por ejemplo, si faltan variables o el cruce observado queda fuera de 0,5 a 10 s o la cadencia equivalente en la retirada queda fuera de 19 a 37 cuadros por segundo.

## Reproducción

En macOS con Swift, FFmpeg 9.1, Python 3.12, NumPy 2.5.5, OpenCV 5.1, PyAV 19.1 y scikit-learn 1.10.0, desde la raíz y con un directorio de destino nuevo. Los vídeos ocuparon unos 4,8 GB.

```bash
PYTHON=python3 THREADS=6 bash Research/Color16/reproducir.sh banco-color
cmp banco-color/modelos/color.json Resources/ColorEnvelope.json
bash signal-test.sh
bash pulpejo-test.sh
```

Se generan 4.040 vídeos, de los cuales 600 son de refuerzo, 960 de calibración y 2.480 de prueba. El script escribe Informe.html, evaluacion.csv con las lecturas de recuperaciones completas y evaluacion.json con los [recuentos y resultados](resultados/evaluacion.json). El [control del reloj](resultados/reloj.txt) indica lote, vídeos, cuadros, exposiciones y error máximo de la marca temporal. Se comprobaron 2.525.862 cuadros.

Las 799 salidas con lectura de los lotes de prueba, incluidos controles y cortes, coincidieron entre Swift y Python con una tolerancia de 0,000000001. En una repetición directa sobre [48 vídeos de desarrollo y calibración](resultados/replay-dev.json) y [96 de prueba](resultados/repeticion.json) se preservaron todos los campos previos con y sin el modelo. La muestra se equilibró entre lecturas y rechazos para comprobar el comportamiento de ambos.
