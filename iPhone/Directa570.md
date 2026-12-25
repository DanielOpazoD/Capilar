# Captura directa 570 en la compilación 574

Esta prueba del laboratorio comprueba qué parte del cambio de color se puede atribuir a la iluminación. Permite guardar la señal del teléfono. El modelo nuevo se evalúa aparte en el Mac. El T90 de la lectura habitual de Capilar sigue sin cambios.

## Obtener una toma de investigación

1. Con consentimiento, abre **Prueba de cámara · Laboratorio** y selecciona **Directa 570 · sin video**. Mantén el iPhone vertical y apoyado. El mismo pulpejo debe ocupar los 13 puntos centrales. Intenta que los 8 testigos permanezcan en la piel de alrededor sin quedar presionados.
2. Deja activado **Giro del teléfono** si deseas registrar el giroscopio. **Luz continua de prueba** está apagada de inicio. Al activarla, la cámara observa primero la yema descubierta, enciende la luz una vez y espera a que se estabilice antes de iniciar la serie. Si falla, repite sin esa opción.
3. Pulsa **Capturar señal sin video**. Espera a ver **Midiendo color** y deja el pulpejo descubierto dos segundos más. Aplica la compresión del protocolo de estudio. Retira el dedo en una sola maniobra, sin rozar el pulpejo. Mantén el encuadre al menos 10 s tras la retirada, o 15 s si a los 5 s el color aún no ha vuelto. El límite total es de 40 s. El laboratorio analiza como máximo 8 s desde la retirada.
4. Pulsa **Detener y revisar señal**. Comprueba las referencias válidas, los cuadros con giro sincronizado y, si usaste luz, cuántas zonas se pudieron comparar. Una referencia periférica puede estar comprimida. Una coincidencia temporal tampoco garantiza que se haya seguido el mismo tejido.
5. **Guardar señal 570…** exporta un JSON. Elige **En mi iPhone** si quieres conservarlo localmente. El archivo contiene señales sensibles de color y movimiento. No lo subas al repositorio público. La prueba no guarda película.

Si puedes hacer dos tomas comparables, una con luz ambiente y otra con luz continua, servirán para comprobar la calidad de las referencias en reposo. Son dos maniobras diferentes. La segunda no da el tiempo verdadero de la primera.

## Archivo y límites

Se mantiene el [formato 564](Directa564.md) y se agrega el objeto opcional `auxiliary570`. Las 21 regiones usan las mismas coordenadas y el mismo registro que el color. Solo se guarda la serie posterior a la calibración de luz.

| Dato | Qué representa |
|---|---|
| `samples[].spin.xyz` | Velocidad angular del teléfono en radianes por segundo en tres ejes. El lector integra dos ejes a ángulos pequeños. No observa el giro del dedo por separado. |
| `spin.offsetUS` | Diferencia firmada entre la muestra de movimiento y el cuadro en microsegundos. Fuera de ±20 ms se omite la muestra. |
| `settings` | Diferencias respecto del primer ajuste válido en tiempo de exposición, ISO, ganancias roja, verde y azul en log₂ y posición de lente por diferencia. |
| `ev`, `torch` | Desviación de exposición y nivel de luz leídos cuando llega el cuadro. Son telemetría auxiliar. No equivalen a una medición de irradiancia local en ese instante. |
| `texture` | Cambio del logaritmo del coeficiente de variación del verde multiplicado por 22 en cada parche de 27 × 27. Se omite cuando se pierde el seguimiento o la señal. |
| `ambientRatio` | Cociente de las medianas del verde antes y después de encender la luz en cada zona. Es una comprobación tras el procesado de cámara, sin calibración radiométrica. |

El giroscopio se solicita a 100 Hz. Se elige la muestra disponible más próxima al tiempo del cuadro y se registra el desfase. El archivo no contiene la serie de 100 Hz completa. La prueba conserva el patrón espacial y reinicia el reloj al cambiar de luz. Al detener o interrumpir, libera los sensores y apaga la luz que activó.

[Core Motion](https://developer.apple.com/documentation/coremotion/cmlogitem/timestamp) proporciona la marca temporal del movimiento. El reloj de la sesión se obtiene con [AVCaptureSession](https://developer.apple.com/documentation/avfoundation/avcapturesession/synchronizationclock). La comparación con un reloj de referencia físico aún no se ha realizado.

[Resultados, método y verificación local](../Research/Ciclos570/README.md)
