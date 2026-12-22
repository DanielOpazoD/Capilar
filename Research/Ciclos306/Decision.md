# Regla fijada antes de abrir 311

## Qué controla el movimiento

Se registra el pulpejo sobre 127 muestras. El lector calcula una segunda observación del mismo tejido a partir del deslizamiento residual estimado por textura en rojo y azul. Las 13 zonas se desplazan de forma independiente hasta 0,18 unidades de la retícula. Se usa la pendiente espacial de la imagen de reposo para compensar RGB. La imagen de reposo no define el color final ni el cruce temporal. La corrección es una aproximación de primer orden. Una textura de baja calidad puede impedir medir el desplazamiento.

En el análisis directo del MP4 se conservan además las posiciones de las 13 zonas y 15 puntos de falange. Se separa una transformación de similitud y el residuo local por ventana. Este diagnóstico en coordenadas de imagen y las perturbaciones del simulador no forman parte de las entradas exigidas al lector por lotes.

## Qué se aprendió

Se comparan cuatro familias, cada una con las mismas dos semillas. Todas estiman existencia de cruce, déficit por ventana, fecha condicionada al evento y cuantiles. La familia 0 usa la pérdida individual. La 1 añade emparejamiento, margen frente a la detención más difícil e invariancia de fecha y curva. La 2 añade reconstrucción del campo de color respecto a la vista limpia. La 3 añade mezcla de zonas vecinas y penaliza los máximos del detector en controles. Las entradas no incluyen el identificador de la escena. Cada red ve 2200 lotes de 128 presentaciones. [Modelo](train306.py) y [matrices](nube/matrices.json).

En las 266 cifras previas de 5,5 a menos de 8 s de las tres campañas de desarrollo, desplazar un 15 % las fechas hacia la mediana de las redes ganó un acierto pero llevó el error de 0,2129 a 0,2135 s. Sustituir todas las fechas por las neuronales tampoco mejoró el error. Se conservan los tiempos de 244 siempre que sobreviva su admisión. Las altas reciben un 25 % de la diferencia hacia la mediana de los relojes, inferior a 0,1 s en valor absoluto.

## Decisión de 310

La [regla exacta](regla309.py) conserva la propuesta óptica de 250 y el requisito espacial de 298 para las nuevas cifras. Se requiere soporte en al menos cuatro de las cinco zonas centrales. El límite superior de déficit operacional es el percentil 80 de los máximos de las últimas cuatro ventanas, calculado sobre dos vistas y ocho redes. Debe ser menor de 0,095. Es una medida de concordancia y no constituye una cota estadística. La segunda menor puntuación entre redes, tomando la peor vista de cada red, debe superar 0,75. Se exige corroboración de la familia 3 y de los modelos previos.

El cambio medio entre observaciones por red debe ser inferior a 0,06 en puntuación y 0,16 s en fecha. Se exige desviación entre fechas <0,28 s, discrepancia de la mediana con la propuesta <0,40 s, anchura previa <0,45 s, cuantil superior mediano <8 s y riesgos pequeños de error grande y cruce desde 8 s. Una amenaza óptica bloquea altas. Las cifras previas de menos de 3 s se conservan. Las posteriores pueden retirarse por deriva de luz sin respaldo o, entre 5,5 y 8 s, por riesgo de error compartido con dispersión temporal elevada. La escala de incertidumbre incluye variabilidad entre redes, cuantiles y cambio de fecha ante la compensación. Se calibra con el máximo por mano en 167. Ninguna de estas medidas convierte una detención en una recuperación conocida.

En [desarrollo](Desarrollo309.json), el filtro de soporte dejó 75 propuestas, 50 superaron la comprobación de cruce y 44 fueron estables. Hubo 22 concordantes, 11 por debajo del límite y nueve altas de nueve manos, todas acertadas. Se retiraron seis cifras, tres correctas. Las 202 propuestas iniciales de estas campañas ya tenían cero controles, de modo que este resultado no demuestra protección frente a falsas alarmas en otras manos. Se exploraron varias combinaciones en desarrollo. La selección no puede considerarse una evaluación independiente.

El protocolo de adopción permanece inalterado. Se compararán en el examen las cuatro familias y la puntuación aislada del detector. Una puntuación >0,95 no es una cifra publicada. Los criterios de promoción se aplican a 310 completo.
