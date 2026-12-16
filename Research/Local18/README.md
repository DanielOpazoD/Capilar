# Capilar · rendimiento local del lector de iPhone

En este Mac el análisis tardó **24,2 % menos** en un banco de 15 videos y **44,9 % menos** en el grupo de videos largos. La mejora se concentra donde se evitó decodificar dos veces la misma grabación. Se conserva la política de medición y se descartan dos cambios que habrían alterado las lecturas. Versión de investigación del 15 de diciembre de 2026.

## Velocidad y memoria

| Prueba | Antes | Después | Reducción |
|---|---:|---:|---:|
| Banco completo, 15 videos | 811 ms | 615 ms | 24,2 % |
| Tres ejemplos habituales | 202 ms | 201 ms | 0,7 % |
| Tres tomas largas, incluido giro | 1.059 ms | 583 ms | 44,9 % |
| Dos tomas con audio añadido | 1.138 ms | 627 ms | 44,9 % |
| Otros siete casos límite | 870 ms | 800 ms | 8,1 % |
| Pico de memoria del proceso | 283,3 MiB | 266,0 MiB | 6,1 % |

Se hicieron seis rondas por versión, con orden alternado y calentamiento. Se repitió el primer par completo porque el inicio coincidió con otra prueba. La tabla usa la mediana del tiempo medio por video en cada ronda, excluyendo la exportación del CSV. Los seis promedios de referencia estuvieron entre 809 y 816 ms y los optimizados entre 609 y 617 ms. El mayor aumento individual fue del 1,1 % en la ráfaga tardía. La diferencia en videos habituales es pequeña. El banco tiene varias versiones del mismo ejemplo y da mucho peso a las tomas largas.

## Qué consigue medir

Los 4.400 videos se dividen en 2.640 recuperaciones completas, 1.320 controles sin relleno y 440 grabaciones interrumpidas antes del T90. En el conjunto de recuperaciones completas, el programa devolvió 1.695 lecturas (64,2 %). Solo 240 fueron cifras (9,1 %). El lote general, que incluye recuperaciones rápidas y más variedad de iluminación, tuvo menor cobertura. El promedio global da mucho peso a las recuperaciones lentas.

| Grupo simulado | Completos | Cifras | Intervalos | Sin lectura | Cobertura total | Cifras en tolerancia |
|---|---:|---:|---:|---:|---:|---:|
| General, 0,5 a 10 s | 480 | 11 | 154 | 315 | 34,4 % | 8/11 |
| Lento, 5 a 10 s | 1.440 | 201 | 856 | 383 | 73,4 % | 174/201 |
| Lento con más ruido, movimiento y compresión | 720 | 28 | 445 | 247 | 65,7 % | 23/28 |
| **Total** | **2.640** | **240** | **1.455** | **945** | **64,2 %** | **205/240 (85,4 %)** |

El error absoluto medio de las cifras fue de 0,187 s. De los 1.455 intervalos mostrados, 1.432 contenían el objetivo. En los controles hubo **0 cifras falsas y 4 intervalos falsos de 1.320 (0,30 %)**. Entre los 440 cortes hubo 251 intervalos, 189 rechazos y ninguna cifra. Estos resultados describen esta simulación, sin establecer exactitud clínica ni superioridad frente al conteo humano.

### Dónde se pierde cobertura

| Operador y escena | Completos | Cifras | Intervalos | Cobertura total | Cifras en tolerancia |
|---|---:|---:|---:|---:|---:|
| Sin guante, un dedo objetivo | 660 | 75 | 368 | 67,1 % | 64/75 |
| Con guante, un dedo objetivo | 660 | 90 | 351 | 66,8 % | 75/90 |
| Sin guante, varios dedos | 660 | 38 | 381 | 63,5 % | 32/38 |
| Con guante, varios dedos | 660 | 37 | 355 | 59,4 % | 34/37 |

Con varios dedos la proporción de cifras bajó del 12,5 % al 5,7 %. El efecto también aparece sin guante. Los motivos más frecuentes entre los 945 casos sin lectura fueron desacuerdo entre mitades del pulpejo (196), posible destello local (172) y los tres canales cambiando juntos (150). Entre los intervalos hubo discrepancia entre cruce y ajuste en 1.104 y color repetido en 1.082. Ambos motivos pueden coexistir.

También hay sesgo de selección por forma de la curva. De las 240 cifras, 231 proceden de curvas simples. Las 480 recuperaciones de forma mixta solo dieron una cifra. El porcentaje de aciertos entre cifras emitidas no representa las maniobras rechazadas.

### Dos modificaciones que se mantienen fuera de la presentación principal

**Promoción de intervalos.** El selector congelado añadiría 62 cifras y pasaría de 240 a 302 (del 9,1 % al 11,4 % de los completos). Acertaría en 59 de las 62 y el error medio conjunto bajaría de 0,187 a 0,185 s. No sumaría cifras en controles ni en cortes. Sin embargo, tres promociones incumplían la tolerancia y el límite inferior exacto bilateral del 95 % fue 86,5 %, por debajo del 90 % exigido. Se conserva la comparación opcional.

Las tres promociones fallidas proceden de videos con imágenes retenidas por el simulador. Sin retención deliberada acertó 35/35, con 0,12 s acertó 10/11 y con 0,40 s acertó 14/16. En lenta_c/0328 habría mostrado 6,14 s frente a 5,78 s. La retención del simulador es una etiqueta oculta, por lo que aún se debe probar un detector de imágenes repetidas en videos independientes. No se eligió un umbral nuevo con estos datos.

**Veto de reflejos.** Los cuatro intervalos falsos tenían brillo fijo. Tres escenas eran de doble destello y una no presentaba palidez. Ninguna activó el modelo de luz. El control de zonas avisó en cuatro de cuatro zonas en tres casos y en tres de cuatro en el restante. El veto de cuatro zonas habría ocultado tres fallos, dejando uno. En dos lotes distintos fijados para estudiar el coste, se revisaron los 330 intervalos y se verificaron sus CSV. El veto habría eliminado 13 de 133 intervalos en completos de lenta_d y 3 de 149 en lenta_g. Los 16 contenían el objetivo. No había controles aceptados en esos dos lotes, de modo que no aportan prueba independiente de beneficio. Se mantiene la advertencia existente.

## Cómo se probó

El reloj sigue empezando con la primera retirada visible del operador. La cifra es el cruce observado al 90 % en el pulpejo. Se conservaron el ajuste, los modelos y los umbrales. No se abrió la reserva 2.1.5 para ajustar el algoritmo. La referencia es el motor de iPhone de b9945a2 ejecutado en macOS. El ensayo se hizo sin enviar videos a Fable ni instalar cambios en el teléfono.

La revisión de Fable 5.2 propuso separar la equivalencia del lector de la promoción de cifras, comprobar el uso de memoria y mantener un solo decodificador activo. Se fijaron los [criterios de decisión](Plan.md) antes de cruzar predicciones con etiquetas. Los videos proceden del simulador de Factores15 con semillas nuevas. Hay un lote general de 800 y nueve de 400 enriquecidos con recuperaciones de 5 a 10 s. Tres de estos últimos añaden ruido, movimiento y compresión. Los grupos no representan la frecuencia de esos tiempos en personas.

- La referencia de cada simulación es el T90 desde la primera retirada visible, corregido por la fase entre cuadros. Se exige que tanto el valor interno como su redondeo a centésimas estén dentro del mayor entre 0,15 s y el 5 % del objetivo.
- El error medio absoluto se calcula solo en las cifras. Para intervalos se cuenta si sus límites mostrados incluyen el objetivo. Un intervalo muy amplio puede cumplir esa condición y ser poco preciso.
- Cualquier lectura en un control sin relleno es un falso positivo. Los videos cortados antes del T90 se cuentan aparte, incluso si la aplicación da un intervalo.
- La comparación de métodos utiliza los mismos videos y la misma señal. El selector experimental solo propone convertir determinados intervalos en cifras si el cruce está entre 5 y 10 s. No se ha entrenado ni recalibrado en esta ronda.

## Verificación del lector

La conversión acelerada de BGRA a RGB se activa solo si cada centro de píxel corresponde a la tabla de muestreo original. Para videos largos, el primer cuadro se verifica a la resolución habitual. Se cierra ese lector antes de intentar la resolución que corresponde al número estimado de cuadros. La estimación solo dimensiona la imagen. El reloj usa las marcas reales y se exige el recuento exacto. Si la comprobación falla, el programa vuelve a la lectura anterior. Una estimación fallida tardía todavía puede costar tiempo adicional.

| Prueba sobre los mismos archivos | Referencia | Lectura optimizada |
|---|---:|---:|
| Videos comparados | 1.600 | 1.600 |
| Cifras en 960 recuperaciones completas | 83 | 83 |
| Cifras dentro de tolerancia | 72 | 72 |
| Intervalos en recuperaciones completas | 438 | 438 |
| Sin lectura en recuperaciones completas | 439 | 439 |
| Controles con cifra o intervalo | 1/480 | 1/480 |
| Cortes con cifra | 0/160 | 0/160 |

Los 1.600 registros coincidieron byte a byte, incluidas huellas SHA-256 de los CSV y motivos de rechazo. Los otros 2.800 videos se analizaron con el lector optimizado y sirven para evaluar las decisiones del selector. No son pares antes y después.

Los lotes se procesaron con la primera optimización de 773c776. Dos ajustes posteriores usan la duración de la pista de video cuando sobra audio y evitan el intento reducido si hay ráfagas de menos de 12 ms. La inspección de las 4.400 pistas confirmó que ninguno de esos dos cambios altera la estimación ni la elegibilidad en estos archivos. De 584 videos candidatos por tamaño se auditó uno de cada veinte. Los 30 usaron la caché reducida.

La versión final de f4105d2 se contrastó con la referencia en 22 archivos adicionales, incluidos un original privado, seis variantes H.264 y HEVC y once casos límite. Se conservaron todos los resultados y huellas. La prueba incluye tiempos variables, 120 y 240 fps, rotación, negro inicial, desfase, audio prolongado, el límite de 900 y 901 cuadros y una ráfaga tardía. Pasaron además los cinco controles RGB, los cinco MP4 y las pruebas de canales, relleno de fila, escala y espejo. La compilación Release para iOS se hizo sin firma. Quedan avisos de Xcode sobre APIs síncronas de AVFoundation. Estos ensayos no miden la velocidad ni la fidelidad del decodificador de un iPhone físico.

[Protocolo para reproducir](Reproducir.md) · [Métricas por grupo](resultados.json) · [Tiempos de cada ronda](tiempos.json)
