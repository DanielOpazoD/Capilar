# Ronda 27 · Criterios anteriores a la puntuación

Medir desde el comienzo de la retirada. La referencia es el T90 de la fracción de sangre impuesta al simulador. Se mantienen las reglas de tiempo, el corte al 90 % y la versión de la aplicación. No se toca la reserva 2.1.5.

## Separación de datos

1. Las series aprender, luces y contraste de 26 más estudio de 27 alimentan las tres redes de duración, con dos inicializaciones por representación. Únicamente casos de señal con seguimiento suficiente. Las representaciones son los 79 descriptores de 26, los logaritmos de color de la punta sin testigos y la versión con referencias espaciales. Mismos ejemplos, escala de tiempo aumentada entre 0,84 y 1,20 y 60 épocas. La salida cruda de una red de duración no es un detector de relleno.
2. Los exámenes históricos cruzados y auditoría de 26 se convierten en desarrollo. El combinador ajusta pesos no negativos por regresión robusta y una ordenada acotada. Comprobar transferencia de uno al otro antes del ajuste conjunto. Las referencias espaciales de la representación nueva usan 18 parches de dos filas de la falange. Se omite una fila intermedia. Otros nueve parches sirven exclusivamente para auditar la corrección, con cargas estimadas fuera del bloque de tiempo evaluado. El lector histórico incluido en la mezcla emplea las cuatro filas. La independencia corresponde al diagnóstico de la rama nueva, no al seguimiento ni a la combinación completa.
3. Margen tiene 144 señales y 144 nulos de otras escenas. Para el intervalo exploratorio del 90 % usar el orden ceil(0,90 × (n + 1)) del error dividido por la escala entre las aceptadas. Escala en segundos = 0,30 + desviación de las dos redes con testigos + 0,15 × diferencia absoluta con 26C. El detector nuevo se entrena por separado. El máximo de su puntuación en los controles registrados de margen es un límite estricto para el ensayo de recuperación.
4. El examen nuevo aporta 300 escenas por siete versiones. Dos tiempos independientes, A y B, se intercambian entre sangre y brillo. Se añaden A sin reflejo, A con reflejo exactamente coincidente, dos nulos con los mismos brillos y un nulo con foco estrecho cerca del pulpejo. Cada video lleva su propio ruido de sensor. Se registran los descartes y se validan las huellas de los videos. Las semillas de escena se separan de todos los bancos de 26.

## Método y comparaciones

La comparación primaria es 26C frente a la combinación 27 con la misma admisión. Con las admisiones fijas no pueden aumentar los falsos positivos ni la cobertura. Comparar con los combinadores reentrenados sin la rama de densidad y sin los testigos nuevos para aislar el efecto del entrenamiento adicional. Auditar los errores del ajuste físico autónomo sobre los mismos bancos, sin habilitarlo como salida.

El brazo secundario de recuperación exige rechazo previo a 25, evidencia temporal y cromática por encima de los dos máximos previos, nueva evidencia óptica por encima del máximo de margen y dispersión entre los tres tiempos de menos de medio segundo. Exigir amplitud en la imagen. Los rescates tienen que justificarse por separado.

Un acierto requiere error absoluto < 0,50 s. Las abstenciones en señal son objetivos incumplidos. Cualquier cifra en un nulo es falso positivo. Informar rendimiento entre lecturas y entre todas las señales. Remuestrear 10.000 veces por escena. Comparar errores, P90, aciertos, cobertura, falsos positivos, intervalos, guantes, presencia del vecino, cámara, duración y estado de iluminación. No tratar variantes de una misma escena como muestras independientes.

Se heredan los objetivos exigentes del examen de 26. Diferencia de aciertos con límite inferior positivo, sin nuevos falsos positivos, sin caída de aciertos por cámara, sin pérdida en limpio, desplazamiento mediano ≤ 0,20 s entre A con y sin brillo, ≥ 95 % de orden correcto en al menos 100 pares intercambiados, pendiente de sangre entre 0,95 y 1,05 y el intervalo de pendiente de brillo dentro de ±0,10. Se añade la meta de error absoluto medio < 0,50 s. Se comunican todos los fallos. Nada se promociona a la aplicación en esta ronda.

### Ensayo adversario separado

96 escenas adicionales, 288 señales y 288 nulos. En cada escena se compara el mismo relleno sin foco añadido, con una franja de luz sobre la falange y con un foco coloreado sobre la punta. Se repite sin relleno. La iluminación es artificial y sus intensidades de pico no se han medido en dedos reales. Medir qué cambia cuando los testigos de referencia reciben la interferencia y cuando sólo la recibe el pulpejo. El conjunto no determina ningún umbral.
