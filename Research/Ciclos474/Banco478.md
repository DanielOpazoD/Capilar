# Capilar 478 · Prueba pareada de rellenos prolongados

[Auditoría del diseño](Auditoria478.json) · [Comparación por parejas](Colisiones478.json) · [Generador](banco478.py)

La pregunta es si el lector distingue una recuperación que alcanza el 90 % a los 8 segundos o después de una detención inmediatamente anterior al 90 %. El banco aumenta la proporción de recuperaciones tardías y acerca la observación al límite de 10 segundos. La verdad de referencia es la curva programada del tejido en el simulador. Estos resultados describen las imágenes sintéticas generadas y requieren contraste con capturas reales.

## Diseño y separación de manos

| Partición | Semillas | Manos | 2 a <6 s | 6 a <7 s | 7 a <8 s | 8 a 8,5 s | >8,5 a 9,5 s | Controles antes de codificar | Archivos |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Desarrollo | 31032001–31032016 | 16 | 2 | 2 | 4 | 4 | 4 | 32 | 144 |
| Examen | 31033001–31033024 | 24 | 3 | 3 | 6 | 6 | 6 | 48 | 216 |
| Réplica | 31034001–31034024 | 24 | 3 | 3 | 6 | 6 | 6 | 48 | 216 |

Cada mano se genera tres veces con la misma escena inicial. Se simula una recuperación completa hasta el T90, una detención al 89 o al 89,5 % y una escena sin blanqueamiento del objetivo. Cada secuencia se codifica en tres formatos a 30 cuadros por segundo. La unidad de independencia es la mano. En examen y réplica hay 48 manos, con 72 archivos de recuperaciones prolongadas, 72 anteriores a los 8 segundos y 288 controles. Los subgrupos de tiempo tienen límites definidos en cuadros enteros desde la retirada. Los ocho estratos cubren 60–179, 180–209, 210–224, 225–239, 240–247, 248–255, 256–269 y 270–285 cuadros. Cada uno tiene seis manos de prueba. Los 24 T90 prolongados realizados abarcan de 8,033 a 9,467 s. Las 16 manos de desarrollo incluyen también un cruce exactamente a los 8 s.

La aleatorización es reproducible. Se equilibran por parejas en bloques de ocho manos los tipos de curva (Hill o biexponencial), la iluminación (estable o en descenso), el contraste (1,1 o 2,65) y el movimiento de cámara (arm90 0 o 2). Cada bloque incluye seis manos con traslación adicional de cámara y seis con un cambio independiente de color en otro dedo. Los factores de traslación y vecino se construyen a partir de esas columnas y pueden estar correlacionados. Se conservan los cambios del vecino también en los controles. Las escenas no abarcan reflejos especulares intensos. La prueba comprueba si el lector puede manejar estos escenarios concretos, sin aislar todos los efectos causales.

| Dificultad | Manos de prueba | Solo T90 ≥8 s |
|---|---:|---:|
| Guante del operador | 22/48 | 12/24 |
| Cambio de color en dedo vecino | 36/48 | 17/24 |
| Traslación adicional | 36/48 | 18/24 |
| Guante y vecino | 18/48 | 9/24 |
| Guante, vecino y traslación | 14/48 | 8/24 |
| Tres dedos visibles en la escena | 13/48 | 7/24 |

Los índices 0, 1 y 2 del objetivo aparecen en 27, 17 y 4 manos, respectivamente. El escaso número de manos con índice 2 limita la comparación por posición. Se verificó la separación de semillas, claves de película, parejas y huellas de datos de entrada frente a los metadatos de 460, 466 y 472, incluidas sus ampliaciones. Cada referencia temporal coincide con su objetivo de generación. Los controles interrumpidos siguen la curva original hasta su tope con tolerancia de 10⁻⁹.

## Sensibilidad al criterio de final

Para cada nivel de 60 a 95 % en incrementos de 0,5 puntos porcentuales se identifica el primer cuadro que alcanza el nivel de recuperación ponderada en 13 zonas. Hay 301 muestras desde la retirada incluida hasta 10 s. En la ausencia de blanqueamiento la fracción de recuperación es indefinida.

| Nivel | Cruces observados en las 24 prolongadas | Cruces ≥8 s entre esas 24 | Diferencia media con T90 cuando hay cruce | Detenciones con cruce de ese nivel entre las 48 manos |
|---|---:|---:|---:|---:|
| 85 % | 24 | 0 | −1,822 s | 48 |
| 88,5 % | 24 | 11 | −0,640 s | 48 |
| 89 % | 24 | 16 | −0,438 s | 48 |
| 89,5 % | 24 | 19 | −0,213 s | 24 |
| 90 % | 24 | 24 | 0 s | 0 |
| 90,5 % | 24 | 24 | +0,267 s | 0 |
| 91 % | 22 | 22 | +0,520 s | 0 |
| 92,5 % | 13 | 13 | +1,336 s | 0 |
| 95 % | 0 | 0 | Sin cruce | 0 |

Una regla que exigiera confirmar el 95 % dentro de la ventana dejaría sin confirmar a las 24 recuperaciones prolongadas aun con acceso perfecto a la verdad programada. Cambiar el corte a 88,5 % reclasificaría 13 de las 24 prolongadas como anteriores a 8 s y haría que todas las detenciones pasaran a tener cruce. El banco conserva el T90 como referencia. Los tiempos censurados se mantienen ausentes.

## Compresión y observabilidad

Cada terna recibe los mismos cuadros RGB. La verificación de identidad de las entradas y de la decodificación sin pérdida abarcó 92.022 cuadros de las 192 secuencias RGB. Los otros formatos usan H.264 YUV 4:2:0 con CRF 18 y 28. Comparar RGB con estos formatos incluye el efecto del submuestreo y de la transformación de color. Se comparan cuadro a cuadro los píxeles BGR decodificados en cada pareja completa y detenida de examen y réplica, desde el primer cuadro hasta la primera diferencia o el final del video. En Colisiones478.json, firstFrame cuenta desde la retirada y vale null si no se observa una diferencia en toda la secuencia. El campo sameFile compara las huellas del MP4 completo. El momento en que divergen las curvas del tejido se indica en tissueFirst. Una diferencia mínima entre píxeles puede ser ruido del códec y por sí sola no acredita que el T90 sea medible.

| Formato y estrato | Parejas | Iguales hasta T90 | Iguales hasta T90 + 0,5 s | MP4 idénticos |
|---|---:|---:|---:|---:|
| RGB sin pérdida | 48 | 0 | 0 | 0 |
| CRF 18 | 48 | 0 | 0 | 0 |
| CRF 28 | 48 | 16 | 3 | 2 |
| CRF 28, antes de 8 s | 24 | 8 | 1 | 0 |
| CRF 28, a partir de 8 s | 24 | 8 | 2 | 2 |
| CRF 28, solo 8 a 8,5 s | 12 | 3 | 0 | 0 |
| CRF 28, solo >8,5 s | 12 | 5 | 2 | 2 |

En las 144 parejas no apareció ninguna diferencia anterior a la divergencia programada del tejido. En seis de las ocho parejas prolongadas con CRF 28 aún idénticas al T90 apareció información nueva en el medio segundo siguiente. En las dos restantes los archivos completos eran idénticos pese a proceder de secuencias RGB distintas. La mano 31033008 emparejaba una recuperación de 9,467 s con una detención al 89,5 %. La mano 31033016 emparejaba una de 8,800 s con una detención al 89 %. En ambas escenas el vecino cambia de color. Un lector determinista con acceso exclusivo al MP4 ha de dar la misma respuesta a cada copia de tales parejas. Con cero FP en sus controles, como máximo puede identificar 22 de 24 prolongados con CRF 28 en este banco. Se mantienen las dos parejas y sus etiquetas en el recuento. La tercera pareja aún idéntica tras medio segundo, 31034007, se diferenció a los 30 cuadros tras un T90 de 6,833 s.

Se repite un patrón exploratorio del [banco anterior](../Ciclos468/Banco472.md). En CRF 28 seguían idénticas al T90 14/24 parejas con arm90 0 y 2/24 con arm90 2. La diferencia podría deberse a cómo el códec cuantiza regiones en movimiento. El contraste, la traslación y otros factores del diseño pueden influir. Harían falta parejas de la misma mano con esos movimientos activados y desactivados para atribuir el cambio a la cámara. Estos datos no justifican mover el teléfono durante una captura.

## Trazabilidad

La extracción óptica de entrada rechazó 12 de las 432 tomas de examen y réplica. Nueve tomas de la mano 31033005 carecían de reposo visible y tres de la 31033012 tenían una retirada discordante con CRF 28. Se cuentan como abstenciones técnicas. Las restantes 420 tomas incluyen los dos pares de archivos duplicados. Las funciones profiles e inputs de banco478 exponen matrices individuales para inferencia. Las curvas programadas, posiciones reales, hermanos de la misma escena e identificadores se reservan para evaluar. Los resultados de los motores se informan por separado.

Desde Research/Ciclos474, con la cadena histórica de modelos, los metadatos anteriores, FFmpeg y los entornos locales disponibles, se puede regenerar el banco con las siguientes órdenes.

```bash
source ./entorno.sh
CAP_RENDER=9 bash simular478.sh render
CAP_CPU=8 CAP_COLOR=2 bash simular478.sh capture
bash simular478.sh profiles
"$P" -B auditar478.py
"$P" -B colisiones478.py
"$P" -B -m unittest pruebasBanco478
```

En la ejecución original se solaparon fases por partición y se adelantó la extracción de fotos de réplica con la misma función. Las cachés están en build/ciclos474/banco. Debe utilizarse una caché nueva si se cambia el generador. Las versiones de codificador y decodificador pueden modificar las huellas y el número de coincidencias.
