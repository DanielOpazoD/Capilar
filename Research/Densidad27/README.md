# Capilar 27 · Densidad óptica aparente y luz localizada

El objetivo es estimar el T90 desde que **empieza a retirarse el dedo del operador**. En estas pruebas la verdad de referencia es el instante en que se ha recuperado el 90 % de la fracción de sangre impuesta al pulpejo por el simulador. Un acierto exige error absoluto **estrictamente menor de 0,50 s**. Un control conserva el contacto, la retirada y la iluminación sin imponer recuperación. Cualquier cifra en un control cuenta como falso positivo.

**Decisión.** Mantener 27 y 27B en investigación. En el examen principal 27 corrige 110 fallos de 26C y pierde 48 aciertos, con las mismas admisiones. La luz de color confinada al pulpejo todavía engaña a los dos. El filtro 27B reduce parte del problema a costa de lecturas correctas. La aplicación Swift para iPhone y Mac conserva su motor. No hay validación clínica, comparación humana nueva ni mediciones de precisión en personas en esta ronda.

## Comparación primaria

[Plan previo de 27](Plan.md) · [Resultados por condición](datos/resultados.json) · [Incertidumbre por escena](datos/precision.json)

El examen incluye 300 escenas, cuatro videos con señal y tres controles por escena. Cada variante tiene ruido de sensor propio. Los 2.100 MP4 son idénticos para todos los métodos. Las abstenciones cuentan como objetivos incumplidos al calcular los aciertos sobre todas las señales. El error medio y el percentil 90 sólo se calculan entre lecturas con señal.

| Indicador | 26C | 27 |
|---|---:|---:|
| Lecturas con señal | 815/1.200 · 67,9 % | 815/1.200 · 67,9 % |
| Aciertos sobre las 1.200 señales | 467 · 38,9 % | 529 · 44,1 % |
| Aciertos entre las 815 lecturas | 57,3 % | 64,9 % |
| Error absoluto medio | 0,556 s | 0,484 s |
| Percentil 90 del error absoluto | 1,195 s | 1,078 s |
| Errores mayores de 1,5 s | 45 | 35 |
| Falsos positivos | 2/900 | 2/900 |

Los dos falsos positivos corresponden a la misma escena 98, con curva de luminancia y dos duraciones de reflejo. Los intervalos de remuestreo del 95 % usan 10.000 sorteos de **escenas completas**. La ganancia de aciertos fue de 5,17 puntos porcentuales, con intervalo de 2,92 a 7,42. La reducción media del error fue de 0,072 s, con intervalo de 0,047 a 0,097 s. El intervalo del propio error medio de 27 va de 0,440 a 0,531 s. La media observada de 0,484 s no garantiza cumplir la meta en otros conjuntos ni en cada video.

### ¿Cuánto aportan los puntos de referencia?

| Combinación con igual admisión | Aciertos | Error absoluto medio |
|---|---:|---:|
| 26C original | 467 | 0,556 s |
| Reentrenamiento y calibración con la representación previa | 513 | 0,510 s |
| Más representación logarítmica sin los nuevos testigos | 518 | 0,491 s |
| Más representación logarítmica con los nuevos testigos, conjunto 27 | 529 | 0,484 s |

La mayor parte de la mejora ya se observa al reentrenar y calibrar la representación previa. Las ramas ópticas juntas reducen el error medio frente a ese comparador en 0,026 s, con intervalo de 0,008 a 0,043 s. Al añadir sólo la última rama el cambio es de 0,007 s, con intervalo de −0,007 a 0,022 s. Su contribución aislada sigue siendo incierta. El contraste incluye el reajuste del combinador para cada conjunto de entradas.

### Tiempo, anatomía y cámara

| T90 de referencia | Señales | Leídas | Aciertos 26C | Aciertos 27 | Error medio 27 |
|---|---:|---:|---:|---:|---:|
| Menos de 3 s | 385 | 239 | 181 | 196 | 0,317 s |
| 3 a menos de 4 s | 183 | 121 | 55 | 75 | 0,466 s |
| 4 a menos de 5 s | 173 | 119 | 61 | 78 | 0,467 s |
| 5 a menos de 6 s | 178 | 128 | 81 | 84 | 0,438 s |
| 6 s o más | 281 | 208 | 89 | 96 | 0,724 s |

* Con guante se pasa de 226 a 257 aciertos en 596 señales. Sin guante se pasa de 241 a 272 en 604. Con dedo vecino se pasa de 252 a 290 en 636.
* En los seis perfiles de cámara hay más aciertos. La cobertura sigue siendo muy desigual, desde 63/200 con mezcla de canales hasta 168/200 en automática y con curva de luminancia. Son perfiles simulados, sin correspondencia demostrada con teléfonos concretos.
* Al intercambiar la duración de la luz y de la sangre, se ordenan correctamente 147/160 pares, por debajo del objetivo del 95 %. La pendiente frente al T90 de sangre sube de 0,784 a 0,842, inferior al intervalo objetivo de 0,95 a 1,05. La pendiente frente al brillo es 0,018, con intervalo de −0,020 a 0,056. El error de compresión de los tiempos largos persiste.
* Al añadir brillo a una misma recuperación, la diferencia mediana entre lecturas pasa de 0,310 a 0,331 s. Sólo 62/178 pares cambian como máximo 0,20 s. Los aciertos sin el foco añadido pasan de 145 a 168.
* Los intervalos individuales calibrados para el 90 % incluyen la referencia en 714/815 casos (87,6 %), con anchura mediana de 1,75 s. Bajo interferencia sólo cubren 161/226 (71,2 %). Son intervalos experimentales. La prueba secundaria de recuperar rechazos añade cuatro cifras y sólo un acierto. Se deja fuera del lector individual.

## Luz localizada y segunda iteración

[Plan del filtro](Plan27B.md) · [Resultados del filtro](datos/focos.json)

Se separan las pruebas porque representan iluminaciones diferentes. En el primer ensayo de interferencia sólo la luz de color sobre el pulpejo provocó falsos positivos, 54 en 96 controles. Los otros 192 controles, sin foco o con luz en la falange, dieron cero. Al iluminar la punta, el error medio de 27 fue de 1,249 s. La versión sin los nuevos testigos obtuvo 113 aciertos y 0,814 s de error medio en las 288 señales, frente a 112 y 0,828 s con todos los componentes.

La versión 27B añade un filtro de abstención. Estudia si el cambio de los 25 puntos es compatible con una sola luz aditiva de color variable en intensidad. Calcula la dirección de color dominante por descomposición en valores singulares, el residuo de ajustarla con intensidades positivas, diferencias entre el centro y la periferia y la evolución en cuatro ventanas de tiempo. Se comparan logaritmos e intensidad aproximada con gamma nominal 2,2. Se promedian las puntuaciones de árboles aleatorios, árboles con refuerzo de gradiente y una máquina de vectores de soporte. El índice no es una probabilidad clínica.

El aprendizaje usó 1.101 señales y 697 controles con seguimiento. Se fijaron dos cortes en otras 219 lecturas con señal. El principal usa el percentil 2 y el más estricto el percentil 10. El filtro sólo puede retirar una cifra. No altera el T90 que conserva.

| Reto nuevo de 720 videos | Lecturas / 480 señales | Aciertos | Error medio | Falsos positivos / 240 controles |
|---|---:|---:|---:|---:|
| 26C | 367 | 183 | 0,727 s | 90 |
| 27 | 367 | 203 | 0,669 s | 90 |
| 27B principal | 357 | 197 | 0,671 s | 70 |
| 27B estricto | 312 | 174 | 0,659 s | 46 |

En cada una de las 240 escenas se cambia entre relleno sin foco, relleno con foco y foco sin relleno. Se varían color, tamaño, orientación y posición. La mitad incluye una distribución espacial y un intervalo de color ampliados. En 120 escenas la luz y la sangre comparten duración y forma. En esos controles el filtro principal baja de 46 a 40 falsos positivos. Cuando difieren, baja de 44 a 30. Con el filtro principal se pierden 6/203 aciertos (3,0 %) y se evitan 20/90 falsos positivos (22,2 %). Ninguna versión reduce los falsos positivos a la mitad limitando la pérdida de aciertos al 5 %.

La revisión retrospectiva de 27B en la primera interferencia reduce los falsos positivos de 54 a 35 y los aciertos de 112 a 109. En el examen inicial deja ambos falsos positivos y reduce los aciertos de 529 a 509. Estas series motivaron la segunda iteración y se distinguen del reto nuevo.

## Cuándo ayuda la falange

[Protocolo de visibilidad](PlanVisibilidad.md) · [Comparación en 720 videos adicionales](datos/visibilidad.json)

En las mismas 120 escenas mantuvimos el foco de la yema. Cambiamos la iluminación adicional de la falange y generamos nuevos ruidos de sensor. Repetimos las tres condiciones sin recuperación. De las 120 señales, 84 obtuvieron una cifra de 27 en las tres condiciones. El error de la tabla usa exclusivamente esas 84 para eliminar del contraste los cambios de admisión. Los falsos positivos usan los 120 controles de cada condición.

| Luz adicional en la falange | Lecturas 27 de 120 | Error medio 27 en las 84 comunes | Falsos positivos 27 | Falsos positivos 27B |
|---|---:|---:|---:|---:|
| Ninguna | 95 | 1,007 s | 55 | 37 |
| Mismo color y evolución que en la yema | 87 | 0,836 s | 39 | 16 |
| Mismo color, evolución distinta | 95 | 1,115 s | 33 | 19 |

Frente al foco aislado, el cambio de error con luz compartida fue de −0,171 s, con intervalo de −0,293 a −0,061 s. Con luz de otro ritmo fue de +0,108 s, con intervalo de −0,017 a +0,226 s. Este último efecto es incierto. La cámara y el seguimiento también pueden responder al cambio de iluminación. La prueba sugiere comprobar que el pulpejo y la referencia reciban la misma luz antes de corregir. El algoritmo desconoce qué intervención se aplicó.

### Comprobación de sincronía con el mismo video

En una [prueba complementaria](datos/sincronia.json) modificamos sólo el reloj de los 18 parches que usa la nueva rama. Se retuvieron los mismos píxeles del pulpejo, los otros parches de la falange, la trayectoria, las admisiones, los tiempos iniciales y la cola. Una deformación continua del tiempo redujo a la mitad o duplicó la velocidad inicial de reproducción de los testigos tras los primeros 0,36 s y regresó al reloj original al inicio de la cola.

En el examen, el error de 27 pasó de 0,484 a 0,532 y 0,554 s y los aciertos bajaron de 529 a 505 y 477. La red utiliza información sincronizada. Este cambio artificial también puede introducir discrepancias ajenas a la iluminación. Al comparar por separado redes del mismo tamaño, con las mismas dos semillas y admisiones, el uso de testigos redujo el error de 0,589 a 0,544 s en el examen. Lo aumentó de 0,782 a 0,872 s en interferencia y de 0,653 a 0,711 s en el reto de focos. Una buena sincronía resulta útil en algunas escenas pero no demuestra que la luz sea la misma en ambas zonas.

## Implementación y límites

1. Se conservan los tiempos y el seguimiento estimado de [25](../Temporal25/README.md). El algoritmo sigue 25 zonas del pulpejo. Dos filas de 9 parches de la falange estiman iluminación. Se salta una fila y se reservan los 9 parches de la cuarta fila. Los centros son estimados y pueden incluir fondo o superficie ajena al dedo si falla el registro.
2. [Óptica](optica27.py) calcula el logaritmo de cada canal respecto al promedio logarítmico de los últimos 1,4 s. Es el cambio de densidad óptica aparente con signo positivo durante el blanqueamiento. Se usa color RGB codificado y recortado. La ganancia común por canal se aproxima con la mediana de las dos primeras filas. La cámara puede aplicar saturación, mezcla entre canales y curvas no lineales que invalidan esa aproximación.
3. La base temporal combina hasta cuatro componentes de los testigos, los dos desplazamientos observados y una rampa corta tras la retirada. La red recibe el campo antes y después de proyectar esos componentes. Esto permite conservar información cuando luz y relleno comparten un ritmo. El [perfil físico](perfil27.py) compara 91 duraciones y siete formas de recuperación. Sólo aporta diagnóstico. Por sí solo, incluso con selección de parches, dio 43 falsos positivos en los 900 controles del examen.
4. En los 9 parches reservados se ajustan las cargas en tres de cuatro conjuntos de bloques temporales de medio segundo y se comprueban en el restante. La normalización por la cola y las muestras de movimiento se comparten. La independencia espacial se aplica a la nueva rama óptica, mientras que el seguimiento, el filtro 26C y la rama histórica conservan sus entradas originales. La independencia no se extiende a todo el sistema.
5. La variación logarítmica cuadrática media de los testigos, resumida por su mediana entre videos, bajó de 0,05162 a 0,01837. Bajó en 1.974/1.975 videos con registro suficiente, incluidos los dos falsos positivos. En todos los falsos positivos de interferencia y del reto también bajó. La capacidad del residuo para discriminar errores de al menos 0,50 s fue baja, con áreas bajo la curva ROC de 0,525, 0,552 y 0,483 respectivamente. No usar una curva de testigo lisa como prueba de relleno.
6. Se entrenaron dos redes por representación, 60 épocas y 3.823 secuencias con señal válidas por entrenamiento. Se usaron 79 características de la versión previa y 92 en cada nueva representación. La mezcla robusta ajustada en los bancos históricos asignó un peso de 0,475 a la red reentrenada con las entradas antiguas, 0,160 a la logarítmica sin testigos nuevos y 0,365 a la que sí los usa. El término constante es −0,035 s. El tiempo de 26C tiene peso cero en la combinación, pero determina la admisión y contribuye a la escala del intervalo. [Parámetros y resultados de desarrollo](datos/mezcla.json).
7. Los intervalos individuales usan una serie de calibración aparte. Se ordenan los errores absolutos divididos por una escala que considera la diferencia entre estimadores. Se toma el rango 93 entre 102 señales leídas. El filtro 27B carece de calibración propia de incertidumbre. El intervalo que devuelve el lector corresponde exclusivamente a 27.
8. Se conservaron la regla del T90, el mínimo de 10 s de seguimiento y la ventana máxima de 40 s. Los videos sintéticos disponen de 15 s desde la retirada. La duración de seguimiento disponible, la correcta identificación de la retirada y el resultado de un estimador no demuestran la llegada a la meseta en una grabación real.

### Pruebas y archivos

Las ocho series nuevas suman 6.736 MP4. El estudio aporta 1.260, el margen 288, el examen 2.100, la interferencia 576, el entrenamiento de focos 640, la calibración del filtro 432, el reto 720 y la prueba de visibilidad 720. Se contrastaron semillas, ruidos, huellas y pares por escena. No se usó la reserva 2.1.5. Las series históricas de 26 usadas para entrenar o combinar pasan a ser desarrollo. Los resultados no pueden extrapolarse a la frecuencia de fallos en pacientes.

También se probaron 1.400 matrices sin relleno. La restricción de color redujo de 38 a cero los falsos positivos del perfil físico en los 200 reflejos neutros locales. Al añadir un foco verdoso quedaron 183 de 200. Son pruebas aisladas del perfil sin el filtro de admisión. Las pruebas de escala temporal, gamma, ruido, movimiento, saturación y truncamiento están en [controles](datos/control.json), [pruebas 27](pruebas27.py) y [pruebas 27B](pruebas27b.py).

Abre Capilar.html en la carpeta de resultados para comparar los modelos y descargar los CSV. Los tres visores sin conexión permiten recorrer 3.396 videos de examen, interferencia y reto. Los puntos turquesa estiman el pulpejo, los amarillos estiman la luz y los lilas comprueban su corrección. En Focos.html, la escena 10 de control muestra una estimación espuria de 5,20 s que 27B consigue retirar. Se pueden alternar los filtros. En Examen.html, la escena 98 incluye los dos falsos positivos que el filtro conserva. El cuarto ensayo se entrega en Visibilidad.csv y Visibilidad.json.

## Revisión de Fable 5.2 y prueba del modelo conjunto

Se solicitaron dos revisiones independientes a Fable 5.2 con la opción de esfuerzo máximo. La primera examinó la formulación, el código histórico y resultados sintéticos. La segunda examinó el código óptico actual y las comparaciones agregadas. Sus propuestas se evaluaron localmente. No se compartieron grabaciones personales.

**Comparación de las mismas 84 escenas.** Siguiendo la sugerencia de Fable se contrastó 27 con la variante sin la nueva rama espacial en los mismos videos admitidos bajo las tres iluminaciones. En cada fila se resta el error absoluto medio de la variante reducida al de 27. Un valor negativo favorece a 27.

| Luz en la falange | Sin la nueva rama | 27 | Diferencia e intervalo del 95 % |
|---|---:|---:|---:|
| Sin foco añadido | 0,987 s | 1,007 s | +0,020 s [−0,018 a +0,057] |
| Foco con el mismo ritmo | 0,857 s | 0,836 s | −0,021 s [−0,049 a +0,007] |
| Foco con distinto ritmo | 1,039 s | 1,115 s | +0,076 s [+0,014 a +0,137] |

El contraste entre luz compartida y luz de ritmo distinto es de −0,097 s [−0,165 a −0,027] al remuestrear las 84 escenas. El beneficio con luz compartida por sí solo sigue siendo incierto. Con ritmos distintos hay evidencia de perjuicio en este banco. Es una comparación exploratoria posterior entre combinadores y sólo abarca casos aceptados bajo las tres condiciones.

**27C, perfil físico independiente.** Fable señaló que la proyección puramente temporal puede eliminar parte de la recuperación cuando el brillo tiene el mismo ritmo. Además, la luz se suma antes de tomar logaritmos. Se implementó una [descomposición conjunta](conjunto27.py) con una fila por instante y canal y una columna por parche. La luz lineal se aproxima a partir de la intensidad final elevada a gamma y del incremento exponencial del logaritmo corregido. Cada modo conserva su evolución y su color. Se elige entre seis valores de gamma y hasta cuatro modos. La curva de recuperación se transforma con una exponencial y se restringe a un contraste cromático aproximado y amplitud positiva por parche. Esa última restricción es una decisión de implementación, más exigente que ajustar libremente tres amplitudes.

Se usan las columnas completas 0, 4 y 8 de la falange para estimar la luz, la 2 para elegir gamma y número de modos y la 6 exclusivamente para comprobar el resultado. Las columnas impares separan los conjuntos. Las pruebas cambian artificialmente la columna de comprobación y exigen que el ajuste quede intacto.

**Controles gemelos.** Se generaron 120 familias de cinco secuencias y otras 120 familias independientes para comprobar una segunda variante. Cada familia comparte la forma temporal y la huella del pulpejo entre una recuperación, una recuperación con brillo, un control plano y dos reflejos sin recuperación. Los reflejos igualan en el centro la amplitud verde nominal del cambio de tejido. Uno es neutro y el otro imita su color. Sólo la cola espacial del foco llega a la falange. Son 1.200 matrices adicionales, separadas de los MP4.

En el primer grupo, 27C emite 103 cifras en 120 nulos neutros y 110 en 120 teñidos. Incluso la estadística previa al corte distingue el brillo del control plano. Se rechazó la hipótesis de inmunidad. Se ensayó entonces el [suavizado de la referencia](PlanSuavizado.md) durante 0,24 s, con gamma fija y una comprobación de color ante cinéticas coincidentes. Los tres cambios se evalúan juntos.

| Segundo grupo de 120 familias | 27C | Con suavizado, gamma fija y comprobación de color |
|---|---:|---:|
| Aciertos con relleno sin foco | 117/120 | 120/120 |
| Aciertos con relleno y foco a la vez | 83/120 | 57/120 |
| Falsos positivos sin luz variable | 0/120 | 0/120 |
| Falsos positivos con luz neutra | 92/120 | 9/120 |
| Falsos positivos con luz que imita al tejido | 105/120 | 18/120 |

La mejora de los controles simplificados no se transfiere de manera uniforme. En los MP4 del examen los dos perfiles físicos dan 16 falsos positivos de 900 y pasan de 162 a 156 aciertos. En el reto de luz localizada pasan de 141 a 144 falsos positivos de 240. Estos perfiles permanecen fuera del lector de usuario y de los filtros 27 y 27B. [Resultados de 27C y contraste emparejado](datos/conjunto.json) · [Comprobación con otras semillas](datos/suavizado.json).

La siguiente hipótesis comprobable es estimar **si la luz de referencia es transferible a la yema** con evidencia independiente de la rapidez del cambio. Antes de incorporar ese control habría que demostrar en escenas nuevas que no confunde una luz coincidente con una recuperación y que conserva las mediciones acertadas con ambos fenómenos presentes.

## Uso local y reproducción

El entorno utilizado fue Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.10.0, joblib 1.6.0, OpenCV 5.1.0 y PyTorch 2.15.0, además de FFmpeg con libx264 y Node. Se requieren los modelos de confianza locales de las rondas 24, 25 y [26](../Temporal26/README.md) y sus datos de desarrollo. Los archivos de pesos, videos y cachés permanecen fuera de Git.

Ejecutar desde esta carpeta con el entorno de investigación activado. La opción de veto añade el campo tiempo27B_s y su estado al JSON. La salida debe ser un archivo nuevo.

```sh
python3 analizar27.py archivo.mp4 lectura-nueva.json --veto
./verificar.sh ../../build/r27 ../../build/r27/salidas
./reproducir.sh ../../build/r27-replica
```

Los scripts admiten PYTHON para sustituir el intérprete. La comprobación normal usa los pesos y predicciones ya calculados. Compara las huellas con [27](congelado.sha256) y [27B](congeladoB.sha256), verifica 28 pruebas, vuelve a calcular los informes, relee directamente 18 MP4 de las tres series, contrasta las cifras y las abstenciones con el lote y comprueba los visores con Node. Se comprueban cinco posiciones en cada video, los cambios de filtro y los recuentos de falsos positivos. La réplica completa requiere una carpeta nueva y entrena los modelos desde cero. Por las diferencias de biblioteca y codificación, genera sus propias huellas y resultados.
