# Capilar 50 · ¿Dónde está la huella y cuántos puntos hacen falta?

**El centro anatómico del pulpejo y el centro del blanqueamiento pueden estar en lugares distintos.** La prueba de presión lateral mostró que el lector seguía el dedo, pero apenas cambiaba de sitio con la huella. El nuevo localizador por color siguió una mediana del 86 % del desplazamiento. Es retrospectivo y está separado de la medición del tiempo.

Los resultados proceden de simulaciones locales. No se utilizaron personas ni la reserva 2.1.5. No cambian el motor de las aplicaciones de iPhone o Mac y no acreditan utilidad clínica.

## Zona de medición actual

El detector de [anatomía](../Piloto33/extraer33.py) busca el dedo bajo presión, estima su punta, orientación y radio aparente y contrasta la retirada con otra estimación de la zona cubierta. La [referencia](../Tejido44/registro44.py) combina la posición visual de la punta con un desplazamiento relativo al radio, aprendido con ejemplos de pose. Un centro anotado como contacto a 0,65 s sirve de identificador. La malla usa el origen de seguimiento alrededor de los 0,85 s, el desplazamiento de pose y la traslación de los contornos de la falange en cada cuadro.

En la vía densa el centro se calcula como origen + desplazamiento de seguimiento + radio × desplazamiento de pose. Los puntos se distribuyen en un rectángulo rotado con el dedo, entre ±0,51 radios en el eje transversal y ±0,48 en el longitudinal. Se comparan con hasta 153 posiciones de falange. Las ramas heredadas pueden usar otras agrupaciones de muestras. Este procedimiento estima una zona plausible. No mide la fuerza ni delimita directamente la superficie mecánica de contacto.

### Qué mostró la presión descentrada

Se ensayaron 96 manos nuevas, con y sin guantes, a izquierda, centro y derecha. Cada posición tiene una recuperación y una detención al 89 %. En total fueron 576 tomas, sin un foco adicional de brillo. El [protocolo](PlanCentro.md) define el centro de la huella de blanqueamiento antes de aplicar la iluminación y la cámara. La zona sombreada en blanco en el visor delimita al menos la mitad de la intensidad espacial teórica de esa huella. El T90 sigue al 90 % de recuperación temporal.

| Prueba de posición | Centro usado por el reloj | Centro por cambio óptico |
|---|---:|---:|
| Movimiento lateral de la estimación, mediana en 83 tríos con recuperación | −0,63 px | 10,59 px |
| Fracción mediana del movimiento real seguido | −5,1 % | 85,9 % |
| Tríos en que siguió al menos la mitad del desplazamiento | 6/83 | 83/83 |
| Error mediano en 336 tomas laterales con mapa | 0,475 radios | 0,102 radios |
| Error mediano en 168 tomas centradas con mapa | 0,267 radios | 0,074 radios |
| Centro a menos de un cuarto del radio en las tomas con mapa | 90/504 | 490/504 |

El desplazamiento programado entre extremos fue de 12,06 px de mediana en el mapa de 90 × 160. El signo negativo indica un desplazamiento en sentido contrario. Solo 83/96 tríos de recuperación y 81/96 tríos de detención tuvieron las tres posiciones medibles. En las detenciones la fracción seguida fue 85,8 % con el nuevo centro. Las distancias se expresan en radios aparentes de cada toma. Se tomaron las medianas de las razones por trío. El intervalo de remuestreo por mano para la fracción en recuperaciones fue de 83,3 % a 88,0 %.

El reloj existente dio 57 mediciones válidas de 96 cruces centrados y 88 de 192 laterales. Hubo 4 y 7 falsos respectivamente entre las detenciones. Esos tiempos corresponden al lector anterior a la corrección de sitio. No se han recalculado usando el centro por color.

### ¿Se mantiene cuando cambia la luz?

En las 1.152 tomas del examen de mallas se excluyeron 144 controles sin blanqueamiento del estudio del sitio. Hubo 903 mapas de seguimiento evaluables en las 1.008 restantes. De las 202 cifras emitidas se reconstruyeron 201 mapas. En 193/201 el centro usado estuvo en la mitad más intensa de la huella durante al menos la mitad de los instantes evaluados. En promedio, dentro de esa zona quedó el 75,3 % de las posiciones de la malla completa y el 92,1 % de las de su núcleo interior. Eso describe superposición geométrica, sin demostrar que un núcleo más pequeño mida mejor el tiempo.

El localizador experimental busca el centro de los puntos con un cambio de color coherente en una zona de 41 × 41 posiciones. Compara el tramo de 0,65 a 1,1 s con tres ventanas posteriores. En 23 de 903 casos sin apoyo mantuvo el centro inicial. En 623 redujo el error y en 257 lo aumentó. La mediana bajó de 0,373 a 0,241 radios. En 126 tomas con cámara automática y reflejo, la mediana pasó de 0,381 a 0,289 radios. La huella simulada, las etiquetas de tiempo y las demás grabaciones de la mano no entran en el localizador.

**Decisión.** Mantener el centro óptico como una segunda hipótesis. El ensayo lateral favorece su identificación porque la cámara está simulada y las tomas laterales no añaden reflejo. Antes de usarlo para el T90 hay que comprobar la posición lateral con reflejos móviles y validar en manos nuevas si mejora el reloj sin crear falsos. Al evaluar un cierre temprano solo se podrán usar los cuadros presentes hasta su emisión.

[Geometría original](datos/Centro-principal.json) · [Presiones desplazadas](datos/Centro-desplazado.json) · [Desplazamiento por trío](datos/RespuestaLateral50.json) · [Centro óptico en la serie general](datos/Localizacion-principal.json) · [Centro óptico con presión lateral](datos/Localizacion-desplazado.json)

## Medir más puntos

En el examen independiente se generaron 1.152 MP4 de 144 manos. En 720 tomas hubo un T90 durante los primeros 10 s y en 432 no. El tiempo se cuenta desde el primer movimiento de retirada. El criterio de acierto es un error absoluto estrictamente menor de 0,50 s. Una respuesta en ausencia de cruce o emitida antes de que ocurra se considera falsa. Cada abstención se conserva en el denominador de cobertura.

| Indicador | Capilar 49 | Capilar 50 experimental |
|---|---:|---:|
| Cifras válidas | 181/720 | 200/720 |
| Cobertura | 25,1 % | 27,8 % |
| Aciertos | 112 | 125 |
| Aciertos sobre cifras válidas | 61,9 % | 62,5 % |
| Error absoluto medio en las 181 comunes | 0,517 s | 0,517 s |
| Error absoluto medio en todas las válidas | 0,517 s | 0,524 s |
| Aciertos antes de 5 s adicionales desde el cruce | 94 | 100 |
| Falsos en 432 controles | 2 | 2 |
| Emisiones prematuras | 0 | 0 |

Los 5.000 remuestreos emparejados por mano sitúan el aumento de cifras entre 11 y 28 y el de aciertos entre 7 y 20. Se conservaron todas las cifras previas y se repitieron los mismos dos falsos en detenciones al 89 %. Se recortó el MP4 y se reprodujo la lectura de los 183 cierres anteriores y los 19 nuevos. Esto verifica la secuencia de información. No garantiza el acierto.

De las 19 cifras adicionales, 13 acertaron y su error medio conjunto fue de 0,596 s. Nueve llegaron antes de 5 s adicionales. Los 13 aciertos nuevos procedieron de escenas sin el reflejo añadido. En los 31 cruces de 8 a 10 s ninguna versión confirmó una cifra. La ampliación queda como opción de investigación por el pequeño aumento del error medio y por los errores compartidos.

### Qué gana la resolución

Se procesaron 229.102 cuadros de 996 mapas con 1.089 posiciones de contacto y 153 referencias por cuadro. Son 284.544.684 consultas de posición, correlacionadas entre sí. De esos 996 mapas, 634 tenían cruce y permiten comparar los relojes sin seleccionar las respuestas fáciles. La tabla muestra el error absoluto medio en segundos al forzar una hora en esos 634 casos. Es una prueba de representación, diferente de la lectura selectiva de arriba.

| Posiciones de contacto | 31 tiempos | 91 tiempos | Todos los cuadros | Aciertos con todos los cuadros |
|---|---:|---:|---:|---:|
| 9 | 1,269 | 1,255 | 1,269 | 185 |
| 25 | 1,181 | 1,172 | 1,180 | 205 |
| 81 | 1,173 | 1,156 | 1,160 | 220 |
| 289 | 1,156 | 1,150 | 1,150 | 217 |
| 1.089 | 1,156 | 1,151 | 1,155 | 208 |

Con todos los cuadros, pasar de 25 a 289 posiciones redujo el error medio en 0,031 s (intervalo de 0,004 a 0,057 s). De 289 a 1.089 el cambio fue +0,005 s (de −0,010 a +0,020 s). La malla de 81 consiguió más aciertos y la de 289 el menor error promedio a esta cadencia. No resulta claro que usar todos los cuadros sea mejor que resumirlos en 91 tiempos.

En la malla de 1.089 centros, la mediana de píxeles más cercanos distintos fue de 373, 692 y 1.089 para anchos de 108, 144 y 216 píxeles. La interpolación puede compartir varios vecinos entre muestras. En la auditoría de posición de 996 mapas, el 98,34 % de los puntos de contacto y el 99,27 % de los de referencia quedaron sobre el dedo objetivo en promedio. La auditoría de pertenencia usa la forma del dedo incluso si no hubo blanqueamiento. La auditoría de la huella excluye esos controles.

### Puntos de comparación y desacuerdos

Tras el examen se repitió la comparación con 0, 9, 36 y 153 referencias y con subconjuntos de la falange. Con 289 posiciones de contacto, pasar de 36 a 153 redujo la diferencia debida a cámara automática de 1,227 a 1,153 unidades de contraste en 129 pares sin reflejo añadido. Frente a un reflejo con cámara automática, la diferencia pasó de 5,408 a 5,384 en 119 pares. El intervalo del cambio, −0,054 a +0,006, incluye cero.

En los mismos 19 casos admitidos, la sonda de 25 puntos y 31 tiempos acertó en 8, la de 289 con todos los cuadros en 11 y el consenso en 13. Si se eliminan los filtros nuevos y se mantiene solo el voto anterior de 0,98, aparece un falso adicional. En los seis errores del consenso **los seis relojes se equivocaron hacia el mismo lado**. Los errores absolutos fueron de 0,58 a 2,46 s. Acuerdo interno e independencia son propiedades diferentes.

[Protocolo y umbrales](Plan.md) · [Resultados completos](datos/Resultados50.json) · [Análisis del voto](datos/Ablacion50.json) · [Referencias y pertenencia](datos/Referencias50.json) · [Reproducción](Metodo.md)
