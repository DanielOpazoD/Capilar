# Capilar 414–418 · Plan previo

**Pregunta.** ¿Puede mejorar la lectura de 6 a menos de 8 s si el modelo aprende por separado cuánto varió la velocidad, cuándo terminó la recuperación y cuánto color faltó para llegar al 90 %? Se mide desde el primer movimiento de retirada sobre el pulpejo. La ventana de análisis es retrospectiva, de 9,90 s. El momento de confirmación y el T90 estimado se registran por separado.

1. **414 · Velocidad.** Entrenar una salida local de diferencias de déficit entre muestras y una relativa entre tomas de la misma escena. La relativa solo tiene sentido por diferencias. No interviene como tiempo absoluto. Mantener una distribución completa de tiempos en otra salida, con representación interna compartida.
2. **415 · Forma.** En el mismo tejido cambiar la cinética Hill por una doble sin cambiar T90, movimiento ni iluminación. Examinar cuánto se separan las distribuciones al penalizar la diferencia entre ambas y sin penalizarla.
3. **416 · Residuo.** Supervisar, en 38 instantes, la distancia en puntos al cruce. Comparar los errores del déficit original y del especializado frente a los fotogramas simulados. Los pasos 415 y 416 forman un diseño factorial con cuatro semillas comunes por combinación. Medir las diferencias entre variantes, sin elegir una según el examen.
4. **417 · Información perdida.** Predecir si dos alternativas físicas distintas son indistinguibles en los píxeles hasta el cruce. Los controles son detenciones y escenas sin evento. Distinguir la pérdida de información de una detención. Medir el resultado con y sin esa estimación y con y sin el uso directo de la distancia al umbral.
5. **418 · Prueba.** Leer cada toma por separado. Repetir todas las referencias sobre los mismos archivos. Comparar precisión, cobertura, incertidumbre y estabilidad ante recodificación del mismo contenido a CRF 18 y 28. Evaluar cambios de luz y movimiento. El simulador no constituye una comparación entre modelos de cámara reales.

## Separación

Desarrollo abierto hasta 412. Congelar parámetros, código, decisiones y huellas antes de predecir las 48 manos nuevas de examen y réplica o las 12 de velocidad. No usar la reserva 2.1.5. El control de integridad previo incluye buscar pares con píxeles indistinguibles y conservarlos en la evaluación. La prueba de velocidad usa 96 tríos de 6,5, 7,5 y 8,5 s, y 144 pares de dos formas al mismo T90. En la prueba principal cada mano aporta 20 variantes relacionadas, seis manos por cada una de cuatro bandas en cada serie. Ambas series son del mismo generador. Un intervalo se calcula con 10.000 remuestreos de manos completas, estratificados por banda y serie en la prueba principal.

## Criterio para proponer un reemplazo

El criterio principal de tiempo se evalúa en 6 a menos de 8 s. Se presentan aparte 2 a menos de 6 s, 6 a menos de 7 s, 7 a menos de 8 s y 8 a 8,5 s. Para un acierto se exige error absoluto menor de 0,5 s y lado correcto. Desde los 8 s cuenta como útil confirmar que es prolongado después del cruce. Toda respuesta en un control o antes del cruce cuenta como falsa alarma. Se cuentan también confusiones entre ambos lados.

Frente a la base experimental 376 y a 412 se exige mayor cobertura de cifras y más aciertos en el tramo principal, menor error medio absoluto y que el error en las cifras comunes no empeore. Se exigen más respuestas útiles totales, al menos un prolongado correcto y no perder prolongados correctos frente a ninguno de los dos. Se verifica por archivo y por serie si aparece alguna falsa alarma o confusión de lado nueva frente a cualquier referencia desde 334R. Si ocurre, el candidato queda en investigación. Se informa por separado el cambio frente a 400 y 406. No se ajustará a partir de los resultados de estos dos bancos nuevos.
