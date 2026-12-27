# Capilar 30 · Tiempo de recuperación del pulpejo

El objetivo es estimar el tiempo desde el primer movimiento de retirada del dedo del operador hasta que el pulpejo recupera el 90 % de la señal. En los bancos simulados el T90 de referencia corresponde al momento en que queda el 10 % del déficit de perfusión programado. El color registrado por una cámara puede evolucionar de otra forma. Estas pruebas de ingeniería no acreditan precisión clínica, equivalencia con un método de referencia en personas ni superioridad sobre observadores humanos.

**Decisión.** Mantener la versión 30 en el laboratorio. En el examen principal se consiguieron 70 aciertos más y 142 falsos positivos menos, con 52 lecturas menos. La precisión entre lecturas está lejos del objetivo y un mismo fenómeno todavía puede recibir resultados distintos al cambiar el ruido. Las aplicaciones de macOS y iPhone conservan su motor.

[Plan acordado antes de evaluar](Plan.md) · [Prueba posterior](Segunda.md) · [Datos de la comparación principal](datos/Resultados.json) · [Tiempos de cálculo](datos/coste30.json)

## Qué cuenta como éxito

Una lectura es una cifra en un video con recuperación. Un acierto requiere error absoluto estrictamente inferior a 0,50 s. El porcentaje de aciertos sobre todas las recuperaciones incluye los rechazos en el denominador. Un falso positivo es cualquier cifra en un control sin recuperación. Una lectura imprecisa en un video con recuperación se contabiliza como error temporal.

Se compararon los mismos 5.328 archivos de 648 familias, con 3.408 recuperaciones y 1.920 controles. Las cifras de Capilar 29 se recalcularon en estas escenas. La tasa de falsos positivos del 6,14 % de la ronda histórica correspondía a otros controles.

| Objetivo | Capilar 29 | Capilar 30 | Meta |
|---|---:|---:|---:|
| Recuperaciones con cifra | 2.190 · 64,3 % | 2.138 · 62,7 % | ≥ 90 % |
| Aciertos entre las cifras | 939 · 42,9 % | 1.009 · 47,2 % | ≥ 90 % |
| Aciertos sobre las 3.408 recuperaciones | 27,6 % | 29,6 % | ≥ 81 % |
| Error absoluto medio en lecturas | 1,006 s | 0,887 s | < 0,25 s |
| Errores de 2 s o más | 311 | 240 | Reducir |
| Controles con cifra | 174 · 9,06 % | 32 · 1,67 % | < 1 % |
| Lecturas en las 1.668 recuperaciones de 6 s o más | 1.111 · 66,6 % | 1.050 · 62,9 % | ≥ 90 % |
| Aciertos entre las lecturas lentas | 373 · 33,6 % | 393 · 37,4 % | ≥ 90 % |
| Error absoluto medio en lecturas lentas | 1,299 s | 1,130 s | < 0,25 s |

El beneficio de **2,05 puntos porcentuales** en aciertos sobre todas las recuperaciones tiene un intervalo del 95 % de +0,23 a +3,84 puntos. Para cobertura el cambio es de −1,53 puntos (−3,70 a +0,65). Para falsos positivos es de −7,40 puntos (−9,06 a −5,78). En lentos, la mejora de +1,20 puntos sobre todas las recuperaciones es incierta (−1,17 a +3,57). La cobertura en lentos bajó 3,66 puntos (−6,23 a −1,13). Se remuestrearon 10.000 veces familias completas dentro de cada banco, emparejando los lectores. Estos intervalos describen variación en el simulador.

### Efecto de cambiar el reloj y de cambiar los rechazos

| Estrategia | Lecturas | Aciertos | Error absoluto medio | Falsos positivos |
|---|---:|---:|---:|---:|
| 29 | 2.190 | 939 | 1,006 s | 174 |
| Corrección lineal de 29 | 2.190 | 854 | 1,060 s | 174 |
| Reloj de 30 con admisiones de 29 | 2.190 | 1.008 | 0,919 s | 174 |
| 30 principal | 2.138 | 1.009 | 0,887 s | 32 |
| 30 con umbral más permisivo | 2.535 | 1.148 | 0,928 s | 67 |
| Modelo compacto | 1.790 | 841 | 0,879 s | 28 |

En 1.873 lecturas comunes, los aciertos subieron de 831 a 899 y el error absoluto medio bajó de 0,952 a 0,867 s. La diferencia media de −0,084 s tiene un intervalo del 95 % de −0,115 a −0,052 s. En las 265 lecturas incorporadas hubo 110 aciertos. Entre las 317 que se perdieron había 108 aciertos. De los 1.270 videos con recuperación sin cifra, 366 fallaron el seguimiento y 904 no superaron la detección. El seguimiento actual limita la cobertura al 89,3 % en esta mezcla incluso si se aceptase toda trayectoria utilizable.

En controles se evitaron 151 falsas alarmas anteriores y aparecieron nueve nuevas. En 24 de las 648 familias hubo alguna falsa alarma. La cota superior binomial unilateral al 95 % es 5,17 % por familia, bajo el supuesto de intercambiabilidad de familias, que es discutible entre bancos. Veintiuna de las 32 falsas alarmas del lector principal proceden de los señuelos de luz. En el banco habitual los cuatro errores se repartieron entre los dos reflejos que decaen en el tiempo.

### Rendimiento por situación

| Escenario | Recuperaciones | Lecturas 29 → 30 | Aciertos 29 → 30 | Error medio 29 → 30 | Falsas alarmas 29 → 30 / controles |
|---|---:|---:|---:|---:|---:|
| Mezcla de tiempos y luz | 1.152 | 807 → 750 | 374 → 392 | 0,902 → 0,747 s | 17 → 1 / 288 |
| Habitual | 576 | 377 → 391 | 242 → 246 | 0,487 → 0,522 s | 1 → 4 / 432 |
| Inicio idéntico y final diferente | 720 | 497 → 480 | 152 → 183 | 1,417 → 1,234 s | 12 → 3 / 240 |
| Cámaras y curvas distintas | 960 | 509 → 517 | 171 → 188 | 1,153 → 1,045 s | 13 → 3 / 240 |
| Solo señuelos | 0 | — | — | — | 131 → 21 / 720 |
| Con guante | 1.706 | 1.092 → 1.082 | 482 → 537 | 0,980 → 0,868 s | 82 → 13 / 978 |
| Con un dedo adicional | 1.650 | 975 → 976 | 425 → 469 | 0,937 → 0,824 s | 77 → 14 / 938 |
| Guante y dedo adicional | 764 | 445 → 443 | 213 → 239 | 0,857 → 0,759 s | 38 → 7 / 465 |

Las últimas tres filas se superponen con los otros bancos y entre sí. El banco habitual representa una configuración del simulador. No establece la frecuencia de estas situaciones en la práctica.

| T90 simulado | Recuperaciones | Lecturas de 30 | Aciertos 29 → 30 | Aciertos entre lecturas de 30 | Sesgo medio de 30 |
|---|---:|---:|---:|---:|---:|
| Menos de 3 s | 713 | 379 | 226 → 277 | 73,1 % | +0,230 s |
| 3 a menos de 4 s | 276 | 183 | 95 → 92 | 50,3 % | +0,227 s |
| 4 a menos de 5 s | 391 | 271 | 117 → 125 | 46,1 % | +0,243 s |
| 5 a menos de 6 s | 360 | 255 | 128 → 122 | 47,8 % | +0,174 s |
| 6 a menos de 8 s | 1.048 | 678 | 310 → 301 | 44,4 % | −0,305 s |
| 8 s o más | 620 | 372 | 63 → 92 | 24,7 % | −1,495 s |

### Dónde se pierde información

1. **Retirada.** El error absoluto medio del inicio fue de 0,042 s en 2.138 lecturas. Al sustituirlo por el inicio verdadero manteniendo fijo el final estimado, el error absoluto medio del tiempo pasó de 0,887 a 0,885 s y los aciertos de 1.009 a 993. Es una prueba de sensibilidad del origen, sin volver a extraer la señal. El menor seguimiento de esas lecturas fue de 13,67 s. [Auditoría del inicio](datos/Retirada.json).
2. **Pérdida de señal durante la corrección de luz.** A propuesta de Fable 5.2 se entrenó un filtro lineal dejando fuera cada familia en los tríos de diagnóstico de 29. En la condición fija sin foco distinguió el orden 6, 7,5 y 9 s en 48 de 48 tríos con el contraste verde menos rojo en logaritmos y en 9 de 48 tras la proyección de luz y movimiento. Con codificación sin proyección conservó 48 de 48. El diagnóstico usa diferencias entre videos y no equivale a estimar el T90 absoluto de un video aislado. [Resultados de las seis condiciones](datos/diagnostico.json).
3. **Recuperaciones que empiezan igual.** Para los extremos de cada trío sin foco, la pendiente de los cambios estimados frente a los cambios reales pasó de 0,27 a 0,45. Con foco pasó de 0,19 a 0,30. Una pendiente de 1 indicaría que reproduce toda la diferencia. Las metas exploratorias eran 0,80 y 0,60. Sobre pares leídos por ambos métodos pasó de 0,31 a 0,47 sin foco y de 0,21 a 0,31 con foco. Cuando la diferencia verdadera fue de 4,21 s con foco, 30 reprodujo en promedio 1,28 s en sus 69 pares leídos de 120.
4. **Ruido.** Entre 720 pares de calibración repetidos con ruido independiente hubo 103 cambios de admisión. Se leyeron los dos miembros de 416 pares. La mediana del cambio absoluto fue 0,345 s y su percentil 95 fue 1,621 s. En el examen de inicio común, solo 40 de 77 pares extremos sin foco y 27 de 69 con foco cambiaron en el sentido correcto más que ese umbral. Entre los dos tiempos más lentos con foco fueron 5 de 68.
5. **Incertidumbre.** Los intervalos de 30 incluyeron el T90 sintético en el 92,0 % de las lecturas y en el 88,4 % de las lentas. Su anchura mediana fue de 3,68 y 4,25 s, respectivamente. En el 73,9 % de las familias con lecturas quedaron cubiertas todas sus cifras. Estos intervalos son demasiado amplios para garantizar un error de medio segundo en cada video. Se calibraron con una señal seleccionada aleatoriamente por familia admitida, con semilla fija y rango 93 de 102, bajo la misma política de detección. El cambio de distribución impide garantizar una cobertura equivalente en nuevos dispositivos.

## Segunda comprobación con 3.336 videos nuevos

Tras ver los falsos positivos del primer examen se fijó un [plan adicional](Segunda.md). Se conservaron 29 y 30 sin cambios y se ensayaron dos decisiones de admisión nuevas. Se comprobaron 420 familias con semillas, identificadores y contenidos separados. El T90 individual de 30 se conserva cuando admite el mismo archivo. [Resultados completos](datos/Comprobacion.json).

| Estrategia | Lecturas / 1.992 | Aciertos | Aciertos / lecturas | Error medio | Falsas alarmas / 1.344 | Aciertos / 929 lentas |
|---|---:|---:|---:|---:|---:|---:|
| 29 | 1.216 | 540 | 44,4 % | 0,947 s | 117 | 210 |
| 30 | 1.232 | 584 | 47,4 % | 0,903 s | 30 | 206 |
| 30 con comprobación de brillo | 1.220 | 582 | 47,7 % | 0,891 s | 29 | 207 |
| 30 si lo admiten ambos lectores | 1.054 | 527 | 50,0 % | 0,838 s | 16 | 191 |

En esta repetición, 30 volvió a mejorar los aciertos sobre todas las recuperaciones en 2,21 puntos (IC del 95 % de +0,25 a +4,22). En lentas la diferencia fue de −0,43 puntos (−3,21 a +2,43). Por tanto, falta demostrar una mejora consistente en las lentas. El contraste de brillo evitó una falsa alarma pero perdió dos aciertos. Exigir ambas admisiones evitó 14 falsas alarmas a costa de 57 aciertos y dejó una tasa de falsos positivos del 1,19 %. Ninguna de las alternativas pasa a ser el lector principal.

### Lectura conjunta de ambas pruebas

Se muestran conjuntamente los dos estimadores que quedaron fijados antes del primer examen. El total es una descripción de esta mezcla particular y no una estimación de prevalencias en pacientes. Los dos exámenes incluyen 5.400 recuperaciones y 3.264 controles sin archivos duplicados. [Resumen combinado](datos/Resumen.json).

| Resultado | 29 | 30 |
|---|---:|---:|
| Recuperaciones con cifra | 3.406 · 63,1 % | 3.370 · 62,4 % |
| Aciertos entre las cifras | 43,4 % | 47,3 % |
| Aciertos sobre todas las recuperaciones | 1.479 · 27,4 % | 1.593 · 29,5 % |
| Error absoluto medio | 0,985 s | 0,893 s |
| Falsas alarmas | 291 · 8,92 % | 62 · 1,90 % |
| Aciertos en 2.597 recuperaciones lentas | 583 | 599 |

Se evitaron 252 falsas alarmas de 29 pero se introdujeron otras 23. La concentración de 45 de las 62 falsas alarmas en señuelos hace que la mezcla de controles influya mucho en el porcentaje final. En los dos bancos habituales juntos los falsos positivos pasaron de 1 a 5 en 792 controles y el error medio empeoró de 0,479 a 0,538 s. Es un motivo adicional para mantener el prototipo fuera de la app.

## Qué se implementó

* **Representación.** Una lectura del archivo sirve para estimar la retirada, registrar el pulpejo y obtener parches alineados y centrales, falange y fondo. Cada trayectoria utilizable tiene 104 instantes y 124 variables, entre ellas color en logaritmos, contrastes espaciales, brillo, saturación, movimiento y soporte temporal. La comprobación de color incluye referencias proximales y distales y conserva el color sin proyectar. Se mantiene el seguimiento mínimo de 10 s y el límite de análisis de 40 s.
* **Entrenamiento.** Se usaron exclusivamente observaciones de formación de las rondas 27 a 30, con 9.987 trayectorias utilizables, 8.015 de ellas con señal. Se asignan familias enteras y se comparan pares cuyo inicio común no distingue su T90. Las cuatro redes temporales estiman presencia, distribución del instante de recuperación, probabilidad de seguir antes del T90 y déficit de señal. Una de ellas se entrenó con cambios de ritmo después del inicio.
* **Elección y calibración.** En seis particiones por familia de Selección se compararon las redes, una combinación lineal, un ajuste de asíntota libre con diez familias de curvas, referencias de falange y árboles. Se eligió el promedio de las cuatro medias temporales y el cuartil inferior de los cuatro detectores. El umbral estricto supera el máximo de los controles de calibración con seguimiento, 213 clips en 107 familias. Los manifiestos SHA-256 conservan los pesos y parámetros utilizados. Se mantuvieron separadas la reserva 2.1.5 y las grabaciones privadas.
* **Cómputo.** El análisis principal omite los 128 MiB del comparador de árboles. Las cuatro redes juntas ocupan 686.107 bytes. La red compacta ocupa 53.121 bytes, pero ambas rutas necesitan además un estimador de postura de 30.006.535 bytes. El tamaño de los archivos de pesos no mide memoria en ejecución.
* **Revisión conjunta.** Fable 5.2 participó con esfuerzo máximo en dos revisiones de diseño sobre material sintético. Recomendó localizar la pérdida temporal por etapas, comprobar la repetibilidad y separar los controles por familia. Astra implementó, contrastó y decidió qué conservar. No se compartieron grabaciones privadas con el revisor.

## Costo de cálculo en el Mac

Medianas en segundos en un Apple M5 Max para doce archivos de desarrollo y sus copias ampliadas y recomprimidas. Se calentaron las rutas y se alternó el orden. Se incluyeron lectura de archivo, seguimiento y estimación. La implementación 29 vuelve a cargar parte de sus modelos por archivo y recorre el video dos veces. La 30 reutiliza pesos y hace una sola lectura. La comparación mide los programas completos tal como están implementados y no aísla la velocidad de la red. El tamaño muestral es pequeño y hubo otros procesos concurrentes.

| Archivos | 29 | 30 | Compacta |
|---|---:|---:|---:|
| Originales, los 12 | 0,853 | 0,120 | 0,105 |
| Originales con cifra en 29 y 30, seis | 1,010 | 0,089 | 0,091 |
| 1080 × 1920, los 12 | 4,141 | 1,944 | 1,936 |
| 1080 × 1920 con cifra en 29 y 30, seis | 3,335 | 1,329 | 1,269 |

Al cambiar resolución y compresión, 30 conservó las doce decisiones. En los ocho pares con cifra, el cambio absoluto mediano fue de 0,122 s y el máximo de 0,204 s. Los dos recorridos reprodujeron los mismos campos de seguimiento en los 24 archivos. La red pequeña aporta muy poca ventaja en alta resolución y perdió 168 aciertos en el examen principal. No se midieron consumo, temperatura, memoria máxima ni latencia en iPhone.

## Comprobación y reproducción local

Se generaron 14.760 archivos de la ronda, distribuidos en 5.376 de desarrollo, 720 réplicas de ruido para calibración y 8.664 para los dos exámenes. La evaluación comprueba la separación de familias y las huellas digitales contra las rondas anteriores, las etiquetas T90, la intervención de luz y la identidad del seguimiento. Los CSV conservan los rechazos como celdas vacías. Los controles carecen de T90 de referencia. El visor local es autocontenido y usa solo ejemplos sintéticos.

El directorio de trabajo es `Research/Ritmo30`. Las órdenes siguientes utilizan el entorno local del laboratorio. Se requieren los modelos, observaciones de entrenamiento y cachés de `build/r24` a `build/r29`, los datos de 30 para la verificación, Node y FFmpeg. Se probaron Python 3.12, PyTorch 2.15, NumPy 2.5, SciPy 1.18, OpenCV 5.1, scikit-learn 1.10 y joblib 1.6. Los videos generados y los modelos locales permanecen fuera de Git.

```bash
export PYTHON="$PWD/../../../work/env/bin/python"
"$PYTHON" analizar30.py /ruta/al/video.mov /ruta/a/resultado-nuevo.json --modo ambas
./verificar.sh
```

El modo normal de un solo archivo es `principal`. La ruta de salida debe ser nueva. Si las referencias por archivo se quieren volver a cronometrar, se puede ejecutar `"$PYTHON" coste30.py ../../build/r30 /ruta/a/coste-nuevo.json`. La verificación reutiliza la medición guardada y vuelve a calcular las métricas de precisión a partir de las señales, reabre una muestra de MP4 y prueba los filtros del visor. No requiere volver a entrenar.

Para repetir también la generación y el entrenamiento se proporciona `./reproducir.sh`. Crea directorios nuevos al lado de los anteriores. Requiere los mismos artefactos de las rondas previas y bastante más tiempo y espacio. La ronda se ejecutó por etapas, con algunos pasos simultáneos. La receta completa de regeneración no se ejecutó de nuevo desde cero. En GPU no se presupone reproducción bit a bit al volver a entrenar. El modo réplica identifica los pesos nuevos con su propio manifiesto.

## Próximo criterio de avance

El primer paso es reducir la variación entre réplicas y recuperar la fase final de las curvas de 6 s o más. Conviene entrenar sobre repeticiones de la misma escena con distinta compresión, exposición y ruido, penalizando cambios de decisión y de tiempo solo si se conservó el fenómeno simulado. Los controles con reflejos lentos y las grabaciones habituales deben evaluarse por separado en nuevas familias. Antes de trasladar el lector al teléfono hay que contrastarlo en personas y cámaras nuevas con referencia independiente y medir el costo real en el dispositivo. Sin estas pruebas no se puede expresar cuánto falta hasta la máxima precisión físicamente alcanzable como un porcentaje de proyecto completado.
