# 111 · Dos relojes pueden compartir un error

En los 6.672 perfiles históricos, entre las 728 fechas emitidas sobre recuperaciones por la referencia 85, el error absoluto medio fue 0,279 s. La fecha directa del 109 en los mismos casos tuvo 0,330 s y el modo temporal local 0,286 s. Mezclar tres fechas (directa, modo y reloj corregido del 82) a pesos 50/25/25 dio 0,274 s en esos casos, pero 0,390 s en los 87 lentos frente a los 0,376 del 85. El riesgo compartido merece un experimento específico.

## Hipótesis

Una rama temporal convolucional estima el tiempo transcurrido desde el cruce. Una rama recurrente GRU independiente estima su distribución temporal a partir de cromaticidad, cambios entre ventanas, registro y color de reposo. Comparten imágenes y supervisión. La coincidencia entre ambas no prueba independencia. Se contrastan dos factores en cuatro familias con tres réplicas, añadir un residuo óptico y atenuar un canal al azar durante el entrenamiento. La atenuación simula pérdida de contraste. Se estudia el recorte real de las variables RGB en un ensayo aparte.

## Qué puede decidir la regla

Las fechas del 109 sirvieron para formular la hipótesis. El 111 calcula sus propios relojes. El estimador local de riesgo se entrena únicamente en salidas de manos ajenas a las 6.968 tomas que entrenaron las redes profundas y a las 480 de selección de época. Cada una de las doce particiones históricas recibe una predicción ajustada con las once restantes. Se usan una capa oculta fija, una salida para el fallo simultáneo entre recuperaciones y otra para ausencia de cruce observable. La primera no usa controles como si fueran tiempos. La regla conserva el origen de cada cifra anterior y acota su corrección. Estudia aparte las nuevas admisiones y penaliza ambos riesgos. Se promedian las doce predicciones de riesgo al aplicar el modelo en un lote nuevo.

Siguiendo la crítica de Neon se mide en confirmación la concordancia por debajo de 0,25 s, y se compara la selección del 50 % de las fechas en estratos de calidad y duración, redondeando hacia abajo. Se mantiene el mismo reloj directo en todos los casos. Se ordena por cercanía entre ramas, cercanía entre réplicas, incertidumbre propia o riesgo conjunto. Estas comparaciones son descriptivas y no alteran las decisiones. Los tiempos de referencia solo se usan en el entrenamiento supervisado o la evaluación.

El 110 recuperó una cifra acertada y bajó el error absoluto medio de 0,274 a 0,248 s en su propio lote. En los lentos solo hubo ocho cifras, sin más aciertos. Avanza como referencia inmediata. Se mantiene la corrección parcial de fechas, ahora modulada por el riesgo de equivocación común, en lugar de sustituir cada medición previa por la fecha de la red.
