# Capilar 354–358 · La misma mano bajo cuatro luces

[Abrir el laboratorio](Capilar358.html) · [Protocolo inicial](Plan.md) · [Decisión de 358](Decision.md) · [Revisión 358R](Revision.md) · [Reproducción](Reproducir.md)

**Se conserva 334R como base experimental.** En las 40 manos nuevas, 358R duplicó los aciertos útiles de 6 a menos de 8 segundos, de 6 a 12 en 148 intentos. Cinco de las seis mejoras corrigieron tiempos que 334R ya medía. La mejora de cobertura fue pequeña. El lector sigue fallando en la categoría prolongada y cometió un nuevo error al situar un T90 de 8,00 s en 7,28 s. El programa de iPhone sigue intacto.

## Qué mide la comparación

El T90 va desde el inicio de la retirada del operador hasta que el déficit de color programado en el pulpejo cae al 10 % de su amplitud inicial. El simulador conoce ambas marcas. El lector debe estimar la retirada y la recuperación a partir de una sola grabación. Se sigue el tejido con 127 parches agrupados en 13 zonas, con referencias en la falange y el exterior. Se estudian los primeros 10 s tras la retirada. La salida prolongada se expresa como **≥8 s**. Se conserva el tiempo interno para medir el error en el laboratorio.

Un acierto útil exige que ya se haya alcanzado el T90 en la marca de auditoría, que el error absoluto sea inferior a 0,5 s y que la clasificación respecto de 8 s sea correcta. La cobertura cuenta todas las lecturas sobre recuperaciones ya alcanzadas, incluso las imprecisas. El error absoluto medio se calcula únicamente entre esas lecturas. Una falsa alarma es dar un tiempo en una detención o control nulo, o anticiparse a la recuperación. Se comparan los identificadores de los videos para detectar alarmas nuevas aunque desaparezcan otras. Los errores de categoría se contabilizan aparte.

## Confirmación de 358R en 640 videos nuevos

Los 640 intentos proceden de 40 manos sintéticas. Cada una aporta dos recuperaciones, una detención y un control nulo bajo cuatro luces. Hay 320 recuperaciones y 320 controles. Las variaciones de cada mano están relacionadas.

| Indicador | 334R | 352 | 358 | 358R |
|---|---:|---:|---:|---:|
| Lecturas en las 256 recuperaciones desde 6 s | 29 | 29 | 34 | 32 |
| Cobertura desde 6 s | 11,3 % | 11,3 % | 13,3 % | 12,5 % |
| Aciertos útiles desde 6 s | 6 | 8 | 12 | 12 |
| Error absoluto medio desde 6 s | 1,86 s | **1,22 s** | 1,39 s | 1,43 s |
| Aciertos útiles de 6 a menos de 8 s, sobre 148 | 6 | 8 | 11 | **12** |
| Reconocidas como ≥8 s, sobre 108 | 0 | 0 | 1 | 0 |
| Aciertos útiles totales, sobre 320 | 15 | 22 | 26 | **28** |
| Lecturas en recuperaciones, sobre 320 | 48 | 48 | 53 | 56 |
| Falsos positivos en 320 controles | 8 | 8 | 8 | 8 |
| Anticipaciones | 0 | 0 | 0 | 0 |
| Errores de categoría | 9 | 9 | 9 | **10** |

Los 12 aciertos lentos de 358R se concentran en seis manos. De las 32 lecturas lentas, 14 se desviaron al menos un segundo. El sesgo medio fue de −1,36 s. En las 29 lecturas lentas comunes con 334R, el error medio bajó de 1,86 a 1,51 s. **352 sigue teniendo menor error medio que 358R** y acierta menos veces en el conjunto. Los 10.000 remuestreos por mano y estrato dieron un intervalo central del 95 % para la diferencia entre 358R y 334R de +2 a +10 aciertos lentos, de 0 a +7 lecturas lentas y de −0,70 a −0,23 s de error medio. El aumento de cobertura sigue siendo incierto.

| Subgrupo de 128 lentos cada uno | Lecturas 334R → 358R | Útiles 334R → 358R | Error 334R → 358R |
|---|---:|---:|---:|
| Cinética histórica y Hill | 22 → 23 | 5 → 10 | 1,27 → 0,80 s |
| Dos exponentes, luz con gradiente lateral y mayor movimiento | 7 → 9 | 1 → 2 | 3,71 → 3,05 s |

La segunda condición varía varios factores a la vez. La generalización es débil y aún no se puede atribuir la caída a una sola causa. Entre los 224 lentos que 358R dejó sin medición predominan la inestabilidad de los relojes o de la señal (68), el respaldo insuficiente del registro (59) y la cercanía al límite (49). La política asigna una causa por orden de comprobación.

## Dónde siguen engañando las imágenes

- **Las ocho falsas alarmas son las mismas de 334R.** Se concentran en ocho manos, en las detenciones con verde y azul descendentes respecto del rojo. En ese subgrupo son 8 de 40, un 20 %. En el conjunto de controles son 8 de 320, un 2,5 %. No hubo ninguna en los 160 controles nulos. En las recuperaciones bajo luz descendente los aciertos de 358R aumentaron de 3 a 11 sobre 80. La corrección ayuda y sigue siendo insuficiente para reconocer una detención.
- **Dos relojes pueden coincidir en un error.** En la mano 28405006 bajo luz ascendente, los relojes indicaron 7,14 y 7,42 s. La media, 7,28 s, cruzó al lado erróneo del límite. El T90 programado era 8,00 s. 334R se había abstenido. El requisito congelado de cero nuevas confusiones de lado impide adoptar 358R.
- **El archivo puede perder la diferencia.** En la mano 28406014 el T90 era de 7,63 s en una versión y la otra se detenía al 89,5 %. En dos luces, los RGB originales diferían en 78 de 416 fotogramas. Al repetir la codificación H.264 con seis valores de CRF, se conservaron diferencias en 58 y 71 fotogramas con CRF 25. Con CRF 28 ambos pares produjeron [archivos idénticos](Colisiones358R.json). 358R se abstuvo en los cuatro. Se conservaron todos los intentos. La [repetición de la compresión](Compresion358.json) es un análisis posterior en una mano de 108 × 192 píxeles. No establece la calidad necesaria de un iPhone.

## Los cinco ciclos

1. **354.** Se cruzaron las mismas trayectorias con luz estable, ascendente, descendente y con rebote. Se conservaron huellas del RGB compartido, de la señal entregada al codificador y del archivo final. En total se generaron 2.560 archivos de 160 manos, con 2.558 contenidos únicos. Se usaron 40 manos nuevas para ajuste, 20 para calibración, 60 para el examen inicial y 40 adicionales para confirmar la revisión.
2. **355.** Se ajustó una corrección óptica robusta en 456 comparaciones de iluminación. Se entrenaron seis redes temporales con 36 señales y tiempo en 38 ventanas. Se aprovecharon 1.675 perfiles históricos de ajuste y 608 nuevos. Tres redes aprendieron además a tolerar cambios de luz, responder a cambios reales de duración y ordenar una recuperación frente a una detención. Las otras tres sirven de control.
3. **356.** Se entrenó un selector sobre 290 lecturas de 109 manos de desarrollo, separadas en cinco grupos. Estima cuándo tiene ventaja corregir 334R con otro reloj y cuándo conservarlo.
4. **357.** Se estudió un clasificador de duración prolongada y la continuidad del cambio frente a 200 variaciones simuladas de la propia señal de referencia. Se perturbó además la ganancia en sentidos opuestos. En las nuevas manos, usar solo la categoría habría detectado 46 de 108 prolongados y clasificado como prolongados 27 controles y 24 recuperaciones de menos de 8 s. Se mantiene separada la confirmación del evento.
5. **358.** Se congelaron el lector y los límites antes del examen. Se evaluaron políticas alternativas y una regresión en casos anteriores. Tras identificar los fallos se congeló 358R. Esta revisión condiciona la corrección a la dirección del cambio de luz y exige más acuerdo para abrir nuevas lecturas. No admite nuevas cifras a partir de 7,5 s. Conserva las admisiones de 334R.

## Por qué hubo que revisar 358

En la primera evaluación, de 960 videos, 358 pasó de 44 a 56 lecturas en 384 lentos, de 11 a 16 aciertos útiles y de 1,35 a 0,80 s de error medio frente a 334R. La diferencia de aciertos tuvo un intervalo de −3 a +15 por remuestreo. Ambos lectores emitieron las mismas 19 falsas alarmas sobre 480 controles. En los 660 videos históricos, 358 añadió **dos falsos positivos** al aceptar la misma detención al 89,9 % bajo dos luces, y añadió una confusión de categoría.

358R evitó esos tres fallos al reproducir los 1.620 videos ya abiertos. Esos datos sirvieron para diseñar la revisión. Solo las 40 manos adicionales prueban su transferencia a nuevas simulaciones. Se conservan los informes y registros individuales de [358](Resultados358.json), [358R](Resultados358R.json), [alarmas de 358](Alarmas358.csv) y [alarmas de 358R](Alarmas358R.csv).

## Qué conservar y qué probar después

En las 40 manos adicionales, el reloj anterior 350 varió en promedio 0,731 s al cambiar la iluminación. El control neuronal varió 0,484 s y 355 varió 0,464 s. El control tuvo un error ligeramente inferior al de 355 en todas las recuperaciones conocidas, 0,848 frente a 0,857 s. La ventaja específica del aprendizaje emparejado sigue siendo pequeña. Al ocultar el color de las últimas 12 ventanas conservando el nivel de ruido global, la red pasó de ordenar bien 98 de 112 pares lentos y detenidos a 56. El final del video contiene información útil. Esta prueba de ordenación no garantiza que el lector reconozca el cruce en un video individual.

La siguiente prueba debería separar cinética, movimiento y compresión, cambiando un factor por vez en la misma mano. Priorizaría un detector de detenciones bajo luz descendente y una comparación de captura directa y MOV de la misma maniobra, con referencia independiente de retirada y recuperación. Mediría por separado si la señal sigue disponible y si el lector sabe usarla. Mantendría a 352 como control de precisión y pediría una categoría fiable a partir de 8 s sin prolongar la cuenta.

## Alcance y colaboración

Trabajo local en CPU Apple M5 Max, sin ejecutar recursos de Google Cloud. El MOV real breve disponible volvió a quedar sin lectura en 334R, 358 y 358R. No hubo captura directa nueva ni referencia humana independiente. Se preservaron la reserva 2.1.5 y el motor Swift. **Es investigación con datos sintéticos, sin validación clínica.**

Se consultó a Gemini Neon con esfuerzo xhigh sobre cambios de iluminación, sensibilidad y ocultación del color tardío. La consulta a Claude pidió Opus 5.6 con esfuerzo máximo y aportó la idea de simular el ruido de cada mano. El cliente registró el identificador solicitado junto con una advertencia de modelo desconocido, por lo que no se pudo verificar la versión efectiva de Claude. Ambas consultas recibieron un resumen técnico sin imágenes ni datos personales.
