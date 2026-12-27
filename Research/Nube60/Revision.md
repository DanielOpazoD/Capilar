# Capilar 60 · Qué aprendimos al revisar los errores

17 de diciembre de 2026 · Nota posterior al cierre del modelo y de la entrega reproducible. Los cálculos se pueden consultar en Resultados.html. Esta revisión no modifica el lector ni sus umbrales.

## Una mejora pequeña, con bastante intercambio de casos

Volví a contar desde Elegido.csv y Replica.csv, con una fila por prueba. Entre las 560 manos simuladas, 29 ganaron aciertos netos, 15 los perdieron y 516 terminaron con el mismo número. Las once cifras adicionales se concentran en ocho manos. Los 23 falsos ocurrieron en doce manos. Cada mano aporta varias escenas. También hay 28 controles idénticos por contenido. Esto explica por qué una comparación por manos es más prudente que suponer 4.344 observaciones independientes.

El comparador volvió a leer el banco de esta ronda. Los 13 falsos de la publicación anterior de 59 pertenecen a otro conjunto. Aquí 59 y 60 tuvieron los mismos 23 falsos por escenario y 21 por archivo único. No se ha descartado un incremento del riesgo fuera de esta muestra.

## Tres preguntas distintas

**¿Se reconoció la retirada?** En 665 lecturas válidas el error absoluto medio de inicio fue 0,029 s. Si se mantiene el final estimado en el video y se utiliza la retirada programada, quedan 459 aciertos en lugar de 458. Esto solo evalúa las lecturas admitidas y deja fuera los errores de localización que impidieron medir.

**¿Se mantuvo el mismo sitio?** Se redujo a la mitad el error medio respecto a una posición ya anclada. La prueba con movimiento conocido mostró que la cifra actual es poco sensible a corregir la posición de los puntos con apoyo. El inicio anatómico, las confianzas y el permiso quedaron fijos. Todavía hay que probar qué ocurre al volver a calcularlos en toda la cadena, incluidos los rechazos.

**¿La combinación reconoce cuándo confiar en la red temporal?** En las visitas comunes con once estimaciones disponibles cambió la relación entre los dos bancos.

| Muestra | Episodios | Aciertos de la mezcla | Aciertos de la mediana temporal | Error de la mezcla | Error de la mediana |
|---|---:|---:|---:|---:|---:|
| Examen | 483 | 350 | 344 | 0,453 s | 0,473 s |
| Réplica | 158 | 94 | 105 | 0,547 s | 0,525 s |
| Total | 641 | 444 | 449 | 0,477 s | 0,486 s |

Las propuestas de la red temporal se calcularon dentro de la versión congelada. Estos datos describen estimadores internos, con la selección de casos hecha por el lector original. Dar siempre prioridad a la mediana habría empeorado el error medio conjunto. El mayor peso individual tampoco era garantía de acierto. Si se hubiese copiado solo ese tiempo, se habrían obtenido 430 aciertos.

## Qué probaría a continuación

Los problemas de selección y de señal requieren ensayos diferentes. En 124 de los 197 fallos de la mezcla ya existía una propuesta acertada. El resto de los relojes tampoco acertó en los otros 73. Poder identificarlo después de ver la referencia no proporciona una regla válida para predecirlo.

### Revisión externa y decisión

Fable 5.2 señaló que una buena corrección del sesgo propio del simulador podría explicar la reducción del error medio, incluso con manos nuevas. Propuso variar sistemáticamente el T90 en cada mano y cambiar la forma de la curva. Gemini Neon destacó que la confianza y los permisos fijos pueden ocultar efectos indirectos del seguimiento. Recomendó diferenciar la calidad de una curva del permiso para afirmar que ya cruzó. Ambos revisaron descripciones técnicas y resultados agregados. No participaron en la puntuación de las imágenes.

Ejecuté la propuesta de Fable como ensayo separado. En las mismas 24 manos se generaron 480 videos con dos formas de curva, T90 entre 1 y 9 s y controles sin cruce. En este banco, 60 acertó 50 veces y un estimador constante de 5 s solo nueve, con las mismas 74 admisiones válidas. La prueba muestra sensibilidad al tiempo, con una selección considerable de los casos que se pueden medir. Se concentraron las pérdidas en los rellenos largos y los de dos velocidades.

En las nueve manos con tres o más mediciones válidas de forma simple, cada segundo de cambio programado produjo una mediana de 0,815 s en la pendiente intramano. Con la curva de dos velocidades, solo cinco manos reunieron el mínimo y la mediana fue 0,763. Una pendiente de uno sería la respuesta proporcional esperada. El efecto de la selección y el número de manos impiden extrapolar estas pendientes a todos los videos.

Mantengo 60 en el laboratorio. Para el siguiente experimento conservaría el tiempo de cada zona y el desacuerdo local antes de reducir los datos a una curva global. Compararía el error de cada reloj y su autorización de cruce con exposición, orientación y calidad recalculadas, incluyendo las abstenciones y controles. Un criterio de descarte sería que invertir la información temporal no perjudique el rendimiento. La señal temporal útil debe sobrevivir a cambios de mano y cámara, y resolverse peor al romper la secuencia. Ese control requiere preservar las demás fuentes de información y distinguir cuidadosamente qué se invierte.
