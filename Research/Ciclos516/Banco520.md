# Capilar 520 · Del color local al T90 global

**Pregunta.** Aunque se conociera la recuperación de cada zona del pulpejo, ¿bastaría con esperar a que la mitad de ellas cruzara el 90 %? En este simulador una mayoría puede anticiparse a la recuperación global o retrasarse. La referencia se define sobre la recuperación ponderada instante a instante.

## Diseño

Se conserva el diseño de 514 con nuevos sorteos de mano, orden de los estratos, tiempos, factores y cinéticas. Cada mano produce una toma activa, una detención al 89 o 89,5 % y una toma sin blanqueamiento. De la misma secuencia de cada toma se generan RGB sin pérdida y H.264 con CRF 18 y 28 a 30 cuadros por segundo. Hay diez segundos tras la retirada.

| Serie | Semillas | <7 s | 7 a <8 s | 8 a 8,5 s | >8,5 s | Archivos |
|---|---|---:|---:|---:|---:|---:|
| Desarrollo | 31064001–31064008 | 1 | 3 | 3 | 1 | 72 |
| Examen | 31065001–31065016 | 2 | 6 | 6 | 2 | 144 |
| Réplica | 31066001–31066016 | 2 | 6 | 6 | 2 | 144 |
| Extra | 31067001–31067016 | 2 | 6 | 6 | 2 | 144 |
| Evaluación | 48 manos | 6 | 18 | 18 | 6 | 432 |

Las tres series de evaluación contienen 10 manos de 7,5 a menos de 8 s y 18 de 8 a 8,5 s. Una llega exactamente a 8 s y ninguna a 8,5 s. La unidad de muestreo es la mano. Las tres compresiones y sus controles conservan la misma partición.

Hay 24 manos de evaluación con cinética Weibull y 24 de doble exponencial. En cada serie se equilibran las dos modalidades de movimiento, su interacción, la cinética, la iluminación, el contraste y el cambio de color de un dedo vecino. El examen combina luz estable y descendente, la réplica combina inversión y rebote, y la serie extra combina luz estable y rebote. Se mantiene el generador anatómico previo con destellos intensos desactivados. Las simulaciones carecen de validación clínica.

## El coste de votar por zonas

[Zonas520.npz](Zonas520.npz) contiene las referencias programadas de las 56 manos. La columna `seed` identifica la mano, `weights` guarda sus 13 pesos y `llega` y `detenida` tienen dimensión 56 × 301 × 13. El cuadro 0 corresponde a la retirada, el 300 a 10 s. La toma sin blanqueamiento carece de una recuperación normalizable. Estos datos se mantienen fuera del lector.

Para cada cuadro se calcula la suma de la recuperación de cada zona multiplicada por su peso. El T90 es el primer cuadro en que esa suma alcanza 0,90. Se verificó que coincide con la etiqueta programada en cada mano. Al detener la trayectoria se congela cada zona en el instante en que el conjunto llega al límite. Algunas zonas más rápidas ya superaron el 90 %.

| Hecho programado en evaluación | Activas al T90 global | Controles detenidos al final |
|---|---:|---:|
| Zonas que alcanzaron su propio 90 % | 340/624 | 282/624 |
| Manos con al menos la mitad del peso en zonas que ya cruzaron | 31/48 | 16/48 |
| Mínimo, mediana y máximo del peso que cruzó | 30,2 %, 53,1 %, 80,4 % | 19,4 %, 43,9 %, 67,7 % |

En las 48 activas el primer instante con al menos la mitad del peso recuperado al 90 % tuvo un error absoluto medio de 0,316 s frente al cruce global. En 36/48 quedó a menos de 0,5 s. Ese mismo criterio habría anunciado recuperación en **16/48 controles detenidos**. Incluso sin ponderar, al menos siete de trece zonas cruzaron en 11 controles. Las 48 detenciones tuvieron algún cruce local. A los diez segundos, en las activas aún quedaban 64/624 zonas por cruzar. Estos recuentos provienen de las señales programadas y describen el riesgo de usar una regla de mayoría.

## Qué conserva la imagen

[Auditoria520.json](Auditoria520.json) recoge el diseño y la comparación zonal. [Colisiones520.json](Colisiones520.json) contrasta las activas con sus gemelas detenidas. Se decodificaron todos los cuadros de los 144 pares de evaluación. En ningún par hubo diferencias de imagen antes de que las curvas programadas se separaran. En CRF 28 la activa de la mano 31066010, con T90 de 6,67 s, y su control detenido tienen **el mismo archivo byte a byte**. Deben conservarse ambos en la evaluación. Hay 431 archivos distintos por SHA-256 en las 432 tomas reservadas.

En la tabla, «idénticos» exige igualdad de todos los píxeles hasta el cuadro indicado. La señal local exige cinco cuadros consecutivos con concordancia espacial de signo en el canal verde entre el par comprimido y el par RGB. Se compara también con el mapa de diferencias desplazado un tercio de la imagen en ambas direcciones. Esta auditoría usa ambos videos y la referencia sin pérdida.

| Pares | n | Idénticos al T90 | Idénticos a T90 + 0,5 s | Señal local al T90 | Señal local a T90 + 0,5 s |
|---|---:|---:|---:|---:|---:|
| Todas · RGB sin pérdida | 48 | 0 | 0 | — | — |
| Todas · CRF 18 | 48 | 0 | 0 | 10 | 40 |
| Todas · CRF 28 | 48 | 13 | 5 | 6 | 29 |
| 7 a <8 s · CRF 18 | 18 | 0 | 0 | 1 | 14 |
| 7 a <8 s · CRF 28 | 18 | 6 | 1 | 2 | 10 |
| 8 a 8,5 s · CRF 18 | 18 | 0 | 0 | 5 | 16 |
| 8 a 8,5 s · CRF 28 | 18 | 4 | 3 | 4 | 11 |

En la ventana que termina justo antes de 8,25 s, 33 manos ya habían cruzado el T90. Al comparar esas mismas 33 con la ventana que termina justo antes de 9,75 s, en CRF 28 se conservó la señal local en 17, apareció en 8, desapareció en 1 y siguió ausente en 7. En CRF 18 las cantidades fueron 24, 8, 0 y 1. Se usaron los cuadros 247 y 292 desde la retirada. Una diferencia entre imágenes por sí sola puede proceder de la compresión. Estos resultados describen la evidencia disponible, independientemente de las predicciones del lector.

## Contraste después del cierre

`huella520.py` compara el reloj óptico condicional con el T90 global programado, y con la mediana simple y ponderada de cada malla. Solo se comparan resúmenes por toma. Las 25 celdas ópticas y las 13 zonas del generador tienen límites y pesos distintos. La estimación de cada celda óptica procede del ajuste con datos hasta 8 s y puede extrapolar más allá de la última observación a 9,5 s. El reloj de la curva agregada y la confirmación posterior se cuentan por separado. Una hipótesis interna que arroja una cifra en un control no equivale a una cifra publicada por Capilar.

En la malla programada un cruce posterior al cuadro 300 queda censurado. La mediana se considera desconocida si la mitad del peso o siete de las trece zonas, según el método, aún no ha cruzado al cierre. Un caso de peso exacto 50 % se fecha en el primer instante que alcanza ese peso. En la malla óptica, las celdas sin ajuste se excluyen de la mediana y se informa su número. Se cuentan por separado las extrapolaciones más allá de 9,5 y de 10 s. Las tomas sin blanqueamiento carecen de referencia local y global.

En `Huella520.json`, `llega.all.vsGlobal` compara las estimaciones disponibles con la referencia. `pairedVsGlobal` restringe el contraste al mismo conjunto de tomas. El sesgo es el promedio de la primera magnitud menos la segunda. Las comparaciones exclusivas del generador usan una fila por mano y las ópticas usan una fila por codificación, con el número de manos como denominador adicional. No se asume independencia entre las tres versiones de cada toma.

## Reproducción

Desde `Research/Ciclos516` en el entorno completo del proyecto, con bancos históricos disponibles. La captura y los perfiles se pueden ejecutar por lote, en el mismo orden en que se generan los grupos.

```bash
source entorno.sh
mkdir -p "$Z20"
CAP_RENDER=10 bash simular520.sh render
CAP_AUDIT=3 "$P" -B auditar520.py
CAP_CPU=9 CAP_COLOR=4 bash simular520.sh capture
bash simular520.sh profiles > "$Z20/profiles.log"
"$P" -B -m unittest pruebasBanco520
# Solo tras el cierre del lector y la creación de Evaluacion520.jsonl
"$P" -B huella520.py
```
