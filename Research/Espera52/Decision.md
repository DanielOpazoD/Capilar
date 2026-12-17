# Capilar 52 · Decisión fijada antes de puntuar las 288 manos nuevas

El criterio de aceptación es el publicado en [Plan.md](Plan.md). Se conservan las decisiones de 51 cuando falta mapa o no coincide el origen. El video se evalúa individualmente. Las etiquetas, los parámetros del simulador y los videos emparejados solo se emplean en el aprendizaje o en la auditoría posterior.

## Reconocimiento y acción

La primera lectura utiliza lo disponible al responder el comparador o en el primer instante entre 9,8 y 10 s desde la retirada estimada. La red y los árboles describen recuperación continua, reanudación visible, falta de cierre, cambio aún activo y artefacto. La combinación de votos pesa 72 % y 28 % respectivamente. Hay una salida de incertidumbre. Si falta mapa se mantiene aparte. Los votos son puntuaciones de laboratorio. La clase de una pausa oculta antes de que se reanude la curva es la misma que la de una detención. El simulador no entrega el futuro al lector.

Se aplaza una primera respuesta si el voto de reposo de 52 cae bajo 0,60 o el de 51 bajo 0,50, hay indicios de pausa en la red o en los árboles, la fase contradice el cierre o la red sitúa el T90 más de 0,52 s después del anterior. La acción se decide antes de consultar si hay otra lectura. Al aplazar, se comprueba una sola vez entre 9,8 y 10 s sobre la misma coordenada material, aunque cambie el foco de color. Si falta esa vista, o ambos controles quedan por debajo de 0,40, no se da cifra. Se excluyen cierres incompatibles con el estado. El color previo al contacto solo puede impedir o demorar una lectura.

Se combina la cifra anterior, la mediana de esta con los relojes continuo y espacial, y el reloj de secuencia, con pesos 45, 25 y 30 %. Una señal intermedia de pausa da más peso a la secuencia. Cuando se identifica una reanudación se combinan la red y el especialista en pausa. Este último pesa 42 % si coinciden a menos de 1,20 s y 20 % si discrepan. La decisión nunca permite una cifra en el futuro.

Las ampliaciones solo están permitidas al final de la ventana, con apoyo de tres filtros de reposo, evidencia de cruce, contraste, dispersión y acuerdo entre familias. Las reglas completas constan en candidato52.py. Ninguna inferencia temprana se puede cambiar después de comunicarla. Se prueban la versión 51, el cambio de relojes con filtro de estado, la espera sin ampliar y la combinación completa.

## Elección en desarrollo

En 1.878 videos históricos se pasa de 262 a 281 válidas, de 167 a 178 aciertos y de 10 a 4 falsos. En el piloto nuevo de 768 videos se pasa de 90 a 94 válidas, de 55 a 65 aciertos y de dos falsos a uno. Se descartó una espera más amplia por su coste en respuestas antes de cinco segundos adicionales. Los resultados de desarrollo se consideran optimistas y no forman parte del examen.

Se ensaya el corte físico de cada cifra y cada espera, y se compara cada pareja de pausa brusca con su detención hasta el último cuadro idéntico. Se informarán por separado los pares demasiado cortos para iniciar el análisis. La referencia temporal y la localización real del simulador solo se consultan al evaluar. Se mantienen las restricciones de investigación de las rondas anteriores.
