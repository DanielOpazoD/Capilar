# ¿Qué ve una persona cuando detiene el cronómetro?

Imaginemos que una persona escucha «ya» y mira el video a partir de la retirada. Puede fallar por dos razones independientes. Puede reconocer el cambio de color correcto y contar mal los segundos. También puede medir el tiempo con exactitud y detenerse ante un reflejo. El cronómetro ayuda con el primer problema. Para estudiar el segundo necesitamos separar lo que ocurre en el dedo, lo que captura la cámara y lo que decide el observador.

La literatura da motivos para separar esas tareas. En un estudio de 18 pruebas filmadas con voluntarios sanos, 48 observadores mostraron una concordancia categórica baja con la medición instrumental y variabilidad al repetir escenas. El estudio no demuestra que las personas busquen un porcentaje fijo ni que Capilar las supere. [Toll John y colaboradores, Emergency Medicine Journal, 2019](https://pubmed.ncbi.nlm.nih.gov/31308133/).

## Qué podría conservarse entre una grabación y una simulación

| Pregunta del observador | Traducción medible | Prueba que podría refutarla |
|---|---|---|
| ¿Estoy mirando la misma piel? | Seguir puntos internos y periféricos y sus vecinos. | Desplazar la imagen sin cambiar el tejido. Medir cuánto se mueve el final. |
| ¿Es el dedo o cambió la luz? | Comparar el centro con falange, regiones externas y zonas vecinas. | Cambiar solo la luz o sustituir el fondo del par. |
| ¿La mancha desapareció o pasó un brillo? | Medir extensión, duración y coincidencia del cambio entre regiones. | Introducir reflejos de duración semejante y controlar qué zonas recorren. |
| ¿Cómo habría seguido si se hubiera detenido? | Desde un mismo prefijo, reconstruir dos colas plausibles y comparar sus errores. | Invertir la etiqueta y comprobar si la trayectoria correcta se prefiere en manos inéditas. |
| ¿Cuál es la transición que mejor explica lo que veo? | Una misma regla evalúa el entorno local de cada ventana. Se elige el punto que menos contradice el antes y el después. | Repetir el movimiento a otras velocidades y exigir que el instante reconocido siga al evento. |
| ¿Tengo información para decidir? | Comparar el desacuerdo entre mecanismos, la pérdida de contraste y el riesgo de corregir. | Conservar pares de píxeles idénticos con etiquetas opuestas. Una decisión segura no puede resolverlos a ambos. |

Son hipótesis operacionales. Reconocer un patrón tanto en una simulación como en una grabación sería evidencia a favor de su transferencia. Una prueba solo en el simulador no establece universalidad. Tampoco sabemos si un clínico deja de contar al 80 %, al 90 %, al 95 % o al percibir que el cambio se hizo imperceptible.

## Dos operaciones matemáticas separadas

En el observador 441, cada ventana j obtiene una puntuación p(j) de que se alcanzó el estado final. El coste de proponer una transición en k suma p(j) antes de k y 1 − p(j) desde k. Se elige el k de menor coste y luego se convierte la posición a tiempo. La red local no recibe el segundo absoluto. Sí ve orden, un intervalo fijo entre muestras, contexto global y una referencia al final del registro. Puede explotar regularidades del simulador. No equivale a una demostración de invariancia temporal.

En 438, si Y es la cola observada, R la reconstrucción de recuperación y D la de detención, se compara |Y − D| − |Y − R|. Un margen positivo favorece recuperación. Si R y D se parecen demasiado, un margen pequeño admite ambas explicaciones. El margen se calcula en 26 señales normalizadas. La figura del laboratorio muestra una mediana de 13 puntos para hacer visible la comparación. La clasificación completa también recibe otros atributos. Una curva visual convincente no prueba por sí sola que la decisión esté bien fundada.

El objetivo del programa sigue siendo T90 desde el comienzo de la retirada. Es una definición técnica. La referencia del simulador describe su variable interna y no mide directamente flujo sanguíneo. La retirada visible es un indicador del comienzo de la descompresión. Una cámara RGB sin sensor de fuerza no identifica ese instante físico con certeza.

## Experimento humano opcional

Usar el [piloto visual](Observador.html) antes de revisar las respuestas de los videos históricos. Solo se mide concordancia con doce escenas simuladas. Para comparar el método humano con el automático en personas se necesitarían observadores y manos independientes, tomas repetidas con orden aleatorio y medición de referencia sincronizada. Conviene separar la reproducibilidad del observador, su tiempo de respuesta y el criterio de color que eligió. No se han recogido respuestas humanas en esta ronda.
