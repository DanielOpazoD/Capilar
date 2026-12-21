# Protocolo 218 · Retención cromática

Este protocolo se fija antes de ejecutar el indicador en los dos bancos. El banco de 64 manos de la campaña 210–215 ya aportó resultados de igualdad entre películas y motivó la pregunta. Las 32 manos de la campaña 216–221 son nuevas. No se ajustarán pesos, cortes ni escalas en estos bancos. Ningún resultado de este estudio cambia decisiones del lector.

## Entrada y cálculo

El indicador recibe una sola secuencia BGR de 8 bits y su cadencia. Se excluyen identificadores, metadatos de compresión, referencia verdadera, predicciones y películas emparejadas. La ruta se utiliza solo para abrir el archivo. Es un diagnóstico retrospectivo para películas de cadencia constante que se extienden diez segundos tras la retirada, como en estos bancos.

Se conservan los 65 últimos instantes de una rejilla de 8 Hz, tomando el cuadro más cercano y redondeando los empates hacia adelante. Se comparan instantes separados por 1, 2 y 4 pasos, aproximadamente 125, 250 y 500 ms. En cada comparación se cuentan macrobloques completos de 16 × 16 con al menos 128 píxeles comunes en los que el rojo supera al verde y al azul, sin saturación del rojo ni negro en el azul. Esta selección de color cálido es una aproximación amplia. Puede incluir dedos vecinos u otras superficies e ignorar parte del tejido. No localiza el pulpejo.

Un píxel aporta cambio cromático si Cr o Cb difieren en al menos dos unidades de 8 bits. Un bloque se considera retenido si cambian menos de 16 de sus píxeles elegibles, el área equivalente a un bloque 4 × 4. Se usa esta escala para exigir más que una variación aislada de un nivel. En cada plazo se divide el número de bloques retenidos por el número de comparaciones válidas de bloque. El indicador es la media simple de las tres fracciones. Va de 0 a 1 y marca retención alta desde 0,5. Si no hay ocho segundos, al menos ocho imágenes por segundo o soporte espacial en las tres escalas, el resultado queda indeterminado. Es una regla física exploratoria y su escala no es una probabilidad de error.

## Contraste independiente

La unidad de análisis es la mano. El contraste principal usa exclusivamente el indicador de la toma con recuperación libre. Se considera pérdida si todos los píxeles de todos los cuadros hasta el T90 continuo más 250 ms coinciden con los de al menos una de las tres detenciones. El tiempo verdadero y los controles solo intervienen al evaluar el resultado. El indicador usa también imágenes posteriores, por lo que no se interpreta como pronóstico disponible al T90.

Se informa sensibilidad, especificidad, tabla de aciertos y fallos y área bajo la curva ROC con medio crédito a los empates. Si falta alguna clase la métrica correspondiente se deja sin estimación. Se separan cámaras de compresión nativa, fina y fuerte y se presenta el agregado de las tres como descripción, con incertidumbre del área por 2.000 remuestreos de manos completas con reposición. Las tres codificaciones de una misma mano viajan juntas. Como contrastes secundarios se evalúan los mismos criterios al T90 y a 125, 500, 1.000 y 2.000 ms después, y con el video completo. Se conservan los cuatro puntajes por mano y codificación para auditoría.

La retención puede aparecer en tejido estable sin pérdida por compresión. El movimiento, el ruido y la luz pueden producir muchas diferencias sin recuperar información útil del tejido. Es esencial comprobar si el orden del indicador distingue pérdidas dentro de cada codificación, aun si parece muy bueno al mezclar las tres.
