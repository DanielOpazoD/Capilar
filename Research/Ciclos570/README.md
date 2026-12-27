# Capilar 570–574 · ¿Qué aporta el giro del iPhone?

[Abrir el visor de cuatro pares](Capilar574.html) · [Guía de captura](../../iPhone/Directa570.md) · [14.104 decisiones](Decisiones574.csv) · [Recuentos y errores](Resultados574.json)

**Decisión.** La compilación 574 incorpora la captura de investigación en el iPhone. El lector automático habitual conserva el algoritmo anterior. En las series numéricas nuevas, 574 acertó 54 de 1.024 recuperaciones sin emitir cifras en 6.144 controles. En la réplica con cuadros de 1080p, dos cambios de luz recibieron cifras. Aparecieron otros tres en una prueba adicional con la luz continua encendida. Falló el criterio de promoción. Ninguna de estas cifras es una validación clínica.

## Qué se midió

La referencia de las simulaciones es el primer cruce del 90 % de la recuperación programada desde el comienzo de la retirada, con 8 s de observación. El pulpejo y el instante de retirada se conocen por construcción. Se compara con el [experimento de referencia óptica 568](../Ciclos564/anillo568.py) en el mismo archivo. La lectura de videos comunes con inicio automático queda fuera de esta comparación.

- Una cifra es útil si su error absoluto es **menor que 0,5 s**. La cobertura útil incluye todas las llegadas en el denominador, también las rechazadas. El error medio absoluto se calcula solo entre las llegadas con cifra y puede mejorar al rechazar casos difíciles.
- Una cifra en una detención o en ausencia de recuperación es un falso positivo. Si iba a cruzar después de 8 s, se cuenta como anticipación. Una abstención no significa que el relleno supere los 8 s.
- La salida del laboratorio es un candidato experimental. El campo T90 queda vacío en el lector de investigación. La comparación con el reposo sirve para investigar la señal. La definición del resultado habitual del iPhone no se ha modificado.
- Los datos de entrenamiento, calibración y prueba son simulados. No se utilizó la reserva 2.1.5 ni se enviaron grabaciones personales a Google Cloud.

## Las cinco intervenciones

| Ciclo | Cambio comprobable |
|---|---|
| 570 | [Captura directa](../../iPhone/App/Recording.swift) con 13 parches centrales y 8 testigos. Se asocia cada cuadro a una muestra de giroscopio. Se registran además textura, cambios relativos de los ajustes y una referencia opcional con luz continua. |
| 571 | [Pares de control](banco571.py) con las mismas condiciones y distintas causas. En algunos pares el color es idéntico y solo varía la textura o el giro. |
| 572 | [Red temporal](train572.py) con dos escalas de convolución, memoria GRU y predicción de trayectoria, cruce, tiempo y error. Cuatro réplicas para cada uno de cuatro grupos de entradas. |
| 573 | [Modelo de iluminación](observacion570.py) ajustado en reposo y [confirmación óptica del cruce](criterio573.py). Se contrasta la predicción con el último cruce sostenido del color corregido. |
| 574 | [Comprobación por zonas y canales](criterio574.py), exigencia de que el giro mejore la predicción de luz en reposo y [réplica con otras semillas](replica574.py). |

El análisis incorpora la sugerencia de Fable 5.2 Max de contrastar tiempo, posición y color, y de ensayar una fuente controlada. **El giro es una medición independiente de los píxeles.** El verde, la relación rojo/verde y la textura proceden de las mismas imágenes. La red no recibe la etiqueta de la maniobra, el perfil, el nombre del archivo ni el tiempo de referencia. El nivel de luz y los ajustes verifican la calidad de captura. No se entrenó una red con señales de teléfonos de pacientes.

El algoritmo usa 20 muestras durante el reposo inicial y 81 entre 0 y 8 s. Descuenta el plano de los testigos en cada zona. Con las primeras 14 muestras estima la relación entre giro y color y comprueba su predicción en las seis siguientes. El ajuste final usa las 20. El giroscopio se integra también durante la compresión. Un giro insuficiente, datos ausentes o una relación que no se reproduce impiden sostener la corrección.

## Primera prueba de 573

[Plan previo](Plan.md) y [huellas de código y predicciones](Sello573.json). Se separaron 12.288 series de entrenamiento, 1.536 para seleccionar pesos y 3.072 para calibrar los criterios. Se eligió la estimación de tiempo de la red y se usó la óptica para exigir confirmación. Mezclar ambos tiempos bajó el error medio de calibración pero creó una cifra a más de medio segundo.

| Prueba | Aciertos 568 → 573 | Cifras de 573 en llegadas | Falsos 568 → 573 | Anticipaciones 568 → 573 |
|---|---:|---:|---:|---:|
| Señales habituales | 11 → 82 de 384 | 84 | 46 → 0 de 2.304 | 0 → 0 de 384 |
| Cambio de luz, curva y ruido | 7 → 27 de 256 | 29 | 53 → 1 de 1.536 | 4 → 0 de 256 |
| Cuadros Swift de 1080p | 0 → 0 de 48 | 2 | 0 → 2 de 128 | 0 → 0 de 16 |

El único falso de la segunda fila ya existía en 568. En la tercera fila los dos falsos eran nuevos. Las dos cifras sobre recuperaciones auténticas de ese banco también se desviaron más del margen. Estos resultados sirvieron para diseñar 574 y ya no son examen independiente de esa regla.

### ¿Qué señal aporta información?

En 384 familias del primer banco se comparó si el modelo asignaba mayor puntuación a la recuperación que a su control. Esta prueba de orden relativo no equivale a publicar una cifra. El error forzado obliga al reloj a estimar en todas las llegadas, incluso si el sistema habría rechazado la toma.

| Observaciones | Error forzado | Supera al control de giro | Supera al control de luz aditiva |
|---|---:|---:|---:|
| Solo centro | 0,551 s | 0/384 | 0/384 |
| Centro y testigos | 0,470 s | 0/384 | 0/384 |
| También textura | 0,505 s | 0/384 | 384/384 |
| También giro | 0,231 s | 360/384 | 384/384 |
| Red completa con giro ajeno | 0,777 s | 0/384 | 384/384 |

La falta de diferencia en las primeras filas es un empate construido. El modelo solo puede separarlas al recibir la variable que cambia. Al intercambiar el registro de movimiento completo entre familias y recalcular el ajuste, 573 conservó cuatro aciertos y emitió cuatro falsos. Al quitarle la textura obtuvo 58 aciertos y 116 falsos. El simulador presupone una relación fuerte entre ángulo e iluminación y un efecto de la luz aditiva en el contraste de textura. La cámara real puede incumplir ambas suposiciones.

## Réplica de 574

[Segundo protocolo](Protocolo574.md) · [Cierre de la réplica](Sello574.json). En estas dos series numéricas se usaron 1.024 familias nuevas. Cada una contiene una llegada, seis controles y una pendiente. En los dos bancos se interpoló de 10 a 30 Hz exclusivamente para la interfaz antigua de 568, sin añadir información observada. Los ensayos nativos pasan por el lector Swift a 30 Hz.

| Resultado en las dos series numéricas | 568 | 573 | 574 |
|---|---:|---:|---:|
| Cifras en 1.024 llegadas | 36 | 155 | 54 |
| Aciertos a menos de 0,5 s | 23 (2,25 %) | 153 (14,94 %) | 54 (5,27 %) |
| Error absoluto medio entre cifras | 0,511 s | 0,156 s | 0,142 s |
| Errores de al menos 0,5 s | 13 | 2 | 0 |
| Aciertos en 640 llegadas de 6 a 8 s | 10 | 40 | 14 |
| Falsos en 6.144 controles | 126 | 1 | 0 |
| Anticipaciones en 1.024 pendientes | 7 | 0 | 0 |

La ganancia neta de 31 aciertos oculta un cambio completo de casos. Se perdieron los 23 aciertos de 568 y se ganaron 54 distintos. La media de error se calcula en grupos diferentes. Frente a 573, la exigencia de corroboración perdió 99 aciertos para retirar un falso y dos errores temporales. Estos resultados no demuestran superioridad general de 574.

En la primera mitad se pasó de 14 a 34 aciertos de 512 y en la de luz alterada, de 9 a 20 de 512. Las diferencias fueron de +3,91 y +2,15 puntos porcentuales. Los intervalos descriptivos al 95 % al remuestrear familias 4.000 veces fueron [+1,37, +6,45] y [+0,20, +4,30] puntos. Los controles emparentados no son observaciones clínicas independientes.

**La zona de 7,5 a 8 s sigue sin resolverse.** En 256 llegadas de esa duración hubo cero cifras de 574. La llegada más tardía que aceptó fue de 6,91 s. Las comprobaciones finales necesitan observación tras el cruce y por diseño no confirman un cruce en el último instante. La pérdida empezó antes de ese límite. En las 1.024 llegadas, 366 se detuvieron primero por incertidumbre óptica en reposo, 256 por el criterio neuronal, 133 por poca variación angular y 54 por falta de giro sincronizado. Son primeros motivos de rechazo, no causas exclusivas. No se recomienda mover el teléfono para satisfacer el criterio.

## Transferencia al capturador

Las escenas de [1080p generadas en Swift](BancoNativo574.swift) se procesaron en el Mac con el código de extracción que utiliza la app. Tienen textura sintética, desplazamiento y oclusión. La retirada es instantánea. El color cambia en regiones programadas. No reproducen la anatomía completa, el procesado real de cada lente ni la incertidumbre de una retirada progresiva. Una reaparición detectada no acredita el momento en que empezó a moverse el operador.

| Prueba para 574 | Aciertos | De 6 a 8 s | Falsos nuevos frente a 568 | Anticipaciones |
|---|---:|---:|---:|---:|
| Réplica de 12 perfiles, luz ambiente | 1/36 | 0/18 | 2/96 | 0/12 |
| Mismos perfiles, luz continua | 4/36 | 0/18 | 0/96 | 0/12 |
| [Reto adicional](Diferencial.md) de 24 perfiles con luz y copia compensada | 3/72 | 0/36 | 3/216 | 0/24 |

Los cinco aciertos de la réplica proceden de solo dos perfiles. Los tres del reto adicional proceden de uno. En la réplica faltó color o textura en 60 tomas y en otras 12 falló la comparación de luz. En el reto falló en 78. Se mantuvieron en el denominador. En la primera ejecución de este último banco, el exportador rechazó una serie sin ninguna referencia válida. Se ajustó únicamente el programa de pruebas para conservar esos rechazos en la auditoría. La app conserva su protección.

En el [visor](Capilar574.html) el primer par tiene color idéntico y giros distintos. El lector acierta el relleno de 6,65 s y rechaza el control. El segundo par reproduce exactamente las 60 variables en los 81 instantes aun con la lámpara. En ambos entrega 1,71 s. El simulador programó un T90 de 1,72 s en un caso y ningún cruce en el otro. Es un contraejemplo de identificación, no una estimación de su frecuencia real.

### ¿Serviría cambiar la intensidad durante la recuperación?

En [otra simulación matemática](diferencial574.py) se comparó la respuesta a un incremento de luz al segundo de soltar con la respuesta en reposo. Bajo condiciones estables reconoció 3.253 de 4.096 recuperaciones y confundió 50 de 4.096 imitaciones aditivas. Al introducir deriva y ruido, reconoció 1.270 y confundió 632. Si la sombra modula ambas fuentes exactamente como el tejido, se repite la decisión de la recuperación. [Recuentos](Diferencial574.json). Este ejercicio no mide T90 y no se programó ese cambio de luz durante la medición en la app.

## Qué haría a continuación

Primero contrastaría el beneficio de la corrección angular en reposo en señales directas reales. Después separaría dos clases de tomas. Para una cámara casi inmóvil probaría una vía de referencia estática que no necesite giro para calibrarse. Para una cámara móvil exigiría que la corrección se reproduzca en una parte no usada para ajustarla. Las dos vías necesitan controles de sombra local, referencias independientes del inicio y evaluación por persona. Mantendría la abstención ante una iluminación local indistinguible.

## Auditoría y reproducción

- [Recibo de entrenamiento](nube/Nube.json) en dos regiones de Google Cloud con cuatro L4 simultáneas, 16 redes y 64.000 pasos de optimización. Las 8.192.000 presentaciones reutilizan ejemplos. El cálculo estimado de esta ronda, incluida la espera, es de 0,2365 USD según el registro de duración y las [tarifas de Cloud Run](https://cloud.google.com/run/pricing). La facturación real puede diferir. [Restauración verificada](nube/Restauracion.json) de los 37 servicios y 4 asociaciones iniciales de cuentas de servicio, sin recursos temporales de la prueba.
- [Evaluador](evaluar574.py), [pruebas](pruebas574.py), [huellas de los bancos](Recibos574.json) y [archivo por decisión](Decisiones574.csv). Los campos de 574 sobre los tres primeros conjuntos son retrospectivos. Para los resultados prospectivos se usa la columna criterioPrincipal.
- Se comprobó compilación para dispositivo y del destino de pruebas de simulador. Sin runtime de simulación iOS instalado, las pruebas de cuadros se ejecutaron en el Mac. Hubo cero discrepancias en cinco secuencias RGB y cinco MP4 del lector habitual. No se capturó una maniobra humana con esta versión.

Para reproducir los bancos sin iniciar servicios de nube, usar una copia limpia, Mac con Apple Silicon, Xcode y Python con NumPy y PyTorch. El entorno de referencia usó Xcode 27.3, Python 3.12.16, NumPy 2.5.5 y PyTorch 2.15.0. Las huellas son estrictas, por lo que otras versiones o plataformas pueden producir diferencias numéricas. Se incluyen los pesos y los recibos. El entorno local se puede indicar en la variable CAPILAR_PYTHON.

```bash
cd Research/Ciclos570
CAPILAR_PYTHON=python3 bash reproducir574.sh
```

Para comprobar una exportación local, usar el instante de retirada anotado externamente en microsegundos relativos a la fase de medición. Sustituir los 4.000.000 µs del ejemplo por la anotación real. Si se desconoce la retirada, la primera orden solo calcula la calidad y busca la reaparición.

```bash
cd Research/Ciclos570
export CAPILAR_PYTHON=python3
source entorno.sh
"$P" -B directa573.py --archivo /ruta/Senal-Capilar-570.json
"$P" -B criterio574.py /ruta/Senal-Capilar-570.json --retirada-us 4000000
```
