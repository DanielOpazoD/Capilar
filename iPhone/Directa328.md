# Directa 328 · ¿Qué cambios de color sobreviven al guardar la toma?

El laboratorio compara dos lecturas de una misma toma. La primera usa la salida BGRA que entrega la cámara al programa antes de escribir el video. La segunda lee el MOV H.264 recién guardado. La primera ya incluye el procesamiento óptico y digital del teléfono. La diferencia incluye las conversiones de color, la codificación y la decodificación. Por sí sola no permite atribuir un cambio a la circulación, ni calcular el T90. La lectura habitual de Capilar sigue por separado.

## Hacer la prueba en el iPhone

1. Con autorización, abre **Prueba de cámara · Laboratorio** y confirma **Directa 328**. Mantén el teléfono vertical y estable. Evita caras e identificadores. Para revisar primero el funcionamiento puedes usar un objeto mate con textura.
2. Centra la yema descubierta de modo que cubra los 13 puntos celestes. Las marcas ayudan a encuadrar antes de grabar. Usa luz difusa, comprueba el foco y revisa los avisos de la cámara.
3. Pulsa **Comparar captura directa** y espera a ver **Grabando**. Deja la yema descubierta durante 1 a 2 segundos. La primera imagen aporta la textura de referencia.
4. Aplica la presión del protocolo y retira el dedo sin arrastrar la yema. Deja al menos 10 segundos más de grabación o 15 si a los 5 el color sigue cambiando. La toma completa admite hasta 40 segundos.
5. Detén la toma y consulta primero **Calidad de la comparación**. Es esperable que el dedo que comprime impida el seguimiento durante el contacto. Si se perdió toda la textura, repite con el pulpejo visible al inicio y mejor foco. Si hay recorte, revisa los reflejos y reduce la luz directa.
6. Si tienes autorización, **Guardar resumen 328…** permite elegir **En mi iPhone**. Este modo no ofrece exportar la película ni las señales. El archivo JSON contiene los agregados de la toma y de las 13 zonas, sin fotogramas, marcas horarias individuales, fecha ni identificadores. Trátalo como información sensible. La película temporal se libera al terminar el procesamiento. El inicio de la app limpia posibles restos de una interrupción.

## Interpretar los recuentos

La zona 7 es la central. La numeración va de arriba hacia abajo y de izquierda a derecha, en filas de 1, 3, 5, 3 y 1 zonas. Cada una mide 27 × 27 píxeles y los centros están separados por pasos de 54 píxeles en la imagen vertical de 1080 × 1920. El error por canal es la media de las diferencias absolutas entre las dos lecturas, en niveles de 0 a 255.

En cada zona, se compara cuánto cambia el rojo menos el verde a lo largo de 250 ms y de 1 s. Por ejemplo, un cambio de +2 niveles en cámara que queda en +1 tras guardar se cuenta como atenuado. Las ventanas se superponen. El total se refiere a ventanas por zona, no a pacientes, eventos de relleno ni observaciones independientes. Se cuenta toda la toma utilizable sin localizar la retirada.

| Campo del resumen `capilar-direct-328` | Qué representa |
|---|---|
| `comparable`, `meanAbsoluteError` | Número de ventanas utilizables y error absoluto medio del cambio entre las dos lecturas. La media se omite si no hay datos. |
| `informative` | Cambios directos de magnitud igual o superior a 0,5 niveles. |
| `attenuated` | Entre los anteriores, queda como máximo un 75 % del cambio en la dirección inicial. Incluye inversiones. |
| `erased`, `inverted` | Queda como máximo un 10 % de la magnitud o cambia de signo, respectivamente. Pueden coincidir. |
| `weak`, `weakErased`, `weakInverted` | Recuentos separados para cambios desde 0,1 hasta menos de 0,5 niveles. Pueden ser ruido. |
| `pairs`, `dropped`, `skipped`, `gaps` | Pares registrados, descartes de cámara, omisiones al escribir y saltos de más de 50 ms. Un salto también puede reflejar un descarte. |
| `lost`, `unstable`, `clipped` | Cuadros sin seguimiento o con ajustes inestables y recortes por zona. Se excluyen los tramos afectados. |

## Cómo se controla la comparación

- Se busca en el canal verde la textura de cinco regiones del primer cuadro. Se exige contraste suficiente, una correlación normalizada de al menos 0,65 en tres regiones y una puntuación media de al menos 0,65. La búsqueda usa pasos de 4 píxeles hasta ±64 por eje. Se descartan los máximos en el límite y los que tienen un segundo candidato a 24 píxeles o más con diferencia de puntuación inferior a 0,04.
- El desplazamiento se estima solo en la entrada y se aplica a ambas lecturas. Es una traslación común. No garantiza identidad anatómica, ni corrige giros o deformaciones. Una oclusión parcial puede pasar inadvertida.
- Se exige igual número de cuadros, orden creciente y desfase de presentación de hasta 4 ms por par. Cada ventana admite ±25 ms en ambas lecturas. No se conectan ventanas a través de un salto mayor de 50 ms, pérdida de seguimiento, inestabilidad o recorte de esa zona.
- Se leen los ajustes del dispositivo al recibir la imagen. Son una aproximación y pueden diferir de los ajustes efectivos del sensor en ese instante. Se exige bloqueo confirmado. Respecto al primer bloqueo válido, se excluyen variaciones superiores al 2 % de exposición, ISO o ganancias de blanco, y superiores a 0,01 en posición de lente. El recorte afecta a la zona cuando al menos el 5 % de sus píxeles tiene rojo o verde ≤1 o ≥254 en cualquiera de las dos lecturas.
- **Comparación parcial** indica pérdidas, interrupciones, recortes o falta de cambios de al menos 0,5 niveles en alguna duración. Un informe sin avisos tampoco valida la medición fisiológica. Los umbrales son controles experimentales de adquisición.

## Repetir los controles

Desde la raíz, ejecuta `bash iPhone/directa328.sh` en un Mac con Apple Silicon. El ensayo incluye plantillas ambiguas, una oclusión, traslación conocida, variaciones de cámara, discontinuidades de tiempo y una escritura y lectura de MOV sintético a 1080p. Con `bash iPhone/directa328.sh --completa` se amplía la secuencia a 1200 cuadros y se comprueba el límite de 40 segundos. El ensayo espera a que el codificador esté disponible. No mide la capacidad de grabar en vivo. `bash iPhone/prueba-mac.sh` verifica aparte los ejemplos del motor habitual.

Resultados observados en el Mac con video sintético vertical a 30 cuadros por segundo. Las dos secuencias comparten el inicio y usan la misma textura. La larga repite el patrón de color y desplazamiento. Los errores pueden variar según el codificador y el sistema.

| Ensayo | Pares de cuadros | Desfase máximo | Cuadros sin seguimiento | Ventanas de 1 s | Error absoluto medio en el cambio de R−G |
|---|---:|---:|---:|---:|---:|
| Corto | 58/58 | 0 µs | 1 | 234 | 0,693 niveles |
| Completo | 1200/1200 | 0 µs | 1 | 15 080 | 0,627 niveles |

En ambos casos se simuló una oclusión de un cuadro. El resto de los cuadros sin suficientes antecedentes para completar la ventana de un segundo también queda fuera de esa comparación.

En un teléfono físico quedan por comprobar la estabilidad de los bloqueos, el rendimiento sostenido durante 40 segundos, los descartes y la recuperación del seguimiento después de la presión, con y sin guante. Ninguna de las pruebas sintéticas cuantifica precisión clínica ni falsos positivos en personas.
