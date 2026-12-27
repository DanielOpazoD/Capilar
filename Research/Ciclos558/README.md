# Capilar 558–562 · ¿Qué parte del cambio de color pertenece al pulpejo?

[Abrir el visor](Capilar562.html) · [Comparar 1.800 videos a los 8 s](Comparacion562.csv) · [Método y reproducción](Metodo562.md) · [Criterios previos](Plan.md)

**Se mantiene 544 como base experimental para videos cortos.** Las 32 redes mejoraron el cálculo interno de los rellenos lentos frente al lector largo de 556. Ningún T90 lento cumplió las condiciones para entregar una cifra correcta. 562 cometió tres errores en las dos evaluaciones combinadas. La variante 562R se abstuvo en todas las tomas de su evaluación. No se modificó la aplicación de iPhone. Investigación con imágenes sintéticas, sin validación clínica.

## Qué se pierde al comprimir el video

Para cada una de 100 manos simuladas, una toma alcanza el 90 % entre 6 y 8 s y otra se detiene antes. Se repite cada par con tres codificaciones. La red analiza cada toma por separado. Al comparar después, se comprueba si la toma que cruza recibe una puntuación de avance local mayor. En la práctica se dispone de una sola toma.

| Codificación | Orden correcto de 100 | Empates | Orden inverso | Pares idénticos hasta 8 s | Error interno de 562 en las llegadas |
|---|---:|---:|---:|---:|---:|
| RGB sin pérdida | 98 | 0 | 2 | 0 | 0,604 s |
| Compresión CRF 18 | 88 | 0 | 12 | 0 | 0,680 s |
| Compresión CRF 28 | 67 | 10 | 23 | 9 | 0,845 s |

**El 98 de 100 mide la capacidad de ordenar dos señales de la misma mano.** Con llegadas y detenciones de manos distintas, los porcentajes de orden correcto, dando medio punto a los empates, bajan a 83,6 %, 76,4 % y 67,1 %. El color de cada mano y su iluminación siguen influyendo en la comparación. La diferencia entre RGB y video comprimido también incluye la conversión del espacio de color y el muestreo de crominancia. El experimento no cuantifica cuánto ganaría la cámara directa del iPhone.

En CRF 28, 29 pares lentos todavía eran idénticos al producirse el cruce programado y nueve seguían así al llegar a 8 s. Todos los pares con imágenes idénticas hasta cada corte de 6, 7 u 8 s dieron decisiones iguales, sin diferencias superiores a 0,00001 en tiempo estimado, avance local o confianza. La comparación se hizo sobre cuadros decodificados. El codificador pudo usar cuadros futuros. [Primer cuadro diferente](Pares562.json) · [Puntuaciones por códec](Separacion562.json)

## Cuántas mediciones se pueden utilizar

A los 8 s desde el comienzo de la retirada, el primer examen incluyó 104 manos y 936 videos. Las dos series adicionales sumaron 96 manos y 864 videos. Cada mano aporta una recuperación, una detención y un control sin blanqueamiento, cada uno en tres codificaciones. Se requieren tejido correcto, cruce ya ocurrido y error absoluto inferior a 0,5 s.

| Prueba | Lector | Cifras emitidas | Aciertos / cruces visibles | Aciertos lentos | Falsos positivos / controles | Anticipaciones / pendientes |
|---|---|---:|---:|---:|---:|---:|
| Primer examen | 556 largo | 0 | 0/273 | 0/156 | 0/624 | 0/39 |
| Primer examen | 562 | 1 | 0/273 | 0/156 | 0/624 | 0/39 |
| Dos series adicionales | 556 largo | 0 | 0/252 | 0/144 | 0/576 | 0/36 |
| Dos series adicionales | 562 | 2 | 0/252 | 0/144 | 1/576 | 1/36 |
| Dos series adicionales | 562R | 0 | 0/252 | 0/144 | 0/576 | 0/36 |

La única cifra del primer examen fue 5,97 s frente a 5,03 s de referencia. De 156 cruces lentos, 130 superaron el filtro preliminar y 53 de esos 130 habrían sido aciertos. El mismo filtro admitió 205 controles. El último filtro rechazó todos los casos lentos. Permitir emitir cifras antes de esa comprobación introduciría numerosos falsos positivos. La prueba suplementaria con dos segundos adicionales de confirmación tampoco recuperó aciertos.

En las series nuevas, 562 informó **7,16 s en dos videos RGB idénticos durante los 348 cuadros disponibles**. A los 8 s ambos estaban al 89,18 %. El primer píxel distinto apareció a los 8,167 s. Uno cruzó a los 8,40 s y el otro se detuvo en 89,5 %. Hasta el límite, ambos debían quedar sin cifra. Es imposible inferir cuál de esas dos continuaciones ocurrirá observando solo su tramo común. Este ejemplo tampoco demuestra que todos los cruces anteriores a 8 s sean indetectables. [Ver el par](Par562.json)

## ¿Aprendió a medir el tiempo individual?

El error interno obliga a calcular un tiempo incluso cuando el lector se abstiene. Esta comparación usa exactamente las mismas llegadas visibles en cada fila. No estima el error de las cifras que vería el usuario.

| Prueba | Lector | Error absoluto medio en todos los cruces | Error en 6–8 s | Pronósticos lentos a menos de 0,5 s |
|---|---|---:|---:|---:|
| Primer examen | 556 | 1,739 s | 2,039 s | 25/156 |
| Primer examen | 562 | 0,828 s | 0,727 s | 67/156 |
| Series adicionales | 556 | 1,746 s | 2,153 s | 12/144 |
| Series adicionales | 562 | 0,786 s | 0,691 s | 64/144 |
| Series adicionales | 562R | 0,749 s | **0,627 s** | **68/144** |

El cambio lento de 562 frente a 556 en el primer examen fue −1,312 s, intervalo por mano del 95 % de −1,600 a −1,015 s. La [variante 562R](Replica562.md) combinó lecturas a los 6, 7 y 8 s. Mejoró frente a 562 en ambas series adicionales. El cambio agrupado fue de −0,064 s, intervalo de −0,116 a −0,016 s en 5.000 remuestreos por mano. [Examen](Resultados562.json) · [Réplica](ResultadosR562.json) · [Tres cortes del primer examen](Tomas562.csv)

**Revisión con Fable 5.2 Max.** Fable revisó resultados agregados y propuso contrastar la concentración alrededor del promedio, comparar pares que comparten su inicio y cuantificar la incertidumbre por mano. Se hicieron 10.000 intercambios de referencias entre manos de una misma serie, conservando juntos los tres códecs. Se calculó la correlación de rangos a partir del pronóstico medio de cada mano.

| Modelo y muestra lenta | Manos | Spearman e intervalo del 95 % | Error tras intercambiar referencias | Error real | Error al responder siempre 7 s |
|---|---:|---|---:|---:|---:|
| 562 inicial | 52 | 0,150 [−0,139 a 0,422] | 0,773 s | 0,727 s | 0,481 s |
| 562 adicional | 48 | 0,330 [0,057 a 0,551] | 0,791 s | 0,691 s | 0,475 s |
| 562R adicional | 48 | 0,405 [0,135 a 0,615] | 0,752 s | 0,627 s | 0,475 s |

En las series adicionales hay información individual, aunque la precisión sigue siendo insuficiente. Responder siempre 7 s tiene la ventaja de saber de antemano que el desenlace cae entre 6 y 8 s. Esa comparación ayuda a detectar que las estimaciones se concentran en el centro del intervalo. No resuelve la detección de los controles. Tampoco se interpreta una abstención como «más de 8 s». El lector podría haber perdido el tejido o el inicio de la retirada. [Análisis exploratorio](Informacion562.json)

## Qué aportó la referencia óptica

Se siguieron 169 posiciones de tejido agrupadas en nueve sectores. Otros parches alejados del pulpejo midieron la iluminación en dos lados de la escena. Para valorar la reconstrucción se comparó la deriva prevista con el cambio de color de una toma simulada equivalente sin blanqueamiento. La medida es el error absoluto de 22 × Δ log(R/G) por archivo alineado, en unidades de color. Un error menor indica mayor concordancia con esa referencia.

| Conjunto | Archivos alineados | Sin corregir | Falange | Solo fondo | Red combinada | Red con sustitución por falange al faltar fondo |
|---|---:|---:|---:|---:|---:|---:|
| Examen inicial | 618 | 0,596 | 0,257 | 0,480 | **0,208** | 0,194 |
| Dos series adicionales | 576 | 0,467 | 0,333 | 0,353 | **0,185** | 0,276 |

La red combinada redujo el error respecto de la falange en ambos conjuntos. Sin fondo fiable, en el primero ganó la falange, 0,193 frente a 0,225. En el segundo ganó la red, 0,196 frente a 0,373. Se descartó el cambio automático de referencia. No se ha aislado cuánto de la ganancia conjunta se debe al fondo, a la falange o a otras entradas. [Auditoría](Optica562.json) · [Regla exploratoria](ReglaOptica562.md) · [Resultados por serie](Condicional562.json)

En 403 de los 936 archivos iniciales no hubo dos referencias exteriores fiables simultáneas. En los 600 videos de llegada de ambos conjuntos, el filtro geométrico adicional redujo los parches que tocaban un dedo de 10.256/693.296 a 41/409.278. También redujo de 334 a 250 los videos con fondo utilizable en algún instante. Este filtro se evaluó aparte. Las perturbaciones de iluminación sobre los mismos 312 controles nulos originales no generaron cifras. Las copias perturbadas no añaden manos independientes. [Geometría](Exterior562.json) · [Perturbaciones](Estres562.json)

## Decisión para la siguiente ronda

Priorizar la señal de cámara antes de comprimir y medir cuánto tarda en aparecer una diferencia perceptible. Generar pares nuevos con la misma historia hasta 5, 6 o 7 s, separarlos después y cortar cada prefijo antes de codificar. Comparar la señal directa, la exportación del teléfono y la versión comprimida de una misma escena. Evaluar si se puede aprender una referencia propia de cada mano con zonas no presionadas y con el pulpejo antes de la compresión. La prueba decisiva exige identificar el cruce en una toma aislada, con el T90 global y el límite de observación de 8 s intactos.

En la única grabación personal disponible, el lector experimental encontró 1,9 s de señal posterior a la retirada estimada, sin apoyo de fondo en los ocho instantes disponibles y con identidad o retirada incierta. Se abstuvo. No se usó para entrenar ni para escoger umbrales. La reserva 2.1.5 queda intacta.

Se realizaron dos tandas de cuatro GPU L4 en Google Cloud, 120.000 pasos de entrenamiento en total. Los registros arrojan unos USD 0,54 de cómputo estimado incluyendo espera según las [tarifas de Cloud Run](https://cloud.google.com/run/pricing). La factura puede diferir. Se verificó el retiro de trabajos, depósitos y cuentas temporales en [la primera tanda](nube/Restauracion.json) y [la segunda](onda/nube/Restauracion.json).
