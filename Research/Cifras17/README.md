# Capilar 2.1.16 · Cuándo se puede consultar una cifra adicional

El resultado principal se conserva. En dos series simuladas de 5 a 10 s hubo 19 cruces adicionales dentro del margen técnico. En cinco series generales solo hubo uno, sin repetirse en la confirmación. Por eso el nuevo modelo se limita a una comparación voluntaria. Las pruebas son de ingeniería y no permiten establecer precisión clínica ni superioridad frente al conteo humano.

## Por qué hubo 24 cifras en 960 recuperaciones

En la muestra anterior se interpretaron 332 de 960 recuperaciones completas. La cifra principal apareció en 24 vídeos, con 18 aciertos. Otros 308 mostraron un intervalo. De los 628 rechazos, 139 mostraban los tres canales de color cambiando juntos, en 83 discrepaban las mitades del pulpejo, 82 parecían una sombra o un destello, 74 carecían de recuperación sostenida o final estable y en 56 el movimiento era incompatible con una oclusión. El [desglose completo](resultados/ajuste.json) conserva cada motivo.

Entre los 308 intervalos había 183 finales estables, 99 sin confirmar y 26 que seguían cambiando. El cruce y el ajuste discrepaban en 246 casos y se repetía el color en 87. Los motivos se superponen. Solo 120 de los 308 cruces internos estaban en margen. Incluso si la discrepancia era la única objeción, acertaban 33 de 83. Eliminar esa comprobación habría añadido 50 cifras erróneas.

## Resultados principales antes y después

Cada fila compara las mismas escenas en las dos versiones. Una lectura es una cifra con intervalo o solo el intervalo. El denominador de la cobertura incluye los rechazos. El error medio absoluto se calcula en las cifras mostradas. El margen por escena es el mayor de 0,15 s y el 5 % de la referencia. Deben cumplirlo el valor interno y el redondeado a centésimas. Un falso positivo es cualquier lectura en un control sin recuperación.

| Serie simulada | Con lectura | Cifras antes → ahora | Solo intervalo | Cifras en margen | Error medio | Falsos positivos antes → ahora |
|---|---:|---:|---:|---:|---:|---:|
| Cinco generales | 901/2.400 (37,5 %) | 66 → 66 | 835 | 52/66 (78,8 %) | 0,280 s | 5 → 5 de 1.200 |
| Dos de 5 a 10 s | 341/480 (71,0 %) | 67 → 67 | 274 | 59/67 (88,1 %) | 0,193 s | 2 → 2 de 240 |
| Cámara estable | 229/480 (47,7 %) | 27 → 27 | 202 | 23/27 (85,2 %) | 0,148 s | 2 → 2 de 240 |
| Generales con guante | 422/1.200 | 30 → 30 | 392 | 23/30 | 0,244 s | 2 → 2 de 600 |
| Generales sin guante | 479/1.200 | 36 → 36 | 443 | 29/36 | 0,311 s | 3 → 3 de 600 |
| Generales con varios dedos | 440/1.200 | 32 → 32 | 408 | 24/32 | 0,320 s | Sin controles propios |

Las tres últimas filas son subgrupos de las generales y se superponen. Entre los cinco falsos positivos generales hubo cuatro intervalos y una cifra. Ninguno de los 400 vídeos generales interrumpidos ni de los 80 interrumpidos de las series lentas dio una cifra. Esos vídeos se contabilizan aparte de las recuperaciones completas y los controles.

## Qué se puede revisar en la aplicación

En **Ver T90 y motores → Comprobación experimental → Ver cruce de investigación** se puede consultar el cruce observado en algunas lecturas de 5 a 10 s que conservan su intervalo. Se mantiene el pulpejo elegido, el tiempo desde el primer movimiento de retirada y el corte del 90 %. La curva ajustada sirve para contrastar la lectura. El algoritmo evalúa un cruce ya observado, sin reconstruir el color de cuadros ocultos.

| Serie | Cifras principales | Cruces adicionales en margen | Cobertura incluyendo el panel |
|---|---:|---:|---:|
| Lenta inicial | 39/240 | 10/10 | 49/240 |
| Lenta de confirmación | 28/240 | 9/9 | 37/240 |
| Ambas | 67/480 (14,0 %) | 19/19 | 86/480 (17,9 %) |

El error medio de los 19 cruces fue 0,153 s. La proporción en margen tiene un intervalo binomial exacto del 95 % de 82,4 % a 100 %. Ese intervalo describe el muestreo del simulador y no contempla diferencias con vídeos reales. Al incluirlos serían 78 aciertos de 86 y un error medio de 0,184 s. La comparación no modifica el número de cifras principales.

### Método y decisión

Se entrenaron dos clasificadores de bosque, un clasificador y un regresor de árboles con potenciación por gradiente sobre 1.511 lecturas sintéticas de 1.348 semillas anteriores. Las variantes de una misma semilla comparten el peso de una observación. Se usó el piloto de 800 vídeos y datos históricos para desarrollo. Los vídeos personales, las respuestas humanas y la reserva 2.1.5 quedaron excluidos. El modelo puntúa concordancia, estabilidad temporal y óptica. Su puntuación no es una probabilidad calibrada.

El [plan inicial](Plan.md) fija los pesos y los cortes en 0,75 cuando solo discrepan el cruce y el ajuste y 0,85 cuando solo se repite el color. Ambas vías exigen meseta estable y comprobaciones de identidad, luz y tiempo. Se mantienen los rechazos. La [primera evaluación](resultados/evaluacion.json) falló. Además del escaso número de propuestas generales, la primera prueba automática exigía cero cifras falsas absolutas, incluso las preexistentes.

La [confirmación](Replica.md) se definió después de ver resultados parciales, con nuevas semillas y los mismos pesos y cortes. Hubo una propuesta general en las primeras 1.440 recuperaciones y ninguna en las 960 nuevas. En la confirmación se lograron nueve altas entre generales y lentas, por debajo del mínimo de diez. Solo se cumplieron las condiciones para el panel voluntario. Las series de cámara y encuadre podían vetar una vía por un error, sin aumentar los mínimos de evidencia. Se conservan [los cálculos de ambos criterios sobre controles](resultados/confirmacion.json).

### El destello que sigue dando una cifra

En la escena sintética de control `cierre/0554`, las dos versiones dieron 2,06 s. Hubo un aviso de las cuatro zonas y otro del modelo de luz. En desarrollo, 7 de 9 cifras con ambos avisos quedaban fuera de margen, con posibles variantes de la misma escena. En los [cinco lotes posteriores](resultados/luz.json) ninguna cifra activó los dos a la vez. No se pudo comprobar el efecto de ocultar las cifras con ambos avisos. Se reforzó el mensaje y se mantuvo el fallo en el balance. La [prueba adicional de luz](Luz.md) incluyó 120 controles de destellos, con un intervalo falso y ninguna cifra falsa. Puede haber reflejos sin aviso.

## Duración de la grabación

Se compararon recortes de los mismos vídeos y se verificaron los píxeles de los fotogramas comunes. De 64 recuperaciones rápidas, con una sola zona de interés y operador sin guante, se obtuvieron los siguientes resultados.

| Tiempo grabado | Lecturas | Cifras | Aciertos |
|---|---:|---:|---:|
| 1,8 s después de soltar | 36/64 | 0 | — |
| 15 s después de soltar | 35/64 | 9 | 9/9 |
| 1,5 s de reposo previo y 15 s después | 43/64 | 10 | 10/10 |

Son observaciones emparejadas. También se hicieron tres versiones de 32 recuperaciones más lentas que quedaron cortadas en la toma breve y de 24 controles. Un control con reposo dio un intervalo falso. Para nuevas grabaciones, mostrar el pulpejo descubierto 1 a 2 s antes de presionar y mantenerlo en cuadro al menos 10 s después de soltar, o 15 s si a los 5 s sigue cambiando. El límite total sigue en 40 s.

## Exportación

Se añaden dos campos al final del CSV técnico del pulpejo y del CSV de revisión. Las primeras 134 y 119 columnas respectivamente conservan su orden. La versión de la aplicación se actualiza.

* `cifra_revision` contiene `comparacion` si se ofrece la revisión voluntaria. La columna de presentación principal sigue indicando intervalo en esos casos.
* `cifra_freno_previo` contiene `cruce_y_ajuste` o `color_repetido` según la única limitación que se revisó.

Ambos campos quedan vacíos si falta respaldo o no se ofrece la revisión.

## Reproducibilidad

Usar un clon con el historial que incluye `9bfc2d7`, macOS en Apple Silicon, Swift, FFmpeg y un entorno Python con NumPy, scikit-learn, SciPy, OpenCV y PyAV. Se probaron Python 3.12, NumPy 2.5.5, scikit-learn 1.10.0, SciPy 1.18.1, OpenCV 5.1.0 y PyAV 19.1. Reservar espacio adicional para los programas y los resultados además de los 9,2 GB de vídeos.

```bash
PYTHON=python3 THREADS=6 bash Research/Cifras17/reproducir.sh banco-cifras
```

El directorio de salida debe ser nuevo. El script reúne las fases de generación, medición, evaluación y repetición y produce `Informe.html`, los CSV por vídeo y los JSON. Los archivos históricos comprimidos contienen variables sintéticas. El entrenamiento verifica la separación de semillas y las predicciones de los árboles exportados. La huella SHA-256 del modelo figura en el plan.

Se revisaron [3.925.871 marcas de tiempo en 7.000 vídeos](resultados/reloj.txt), incluido el piloto y los recortes. Se contrastaron las decisiones de Python y Swift en 1.911 vectores. Se [repitió la medición directa de 172 vídeos](resultados/repeticion.json), incluidas las 21 propuestas de las distintas series, los 11 controles con lectura y 48 rechazos. Todos los campos anteriores de la medición coincidieron. La repetición directa es una comprobación de compatibilidad en una selección de vídeos, no otra serie independiente.
