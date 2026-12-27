# Capilar 57 · ¿Qué color habría tenido el pulpejo sin el destello?

**La señal óptica mejoró claramente. El avance en el cronómetro fue pequeño.** Se seleccionó 57 como lector local de investigación por la regla de [Plan.md](Plan.md) y [Decision.md](Decision.md). Los ocho falsos positivos ocurrieron en los mismos videos que con 56. No hubo pacientes ni validación clínica. Las aplicaciones Swift de macOS y iPhone siguen con su motor anterior.

En la entrega local abre **Explorar.html** para comprobar la reconstrucción contra otra toma y **Gradientes.html** para comparar 25, 49 y 81 puntos. Cada visor funciona sin conexión. El [método](Metodo.md) explica el uso de los lectores y las pruebas.

## Resultado del cronómetro

Se compararon las mismas 616 manos y los mismos 4.880 MP4 simulados, con seguimiento y detección de retirada a partir del video. Hay 2.663 cruces programados del 90 % y 2.217 videos sin cruce dentro de la ventana. T90 es el tiempo desde el primer movimiento estimado de retirada del operador hasta el 90 % del cambio óptico en el pulpejo. La emisión indica cuándo se comunicó la estimación, como máximo a los diez segundos de observación. Una abstención deja la duración indeterminada.

| Medida | 56 | 57 |
|---|---:|---:|
| Videos con cifra, incluidos los falsos | 577 / 4.880 (11,82 %) | 583 / 4.880 (11,95 %) |
| Cifras válidas sobre los cruces programados | 569 / 2.663 (21,37 %) | 575 / 2.663 (21,59 %) |
| Cifras válidas con error absoluto < 0,50 s | 405 (71,18 %) | 408 (70,96 %) |
| Error absoluto medio entre válidas | 0,444 s | 0,437 s |
| Error medio en las 568 válidas comunes | 0,444 s | 0,434 s |
| Error medio con reflejo | 0,517 s | 0,482 s |
| Error medio sin reflejo | 0,422 s | 0,424 s |
| Aciertos con menos de 5 s de espera tras el cruce | 313 | 309 |
| Falsos positivos sin cruce | 7 | 7 |
| Emisiones anteriores al cruce | 1 | 1 |
| Abstenciones | 4.303 | 4.297 |

«Válida» significa que el simulador ya había cruzado al emitirse la cifra. Aún puede tener un error de varios segundos. Hubo 7 válidas ganadas y 1 perdida, 17 aciertos ganados y 14 perdidos. Aumentó el número de aciertos y bajó ligeramente su proporción entre válidas. Los siete falsos sin cruce eran recuperaciones parciales. El otro se adelantó a una reanudación. Ninguno de los ocho tenía reflejo simulado. La dificultad de decidir cuándo ha terminado el relleno persiste incluso al quitar el brillo.

Al remuestrear 5.000 veces por mano completa, el intervalo percentil del 95 % para el cambio fue de +1 a +12 válidas, −8 a +14 aciertos y −0,021 a +0,001 s de error medio en lecturas comunes. El cambio de precisión es compatible con variación entre manos. La elección entre varios motores es exploratoria.

## Dónde funcionó

| Serie | Videos | Válidas 56 → 57 | Aciertos 56 → 57 | Error medio 56 → 57 | Falsos en ambos |
|---|---:|---:|---:|---:|---:|
| Principal | 2.304 | 390 → 392 | 269 → 267 | 0,474 → 0,470 s | 5 |
| Pausas y lentos | 320 | 42 → 43 | 28 → 29 | 0,489 → 0,530 s | 0 |
| Reanudación al límite | 160 | 0 → 0 | 0 → 0 | Sin cifra | 0 |
| Mesetas y actividad tardía | 560 | 3 → 3 | 2 → 2 | 0,441 → 0,438 s | 3 |
| Un destello | 1.152 | 112 → 115 | 90 → 93 | 0,347 → 0,317 s | 0 |
| Dos destellos | 384 | 22 → 22 | 16 → 17 | 0,318 → 0,308 s | 0 |

Con reflejo hubo una válida adicional y un acierto adicional. Con guantes hubo 259 válidas y 190 aciertos frente a 256 y 191. Con tres dedos hubo 164 y 108 frente a 163 y 107. De los 970 cruces de 5 a menos de 8 s se confirmaron 192, con error medio de 0,520 s frente a 0,504 s. Entre 8 y 10 s se confirmaron solo 7 de 326 y solo uno quedó a menos de medio segundo.

En la auditoría de rechazos, las categorías internas más frecuentes fueron fallos del registro espacial (1.024), ausencia de una fecha de cruce (912), comprobación anterior (890) y huella inestable (641). Incluyen controles en los que abstenerse es correcto. La siguiente prioridad es recuperar el registro óptico y probar una señal independiente de que se llegó al final, especialmente en pausas y recuperaciones parciales.

## Qué cambió al aislar la luz

La red aprendió a reconstruir el contraste de 25 parches en 46 instantes a partir de una toma. En simulación podemos filmar la misma trayectoria con el foco apagado. De 1.536 parejas, 945 tuvieron mapas comparables. El error por punto bajó de 7,62 a 2,21 unidades de color y mejoraron 925 de las 945. Ver [análisis óptico](Optica.md).

Se hizo un ensayo complementario a petición de Daniel. La malla adaptativa conserva 25 puntos y añade 24 donde el patrón cambia. Detectó respuesta de tejido en 152 de 228 tomas analizables con cambio y no se activó en 120 de solo brillo. La ventaja sobre la malla fija dependió del corte de cada detector. Identificar el final fue mucho más difícil. El [ensayo de densidad](Densidad.md) queda separado del cronómetro.

## Integridad

El examen sellado eligió 57 con 575 válidas, 408 aciertos, 8 falsos y error medio de 0,437856 s. El recorte físico encontró un conflicto entre dos instantes de decisión. El adaptador de orden cronológico respeta la primera cifra reproducible para todas las rutas en conflicto. Cambió un video, de 4,873 a 5,453 s con objetivo de 5,315 s. La emisión ocurrió 0,133 s antes. Los conteos y la elección se conservaron. El error medio final es 0,437325 s. Se conservan el [resultado original](datos/Sellado.json), la [corrección](datos/Orden.json), el [resultado final](datos/Resultados.json) y la [auditoría](datos/Pruebas.json).

Se verificaron físicamente 583 cierres, 309 esperas y un veto. Se repitieron 82 análisis completos. Los cortes conservan el flujo comprimido. No prueban invariancia frente a una nueva codificación. En el CSV, la columna de emisión cuenta desde la retirada programada. La aplicación solo puede usar la retirada que estima. Más información en [revisión externa](Revision.md).
