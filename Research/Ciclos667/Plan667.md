# 667–671 · Decisión previa al entrenamiento

El reloj parte de la retirada conocida y se permiten diez segundos para confirmar retrospectivamente el primer T90 hasta ocho segundos. No se estima el inicio ni se observa anatomía en vídeo en este experimento. La unidad de evaluación es una toma. Una familia comparte parámetros y ruido, por lo que se contarán también las familias y se remuestrearán completas.

1. Cruzar las mismas cuatro historias de tejido (llegada, parcial, tardía y ausencia de blanqueamiento) con cada perturbación óptica. Reservar una familia de perturbaciones fuera de entrenamiento y calibración. Contar aparte las copias de señales indistinguibles.
2. Entrenar con mapas de 21 zonas y muestras anteriores y posteriores a la retirada. Predecir una distribución de tiempo y la posibilidad de no observar cruce. Incluir censura a la derecha durante entrenamiento.
3. Repetir el aprendizaje con supervisión de contraste tisular, movimiento e iluminación. Comparar dos inicializaciones de cada arquitectura y su combinación. Ningún lector verá el par, el número de familia, el tipo de escena ni la verdad en inferencia.
4. Investigar por separado una fuente modulada, tiempos de lectura y movimiento. Solo simulación. No presuponer capacidad de modulación sincronizada en el teléfono.
5. Comparar con 663C congelado en familias nuevas, primero calibración, después evaluación sin reajuste. Incluir simuladores 590 y 596 independientes del nuevo generador, además de un mecanismo reservado. Conservar la prueba de copia exacta separada como límite de identificabilidad.

## Regla de decisión

El pronóstico puntual es la mediana de la masa de llegada hasta 8 s. La confianza mide la masa dentro de 0,5 s de la mediana y dentro del horizonte. Para cada arquitectura se evalúa reemplazo y rescate (solo abstenciones de 663C). El corte estricto supera la máxima confianza de una alarma potencial nueva, anticipación nueva o error nuevo de al menos 0,5 s en calibración. Se contrasta con un umbral descriptivo fijo de 0,90. Se selecciona una sola ampliación estricta por mayor ganancia de aciertos en calibración, con desempate por menor error en los rescates. Si no se consigue ninguna ganancia se conserva 663C.

En evaluación se exige ganancia de aciertos totales y en tiempos de 6 a 8 s, sin alarmas ni anticipaciones nuevas por identidad en cada banco natural y sin elevar la fracción de errores entre las cifras. Cualquier promoción requiere además comprobar que no se rescatan copias exactas. Informar pérdidas, cobertura, error absoluto, falsas alarmas en controles, anticipaciones en tardías y comparación pareada. Un resultado nulo no demuestra riesgo cero. No se ajustará nada con la reserva 2.1.5. El modelo activo y la aplicación no cambian durante la prueba.
