# Capilar 408–412 · Plan de evaluación

## Pregunta

¿Puede el modelo aprender cuánto se retrasa el T90 cuando cambia la velocidad en un mismo tejido, manteniendo la capacidad de rechazar una recuperación detenida? Se mide retrospectivamente desde el primer movimiento de retirada del operador. Se observan 9,90 s y se registra una cifra por debajo de 8 s o una categoría desde 8 s si hay evidencia suficiente. En caso de duda se conserva la abstención.

## Diseño fijado antes de las predicciones nuevas

1. **408.** Generar tres velocidades sobre cada tejido, además de un control de detención. Separar las manos de desarrollo, las de la prueba de velocidad y las del examen. Las columnas de pertenencia a una escena solo sirven para organizar el entrenamiento. Cada predicción procede de una sola toma.
2. **409.** Comparar cuatro grupos con las mismas cuatro semillas y los mismos perfiles. Todos reciben los mismos tríos. Se varía exclusivamente si se penaliza un orden incorrecto, la magnitud incorrecta de la diferencia, ambos o ninguno. Se selecciona cada época por la misma pérdida en la verificación histórica. No se elige una red a partir del examen.
3. **410.** Leer la distribución temporal completa antes de decidir el lado de ocho segundos y conservar por separado la probabilidad de cruce. Medir el error al cambiar la velocidad en cada escena adicional con y sin estas pérdidas, incluyendo las abstenciones. El reloj que se usa después de asumir que la duración es menor de 8 s está truncado por definición.
4. **411.** Comparar tanto confirmaciones heredadas como candidatas nuevas con la hipótesis de detención. Conservar controles sin evento. Examinar qué cambia al retirar el contraste adicional. Ajustar las decisiones solo en material de desarrollo hasta 406 inclusive y congelarlas antes de puntuar los bancos nuevos.
5. **412.** Probar en 48 manos inéditas con tiempos entre 2 y 8,5 s. Dos series del mismo simulador, examen y réplica. En cada una, seis manos por banda y veinte tomas relacionadas por mano. Conservar las colisiones de píxeles y medir la incertidumbre por mano completa, estratificada por serie y banda. El protocolo y la decisión se verifican por huellas. La reserva 2.1.5 queda fuera.

## Criterio para proponer un reemplazo

El criterio principal de tiempo se evalúa en 6 a menos de 8 s. Se presentan aparte 2 a menos de 6 s, 6 a menos de 7 s, 7 a menos de 8 s y 8 a 8,5 s. Para un acierto se exige error absoluto menor de 0,5 s y lado correcto. Desde los 8 s cuenta como útil confirmar que es prolongado después del cruce. Toda respuesta en un control o antes del cruce cuenta como falsa alarma. Se cuentan también confusiones entre ambos lados.

Frente a la base experimental 376 y a 406 se exige mayor cobertura de cifras y más aciertos en el tramo principal, menor error medio absoluto y que el error en las cifras comunes no empeore. Se exigen más respuestas útiles totales, al menos un prolongado correcto y no perder prolongados correctos frente a ninguno de los dos. Se verifica por archivo y por serie si aparece alguna falsa alarma o confusión de lado nueva frente a cualquier referencia desde 334R. Si ocurre, el candidato queda en investigación. Se informa por separado el cambio frente a 400. No se ajustará a partir de los resultados de estos dos bancos nuevos.

El segundo banco de velocidad da un diagnóstico interno de la representación temporal. Repite 6,5, 7,5 y 8,5 s sobre las mismas escenas con manos independientes. Se informa el desplazamiento de la mediana temporal entre extremos, la desviación absoluta del desplazamiento frente a 2 s y la frecuencia con que se ordenan bien los tres tiempos. Estas medidas incluyen estimaciones internas descartadas. No aumentan la cobertura. Son pruebas técnicas en un mismo simulador, sin inferencia clínica.
