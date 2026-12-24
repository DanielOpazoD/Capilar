# Capilar 498–502 · Reconocer un cruce tardío sin inventarlo

La base es 496. Se conserva el primer cruce del 90 % programado en el pulpejo desde el inicio de la retirada. Se avisa ≥8 s solo si hay evidencia de cruce y de prolongación. Una detención o la ausencia de blanqueo requieren abstención. El tiempo disponible para la lectura sigue siendo de hasta 9,9 s desde la retirada estimada. La lectura es retrospectiva.

1. Reconstruir el déficit regional alrededor de ocho segundos, con incertidumbre.
2. Revisar los 21 errores de prolongación de la ronda anterior a nivel de mano, referencia óptica y tiempo.
3. Entrenar redes para reconocer contradicciones entre el tejido, las predicciones y el estado real de la recuperación, usando exclusivamente simulaciones históricas.
4. Cambiar por separado movimiento, vecino y compresión en escenas emparejadas.
5. Fijar las reglas y comparar con 496 en tres series nuevas.

## Diseño previo

Los bancos 490 y 496 son históricos. Las ocho manos de desarrollo de 502 sirven para comprobar la integración y elegir la política. Las otras 64 manos se mantienen separadas hasta cerrar el código. En la evaluación se cuentan 192 recuperaciones y 384 controles. El intervalo inclusivo 8–8,5 s contiene 72 recuperaciones de 24 manos. Las otras 120 permiten detectar si se mejora la clasificación simplemente retrasando las respuestas. Se mantiene intacta la reserva 2.1.5.

Para sustituir a 496 exigimos más avisos acertados y mayor proporción de acierto entre las respuestas en 8–8,5 s, más respuestas o igual cobertura en ese tramo, más resultados útiles totales y ninguna pérdida neta de útiles en el resto. Se exige cero FP nuevos por archivo frente a 496 y ningún aumento neto de errores de lado. Se informa también cada error de lado nuevo, cada retirada de una respuesta válida y el error de las cifras comunes. Una cifra anterior a ocho solo acierta si el T90 real es menor de ocho y el error absoluto es inferior a medio segundo. La decisión de prolongación no recibe un valor de tiempo inventado. El acierto de lado es la medida de precisión en el intervalo de interés. Se remuestrean manos completas por serie 10.000 veces. Los resultados son de investigación sintética.
