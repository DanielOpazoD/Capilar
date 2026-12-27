# Registro espacial por cierre · Capilar 198

[Extractor individual](causal198.py) · [Evaluación de 96 MP4 del examen 197](Contraste.json) · [Prueba de sustitución del futuro](Prefijos.json) · [Prueba de movimiento](Geometria.json)

El lector de investigación separa el instante estimado de retirada de su confirmación. Empieza a buscar cambios tras comprobar el reposo y el contacto. Requiere dos observaciones de energía consecutivas y un cambio local suficiente. En las imágenes ya disponibles, busca a frecuencia nativa el primer par de desviaciones y fecha la retirada en el cuadro anterior. El inicio queda fijado cuando aparece la evidencia y permanece invariable en los cierres siguientes. La latencia de confirmación debe ser inferior a 625 ms.

Las 38 ventanas cierran entre 0,625 y 9,875 s después de la retirada estimada, a pasos de 250 ms. El primer cierre proporciona al rastreador una vista del pulpejo con la que localizar el tejido correspondiente en la referencia de reposo. Cada cierre posterior se alinea directamente con la primera vista y corrige el resultado mediante contornos y flujo óptico. La posición calculada para un cierre posterior nunca reemplaza una anterior. Los puntos de color de cada cierre se refinan contra el relieve previo a la presión. La rama de comparación por arrastre alinea cada imagen con su antecesora y encadena los desplazamientos.

Para reducir el coste, la red 67 procesa los 52 instantes de su rejilla en un lote por película. Su parte espacial actúa sobre cada cuadro y la mezcla temporal consulta exclusivamente el presente y retardos anteriores. Se retiran dos fuentes de anticipación del registro previo. La referencia basal ya no promedia localizaciones futuras y el primer anclaje no depende de que un detector posterior confirme la retirada.

La API `obtener(path)` devuelve un atlas de forma (39, 150, 4) y la retirada estimada, o dos nulos si no dispone de una trayectoria completa. Se exige geometría inicial válida y se interrumpe tras tres observaciones consecutivas fuera de los criterios de visibilidad o posición. La salida de archivo completo requiere duración y calidad suficientes hasta el final. La estabilidad de las ventanas cerradas no basta para calificar de prospectiva la política completa de emisión de T90.

## Cómo repetirlo

Desde Research/Ciclos198/registro en el repositorio completo con los MP4 y perfiles históricos.

```sh
. ./entorno.sh
"$P" -B contraste198.py
"$P" -B prefijos198.py
"$P" -B geometria198.py
"$P" -B transferencia198.py
python3.12 -B auditar.py
```

Los tres primeros programas escriben los resultados de la repetición en build/ciclos198/registro. Esta carpeta de código contiene las tablas de la ejecución original. El último comando audita las tablas originales sin dependencias externas. [transferencia198.py](transferencia198.py) lee el manifiesto de la transferencia 203 para localizar y comprobar los archivos. Solo entrega keys, raw y start de las trayectorias completas en build/ciclos198/registro/transfer.npz. No utiliza el desenlace para decidir el seguimiento.

## Contraste histórico y sustitución del futuro

Se seleccionaron las manos 1, 11 y 21 dentro de cada combinación de cámara y grupo de contraste del reto lento 197. Se usaron las ocho películas de cada una de las 12 manos. En la [comparación](contraste198.py) se cambia una sola variable por pareja y se examina cada ventana cerrada hasta el primer fotograma que difiere. Las parejas comparten videos entre comparaciones. Las diferencias se cuentan cuando cambia cualquiera de los 66 descriptores ópticos.

| Variable | Parejas | Parejas con al menos un cierre comparable | Adelantos previos | Adelantos 198 |
|---|---:|---:|---:|---:|
| Perfusión | 48 | 48 | 0 | 0 |
| Luz | 48 | 24 | 24 | 0 |
| Movimiento de cámara | 48 | 0 | Sin información | Sin información |

En las otras 24 parejas de luz y en las 48 de cámara, el primer cambio ocurrió antes del primer cierre. Se añadió una [prueba dirigida](prefijos198.py) para poder evaluar también el efecto de desplazar la imagen después de un cierre. Se usaron tres videos, uno por intervención. En el primero se desplazaron horizontalmente siete columnas a partir de cada corte. En el segundo se alteró la exposición. En el tercero se redujo el canal verde como perturbación cromática. Se aplicaron a las imágenes del rastreador y a las ventanas de color posteriores. Esta última intervención prueba dependencia temporal del color, sin intentar reproducir la fisiología de la perfusión.

Los 114 prefijos conservaron exactamente el origen, las coordenadas y los valores medidos hasta el cierre. Los 111 cortes con mediciones posteriores cambiaron algún valor de la cola. En los tres cierres finales no había observaciones posteriores. Estos controles inspeccionan la estabilidad de las observaciones almacenadas. La posibilidad de rechazar la toma completa por una pérdida posterior se evalúa aparte.

La extracción de los 192 MP4 de transferencia duró 113,5 s con tres procesos locales y otras tareas simultáneas. Se obtuvieron 190 perfiles. Las dos ausencias se reprodujeron y correspondían al criterio de geometría. Estas cifras se refieren al seguimiento, sin puntuar detección ni error del T90. Todo el estudio se realizó con videos sintéticos.

## Tiempo, geometría y arrastre

Tanto el registro anterior como el 198 devolvieron perfiles en las 96 tomas históricas. Se procesaron en 71,9 s totales con tres procesos en CPU y carga concurrente. La mediana de tiempo de extracción por película fue 1,80 s, con percentil 95 de 2,64 s. El tiempo calculado de retirada difirió del instante del simulador en un cuadro como máximo. La mediana del retraso de confirmación del inicio fue 0,167 s y el máximo fue 0,200 s. La fecha estimada y la fecha en que hay suficientes imágenes para confirmarla son distintas.

En los 48 videos sin movimiento añadido de cámara, la distancia mediana desde el primer centro al último fue de 0,84 píxeles con el anclaje directo y 3,68 al arrastrar la posición. Cuando la cámara cambia, la distancia recorrida deja de ser una medida de error. Para estudiarlo se comparó cada video con su variante en movimiento. Se proyectó la trayectoria de la toma sin movimiento mediante la [transformación conocida del simulador](geometria198.py) y se midió la discrepancia frente a la trayectoria observada. Las referencias sintéticas solo intervienen durante esta comparación.

| Resumen entre 48 parejas | Directo | Arrastre |
|---|---:|---:|
| Mediana de la discrepancia mediana | 1,04 px | 1,26 px |
| Mediana del percentil 95 de la discrepancia | 2,18 px | 2,60 px |
| Mediana del error medio en los cinco últimos centros | 1,63 px | 1,71 px |

El anclaje directo tuvo una discrepancia final media menor en 30 de las 48 parejas. Las coordenadas corresponden al centro en la rejilla de 144 × 256 antes de refinar los puntos locales por relieve. La concordancia geométrica no permite saber por sí sola si se sigue el dedo correcto ni cuánto cambia el T90.
