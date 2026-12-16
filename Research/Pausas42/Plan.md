# Capilar 42 · Piloto de pausas alrededor del 90 %

Se evalúa el riesgo de que una pausa parcial parezca una recuperación. Se conserva 41C como comparador y su reloj permanece congelado. La regla nueva puede solicitar más evidencia. Se mantienen el pulpejo, el origen en la primera retirada, el umbral del 90 %, el reposo anterior solo como veto y el primer resultado inmutable. Trabajo de laboratorio, sin cambios en las aplicaciones.

La mano 1330019 de la ronda 41 y el examen ya conocido de esa ronda sirven para estudiar los errores. Son ejemplos de desarrollo. No se utiliza la reserva 2.1.5. La consulta a Fable solo contiene código y resultados sintéticos de la ronda anterior.

## Diseño nuevo, separado del desarrollo

- 36 manos con tres videos cada una. La recuperación alcanza el 84, 87 o 89 % y se detiene. Una segunda grabación se mantiene idéntica durante una pausa de 3, 7 o 12 s y luego reanuda su recuperación. Se comprueba la igualdad de píxeles y de decisiones antes de la separación. Una tercera toma, con la misma mano, termina en 96, 93 o 91 % respectivamente. El cruce real se resuelve de forma analítica.
- Otras 36 manos con un relleno continuo y su control sin blanqueamiento. Hay 12 T90 entre 2 y 10 s y 24 entre 10 y 18 s.
- Total de 180 MP4 de 40 s y 72 manos. Se permite renderizar, registrar y calcular las entradas de los modelos anteriores en paralelo. No se inspeccionan las decisiones del examen para elegir la regla.

## Criterios de lectura

Una cifra emitida sin cruce real o antes de él cuenta como falsa. Cada video aporta su primer resultado. Las cifras posteriores al cruce se consideran válidas para calcular el error. Se informan aciertos estrictos con error menor de 0,50 s y errores de un segundo o más. Se comparan por separado los cortes de 1, 3 y 4,5 s tras el T90 y la grabación completa. Se mantienen los denominadores incluso sin seguimiento. La clasificación de estado se informa por separado.

Se vigilarán las cifras que se pierden o retrasan en los videos que sí alcanzan el 90 %, en especial los de curso continuo. Una reducción obtenida por rechazo general no justifica reemplazar 41C. La prueba es exploratoria. Las variantes de una mano no son observaciones independientes.
