# Capilar 474–478 · Rellenos prolongados

[Panel interactivo](Capilar478.html) · [Visor del contacto](Contacto474.html) · [Resultados por archivo](Comparacion478.csv) · [Cómo reproducirlo](Reproducir.md)

**Decisión.** Conservar 478R como candidato de investigación. En la confirmación independiente detectó un archivo prolongado más que 472R sin sumar falsos positivos. El rendimiento absoluto sigue siendo bajo, especialmente cerca de 8 s. Se mantiene el comparador histórico 460, el umbral T90 y la aplicación de iPhone sin cambios. Todas las pruebas fueron sintéticas.

## La comparación que importa para 478R

La [revisión](DecisionRevision478.md) se fijó antes de calcular las decisiones de 24 manos nuevas. Cada una aporta una recuperación, una interrupción al 89 o 89,5 % y un caso sin blanqueamiento, en tres formatos por escena. Los 36 archivos prolongados proceden de **12 manos**. La proporción de prolongados fue elegida para estresar el sistema. La precisión observada entre avisos depende de esa proporción.

| 216 archivos de confirmación | Prolongados detectados | Avisos ≥8 s correctos | FP en controles | Errores de lado | Cifras <8 s | Aciertos <0,5 s | MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| 460 | 4/36 | 4/5 | 1/144 | 2 | 15/36 | 8/36 | 0,573 s |
| 472R | 4/36 | 4/5 | 1/144 | 2 | 17/36 | 10/36 | 0,478 s |
| 478 | 5/36 | 5/6 | 1/144 | 2 | 17/36 | 10/36 | 0,489 s |
| **478R** | **5/36** | **5/6** | **1/144** | **2** | **17/36** | **10/36** | **0,478 s** |

La sensibilidad subió de 11,1 % a 13,9 % y la proporción de avisos correctos, de 80,0 % a 83,3 %. No hubo FP ni confusiones de lado nuevas por archivo frente a las seis referencias anteriores. La regla cumplió el filtro de esta ampliación. Con 10.000 remuestreos por mano, el intervalo percentil del 95 % de la diferencia de detecciones fue de −2 a +4 archivos. El del cambio en precisión de aviso fue de −8,3 a +17,8 puntos porcentuales en las 9.852 repeticiones con avisos en ambos motores. La mejora es incierta. [Resultados completos](Verificacion478.json)

- **Se ganaron dos archivos RGB** con referencias de 8,67 y 8,83 s. Con compresión moderada se conservaron dos aciertos y con compresión fuerte se perdió el único acierto, a 8,43 s.
- Entre 8 y menos de 8,5 s, 478R acertó 0/15 frente a 1/15 de 472R. De 8,5 s en adelante mejoró de 3/21 a 5/21. De los 36 prolongados, 29 quedaron sin resultado y dos recibieron una cifra por debajo de 8. Ambos errores procedían de la misma mano con referencia de 8,23 s.
- El FP compartido fue una detención al 89 % con RGB conservado. Apareció una categoría prolongada pese a no haber cruce del 90 %. No hubo emisiones anteriores al cruce verdadero.
- Las cifras por debajo de 8 s se conservaron frente a 472R. El error absoluto medio (MAE) se refiere a las 17 cifras evaluables. La fracción de aciertos sobre las 36 oportunidades fue de 27,8 %.

## Cómo se llegó a la revisión

El [ensayo inicial](Decision478.md) y su [evaluación](Resultados478.json) fueron independientes para 478. La elección posterior de 478R utilizó esas 48 manos. Sus valores en esta tabla son retrospectivos.

| 432 archivos iniciales | Prolongados detectados | Aciertos entre avisos ≥8 | FP / 288 | Errores de lado | Cifras / 72 | Aciertos puntuales |
|---|---:|---:|---:|---:|---:|---:|
| 460 | 6/72 | 6/8 | 4 | 8 | 24 | 20 |
| 472R | 6/72 | 6/8 | 2 | 9 | 25 | 20 |
| 478 | 6/72 | 6/9 | 2 | 9 | 24 | 20 |
| 478R retrospectivo | 14/72 | 14/15 | 1 | 8 | 25 | 20 |

478 recuperó dos clasificaciones prolongadas y perdió otras dos al vetar lecturas degradadas. Cambió erróneamente una cifra de un episodio de 7,43 s por la categoría ≥8 s. El experimento de quitar el veto óptico subió a ocho detecciones, pero mantuvo esa confusión. La revisión preserva las cifras previas, exige corroboración de duración incluso en presencia de un cruce óptico tardío y restringe el veto de categorías previas. En las 48 manos retrospectivas hubo una confusión de lado adicional frente a 460. Las pruebas posteriores no borran este fallo.

## Qué aportó cada ciclo

1. **[474, contacto](Contacto474.md).** El lector estima posición y superposición del operador en torno a la retirada y contrasta el cambio cromático en el tejido descubierto. Una escena histórica sin blanqueamiento mostró el centro seguido a 46,9 píxeles del objetivo programado. La comprobación de contacto más estricta descartó los 264 controles sin blanqueamiento, pero también 106 de 264 recuperaciones históricas. En 478 hubo 37 de 72 archivos prolongados cuya ampliación se descartó primero por contacto incierto. Esto no atribuye el fallo exclusivamente a esa etapa.
2. **[475, inicio oculto](Oculto475.md).** En 216 recuperaciones históricas ajustables, estimar el color recuperado hasta los 0,5 s redujo su error de 7,68 a 2,15 puntos porcentuales frente a suponer cero. Es una inferencia condicionada por las curvas ensayadas. Diez controles históricos produjeron un cruce aparente con ese reloj aislado.
3. **[476, información perdida](Diagnostico476.json).** La red aprende a estimar el daño en 25 zonas. En compresión fuerte estimó 0,255 frente al daño observado de 0,470 en escala normalizada. El cuartil de menor daño predicho presentó 0,443 de daño real frente a 0,508 en el mayor. Hay información sobre el orden relativo. La calibración absoluta sigue siendo insuficiente, incluso en RGB, donde se predijo 0,169 para un daño por definición cero.
4. **[477, duración condicionada al evento](train477.py).** El conjunto espacial separó recuperaciones de detenciones con AUC de 0,880 en 279 archivos aptos frente a 0,868 del detector 464. Entre recuperaciones de al menos 7 s, la clasificación de ≥8 s obtuvo 0,798 frente a 0,849 con 464. La nueva red no supera al detector anterior en esa tarea. La puntuación de duración no basta para afirmar que se alcanzó el T90.
5. **[478, decisiones combinadas](politica478.py).** Se mide desde la retirada estimada hasta el primer cruce programado del 90 %. A partir de 8 s se entrega solo la categoría, usando retrospectivamente hasta 9,9 s de observación desde la retirada estimada. Un FP es cualquier resultado en un control o una emisión previa al cruce verdadero. Una confusión de lado es atribuir un tiempo a la categoría contraria. Las abstenciones permanecen en los denominadores de cobertura.

## Límite físico y siguiente experimento

En el [banco inicial](Banco478.md), con compresión fuerte, 8 de 24 recuperaciones prolongadas seguían idénticas a sus controles al cruzar el 90 %. Dos pares de archivos siguieron siendo idénticos hasta el final y el lector se abstuvo. Ninguno de los 24 episodios prolongados alcanzó el 95 % en la ventana. Exigir una meseta completa impediría aprovecharlos.

La prioridad es contrastar el seguimiento de la misma huella entre la última imagen antes de presionar y las primeras imágenes descubiertas, en especial cuando la cámara se mueve. Conviene medir por separado el primer instante en que puede distinguirse una detención y el intervalo de tiempo compatible con el corte de 8 s. El resultado cerca de 8 s exige una nueva muestra independiente y capturas reales autorizadas, idealmente comparando los fotogramas directos del iPhone con su codificación. Este estudio no establece rendimiento clínico.
