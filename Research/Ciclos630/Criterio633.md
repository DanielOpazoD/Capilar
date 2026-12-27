# Criterio de selección fijado antes de leer los exámenes

La referencia es el primer T90 tisular programado desde la retirada. Para cada fila se usa solo una exposición. El reloj dispone de 10 s retrospectivos y puede fechar hasta 8 s. Las tres exposiciones comparten familia. Las dos réplicas de evaluación usan semillas nuevas y un mismo generador.

## Desarrollo

El selector 630 aprendió con 618 a 621. Los pesos 631 se obtuvieron con simulaciones propias, sin compartir semillas con 630. La fusión 632 usa las series 627 y las primeras 512 familias de d630. Se exploraron reglas de decisión en 627, 629 y d630, incluidos sus controles y los fallos conocidos. Los resultados de estas series sirven solo para desarrollo. Se descartó una puerta más abierta que admitía la copia óptica de una escena Swift. Los pesos, reglas y candidatos quedan fijados en este commit.

## Comparación

- 629 es el lector previo. 630T corrige su tiempo. 630S permite otro conjunto de mediciones con las mismas redes previas.
- 632T combina ambos relojes y conserva las admisiones de 629. Comprueba el beneficio de la corrección por sí sola.
- 633R, 633C, 633A y 633B usan la misma revisión de alarmas. 633R exige el acuerdo más alto y cambia el reloj previo como máximo 25 ms en los casos comunes. 633C usa el mismo reloj que 633A y 633B, con mayor exigencia de corroboración. 633B admite además evidencia espectral fuerte. Los umbrales exactos están en decision633.py. Las puntuaciones de las redes son discriminantes, sin calibración como probabilidades.

En cada una de las seis celdas de réplica y exposición, se descarta al candidato ante una sola cifra nueva en un control o un cruce pendiente, por identidad, o un aumento del error absoluto medio en las llegadas comunes superior a 0,005 s. Una alarma eliminada no compensa una nueva. Se mantiene el veto incluso si la anticipación es pequeña. El error en las mediciones nuevas se comunica por separado.

Entre quienes pasen se maximiza la media de U2 con peso igual por celda. U2 suma 100 por la diferencia entre aciertos y errores dividida por el total de llegadas, y resta el doble de cada porcentaje de falsas alarmas y anticipaciones. Acierto significa error absoluto estrictamente menor que 0,5 s. Los empates entre candidatos favorecen el menor cambio de error común. Solo se cambia 629 ante una mejora estricta del promedio. Son pesos de investigación. Los intervalos se estiman con 2.000 remuestreos por familia y estrato, compartiendo exposiciones. Son descriptivos y no corrigen haber elegido entre varios candidatos. Ningún examen se usará para volver a ajustar un candidato en esta ronda.
