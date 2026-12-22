# Captura 246 · Margen del canal rojo

La app de iPhone ya fijaba el foco, la exposición, el balance de blancos, la frecuencia y la captura SDR. La nueva opción **Proteger el rojo al grabar** actúa una sola vez, antes de fijarlos. Parte desactivada y queda excluida de la prueba de disco en pantalla. Puede usarse en captura normal y en la comparación pareada de investigación. Nunca se modifica el video personal original.

## Qué observa

En el círculo de encuadre se muestrean cinco vistas previas BGRA con un intervalo mínimo de 0,16 s. Se exige alerta de rojo en cuatro y también en la última, sin destello blanco, con verde medio ≥85, menos del 10 % de puntos oscuros y rango de medias inferior a 14 niveles por canal. El umbral de alerta anterior exige al menos un 10 % de píxeles con rojo ≥250. El círculo no segmenta automáticamente la piel.

Si la cámara sigue estable en exposición continua, la compensación de partida es ≥−0,05 EV y se cumplen estas condiciones, se solicitan −0,33 EV adicionales. Con al menos un 35 % de puntos en riesgo en cuatro cuadros, se solicitan −0,50 EV. Se respeta el [mínimo de compensación del dispositivo](https://developer.apple.com/documentation/avfoundation/avcapturedevice/minexposuretargetbias). Se espera la confirmación de AVFoundation y la estabilización antes de fijar los tres controles. Si la compensación solicitada no se confirma, la toma se cancela y se ofrece repetirla sin la opción. El aviso de exposición reducida es una indicación de ajuste y no estima el contraste logrado.

## Qué falta comprobar

La compilación de dispositivo fue sin firma. Las pruebas de cuadros controlados incluyen ráfagas, cambios de color, el orden BGRA, límites de hardware, canales oscuros, tiempo discontinuo, corrección moderada y severa. Falta confirmar el comportamiento de la cámara física y medir ruido y recorte tras la compensación. Un rojo alto en vista previa no demuestra saturación del sensor.

Para comprobarlo en el teléfono, alternar tomas con y sin la opción con igual luz, encuadre y material. El modo de captura pareada permite estudiar también el contraste antes y después de codificar. Comparar recorte rojo y verde, ruido en reposo, desenfoque, tiempos de exposición, estabilidad del blanco y pérdida de detalle. Una serie de simulaciones de la recuperación no prueba el efecto de una modificación de cámara.
