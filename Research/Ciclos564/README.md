# Capilar 564–568 · ¿Qué cambia al medir la luz alrededor del pulpejo?

[Abrir el visor de 144 escenas](Capilar568.html) · [Captura directa del iPhone](../../iPhone/Directa564.md) · [Resultados de video](Tomas568.csv) · [Resultados de las 21 zonas](Nativo568.csv) · [Reproducción](Metodo568.md)

**La captura directa queda disponible en el laboratorio del iPhone. El lector automático 568 queda descartado para uso en la app.** El nuevo reloj interno predijo mejor los tiempos de los rellenos lentos, pero la decisión de publicar una cifra falló. En el examen principal produjo un falso positivo y ningún acierto. Se mantiene la base experimental 544 para videos cortos. El lector habitual del teléfono conserva su cálculo de T90.

Son ensayos de ingeniería con simulación. La captura se probó con imágenes generadas en el Mac que atravesaron el código Swift de la aplicación. Falta verificar el comportamiento en una cámara física. Ninguna cifra acredita precisión clínica.

## Las cinco mejoras

| Ciclo | Qué se implementó | Qué permitió comprobar |
|---|---|---|
| 564 | [Captura sin película](../../iPhone/App/DirectSignal564.swift) antes de la codificación. Exportación local de color relativo, huecos e incidencias | El MOV puede borrar, invertir y crear variaciones pequeñas en la misma imagen de entrada. |
| 565 | [Referencia individual](huella565.py) de 13 zonas, de la falange y de su entorno. En el teléfono, referencia de reposo por zona | El reposo medido permite ensayar una referencia separada del último cuadro. El banco automático carece de ese reposo. |
| 566 | [16 redes](train566.py) con convoluciones temporales, memoria GRU, avance, pausa y distribución de tiempo. La supervisión entre pares se usa al entrenar | Las 13 zonas y el mayor peso del RGB mejoran algunos recuentos. El mejor error lento medio fue el de la variante con las entradas anteriores. |
| 567 | [Comparación de relojes](arbitro567.py), [prefijos recortados](prefijos567.py) y [control del generador](placebo567.py) | La compresión demora la primera diferencia observable. Una puntuación alta puede acompañar una detención. |
| 568 | [Examen fijado por adelantado](Plan.md) y ocho puntos exteriores adicionales en el teléfono. Tras el examen se probaron por separado la corrección con testigos y otra geometría | Se puede corregir parte de la luz extendida. Si la luz imita el cambio solo en el centro, todos los puntos observados pueden coincidir. |

## Video automático con retirada estimada

La comparación se hizo sobre los mismos archivos a los 8 s. Se toma como referencia el primer cruce de la recuperación global programada al 90 % desde el comienzo de la retirada. Un acierto exige una cifra, seguimiento anatómico correcto y error absoluto estrictamente inferior a 0,5 s. En controles sin blanqueamiento o con detención previa al 90 %, cualquier cifra cuenta como falso positivo. Una cifra en una recuperación que cruzará después de 8 s cuenta como anticipación. La abstención nunca equivale a declarar una prolongación.

| Serie y lector | Cifras en cruces visibles | Aciertos en todos los cruces | Aciertos de 6–8 s | Falsos positivos | Anticipaciones |
|---|---:|---:|---:|---:|---:|
| Principal · 562 | 5/336 | 1/336 | 1/192 | 0/768 | 0/48 |
| Principal · 562R | 0/336 | 0/336 | 0/192 | 0/768 | 0/48 |
| Principal · 568 | 0/336 | 0/336 | **0/192** | **1/768** | 0/48 |
| Inicio compartido · 562 | 1/120 | 1/120 | 0/102 | 0/288 | 1/24 |
| Inicio compartido · 562R | 0/120 | 0/120 | 0/102 | 0/288 | 0/24 |
| Inicio compartido · 568 | 1/120 | 1/120 | **1/102** | 0/288 | 0/24 |

Los 1.584 archivos proceden de 176 manos simuladas, cada una con tres maniobras y tres formatos. Las 128 manos principales se dividieron en dos series de 64. Las otras 48 forman un reto con bifurcación de las curvas a los 5, 6 o 7 s y con otra distribución de tiempos. La cifra correcta en ese reto fue 6,61 s frente a 6,77 s programados. El control emparejado fue rechazado. El lector decidió 1,23 s después del cruce. Un solo acierto no permite caracterizar la demora. [Resultados completos](Resultados568.json)

### Por qué se perdieron las cifras

De 192 llegadas lentas, 180 superaron el seguimiento inicial, 91 las condiciones de recuperación y 86 la concordancia temporal. Entre esas 86 había 51 aciertos potenciales con geometría adecuada. El mismo filtro preliminar dejó pasar 59 controles. La decisión final descartó todas las llegadas lentas. El umbral de la rama rápida sí dejó pasar una detención al 89,5 % en RGB sin pérdida. El candidato dio 1,92 s y asignó a esa detención una puntuación de 0,8244. La llegada de la misma mano, a los 3,27 s, recibió 0,7779. Subir el umbral a partir de ese fallo ocultaría el error en este examen. Se conservaron intactos los criterios. [Auditoría](Auditoria568.json)

| Formato en 64 recuperaciones lentas | Error 562R | Error 568 | Tiempos 568 a menos de 0,5 s | También con tejido correcto | Llegada mejor puntuada que su control |
|---|---:|---:|---:|---:|---:|
| RGB sin pérdida | 0,622 s | 0,531 s | 40 | 38 | 61 |
| H.264 CRF 18 | 0,726 s | 0,621 s | 32 | 30 | 57 |
| H.264 CRF 28 | 1,033 s | 0,954 s | 22 | 21 | 44 |

La última columna compara dos lecturas después del examen. Un usuario solo aporta una toma. Saber ordenar el par no resuelve cuál de las dos cruza el 90 % cuando se evalúa sola.

### ¿Mejoró el cálculo del tiempo?

El error interno obliga a estimar un tiempo para todas las llegadas, incluidas las rechazadas y las que se siguieron mal. Es una prueba del reloj. En el examen principal 568 carece de cifras emitidas sobre llegadas válidas, por lo que su error en cifras aceptadas es indeterminado.

| Llegadas | Error absoluto medio 562R | Error absoluto medio 568 | Dentro de 0,5 s, antes y después |
|---|---:|---:|---:|
| Todas las principales | 0,831 s | 0,718 s | 121 → 154 de 336 |
| Lentas del norte | 0,728 s | 0,660 s | 40 → 48 de 96 |
| Lentas del sur | 0,860 s | 0,745 s | 42 → 46 de 96 |
| Lentas principales | 0,794 s | **0,702 s** | 82 → 94 de 192 |
| Lentas con inicio compartido | 1,036 s | **0,883 s** | 38 → 50 de 102 |

La reducción media en los lentos principales fue de 0,092 s. El intervalo de remuestreo por mano del 95 % para la diferencia de error fue de −0,185 a −0,012 s. Los dos intervalos por separado incluyen el cero. En el reto, la diferencia fue −0,152 s, intervalo de −0,265 a −0,052 s. Cada mano se remuestreó con sus tres formatos juntos.

Una referencia que sabe de antemano que la respuesta cae entre 6 y 8 s y dice siempre 7 s logra **0,494 s** en los lentos principales y 96/192 dentro del margen. Por ello se comprobó también el orden entre manos. La correlación de rangos de 568 en las 64 manos fue 0,296, intervalo de 0,055 a 0,506, frente a 0,055 en 562R. Al mezclar las referencias entre manos del mismo panel, el error medio de 568 pasó de 0,702 a 0,795 s. Hay información individual, pero todavía domina la dificultad de reconocer el final. [Cálculo](auditoria568.py)

## Cámara y luz, con retirada conocida

En **Prueba de cámara · Laboratorio → Directa 564 · sin video** se pueden seguir 13 zonas interiores y 8 testigos exteriores. Los testigos son cuadrados naranjas superpuestos al encuadre. Cada punto utiliza su propia plantilla y su referencia del primer segundo. Se guardan cambios relativos si se solicita la exportación. Las incidencias interrumpen la señal. La app permite superponer un testigo y una zona. El ajuste de iluminación y el análisis de los cruces se investigan fuera del teléfono.

En el ejemplo inicial con una onda de luz, la captura de 21 zonas dio 6,87 s frente a 6,80 s programados. Sin corrección quedó en duda. En la versión que pierde textura y cambia la exposición se abstuvo. Los dos ejemplos se muestran por separado del banco de 72 tomas.

| 72 tomas de 1080p con la misma textura y ocho perfiles | Cifras en 32 llegadas | Aciertos | Falsos positivos | Anticipaciones |
|---|---:|---:|---:|---:|
| 13 zonas sin corrección | 0 | 0/32 | 0/32 | 0/8 |
| 13 zonas y corrección con 8 testigos | 3 | **2/32** | **0/32** | **0/8** |
| Exigir cifra por ambas vías | 0 | 0/32 | 0/32 | 0/8 |

Las dos cifras correctas fueron 6,03 y 6,07 s con T90 de 6 s. La tercera fue 6,60 s para otra referencia de 6 s con una mancha de luz móvil. No se recuperaron los tiempos de 6,8 a 7,9 s en este banco. Ocho controles imitaban exactamente ocho llegadas de 6,8 s incluso en los testigos. Se rechazaron ambos lados de esos pares. La ausencia de falsos positivos aquí no establece seguridad ante otros perfiles de luz. [Plan complementario](Nativo568.md) · [Resultados](Nativo568.json)

### Intentos que fallaron

La primera serie de 13 zonas comparó señal directa y MOV generado por AVFoundation en macOS. La primera regla acertó 2/2 en el montaje sencillo y 7/16 en un reto con variaciones de fase y luz. Dio cifras en 6/12 controles y se adelantó en 1/4 pendientes. La segunda regla añadió un filtro de dirección del color y retroceso. Redujo los fallos a cero y conservó cinco aciertos en ese mismo reto, ya usado para desarrollo. En otras 32 tomas multicanal perdió los 16 casos positivos y dejó pasar un reflejo. Se descartó. [Resultados por toma](Camara568.csv) · [Criterios de transferencia](Transferencia568.md)

En la transferencia, una recuperación de 6,8 s y una iluminación local sobre tejido invariable generaron **421 cuadros idénticos píxel por píxel**. El visor permite alternar entre las escenas t2-68 y t2-reflejo. Este contraejemplo fue construido deliberadamente. Establece que con esas entradas el problema no tiene solución única. No mide la frecuencia de esa confusión en la práctica.

### Pruebas sobre la geometría

Se hicieron dos experimentos adicionales de 4.096 series de color cada uno. Ambas pruebas usaron 128 configuraciones por experimento, repitiendo las condiciones sobre cada configuración. Son simulaciones matemáticas con retirada conocida. No se suman a los videos ni a las pruebas de Swift.

- Con luz extendida que seguía el plano supuesto por el lector, usar el anillo aumentó los aciertos de 101 a 344 de 512, y redujo de 76 a 0 las cifras en 384 controles. Con luz curva, los aciertos bajaron de 121 a 112 y persistieron 24 falsos. Si tres testigos recibían cambio del propio tejido, perdió todas las cifras. Ante una copia exacta limitada al centro, aceptó los 128 controles de imitación. [Primer experimento](Anillo568.json)
- En otras 128 configuraciones se distribuyeron los mismos ocho puntos en dos radios y se ajustó una superficie cuadrática. Bajo luz cuadrática se pasó de 81 a 359 aciertos de 512, con 1 y 0 falsos entre 384 controles. Con un foco móvil se pasó de 43 a 219, con 0 falsos en ambos. Ante la imitación local aparecieron 98 falsos nuevos. El teléfono conserva un solo radio. [Segundo experimento](Radios568.json)

## Decisión y siguiente paso

La prioridad es averiguar en tomas reales cuánto del cambio central pueden anticipar los testigos durante el reposo, cuando se sabe que no hubo compresión. Después se podrá comparar ese error de predicción con el tamaño del último tramo de la recuperación. Si la luz no se explica desde fuera, habrá que buscar otra observación independiente o mantener la abstención. El protocolo de captura ya permite recoger las señales sin guardar imágenes.

En el único video personal disponible el lector experimental encontró 1,9 s de señal posterior a la retirada estimada y rechazó la identidad o el inicio inciertos. Se procesó solo en el Mac. No se utilizó para entrenamiento ni para escoger umbrales. La reserva 2.1.5 sigue intacta.
