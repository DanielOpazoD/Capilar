# Capilar 492–496 · ¿Cuándo hay suficiente evidencia para fechar el cruce?

El desenlace sigue siendo el primer T90 programado del tejido comprimido a partir de la retirada. El tiempo elegido y el momento en que hay evidencia para apoyarlo se registran por separado. Se puede mirar retrospectivamente hasta 9,9 s desde la retirada estimada. Para tiempos inferiores a 8 s se exige una cifra con error absoluto estrictamente menor de 0,5 s. A partir de 8 s se exige la categoría prolongada. Una película sin una recuperación que alcance el 90 % debe quedar sin respuesta. Se considera falso positivo emitir en ella o antes de un cruce real. Una decisión al otro lado de 8 s se cuenta por separado.

## Diseño de contraste

Se retienen 478R como referencia y 489T como comparador de tiempo a cobertura fija. 484R, 486, 490 y el control que acerca las cifras hacia 7,75 s acompañan la evaluación. Los motores anteriores se ejecutan de nuevo sobre los mismos videos. Los pesos parten de la matriz de 489, con 387 manos históricas para entrenamiento por pliegues y 85 para selección de los pesos. Los videos de la ronda 490 se usan para investigar y calibrar. La reserva 2.1.5 sigue intacta.

Las 16 manos de desarrollo de 496 permiten elegir la política. Las 96 manos restantes se mantienen aparte. Cada mano genera tres codificaciones de tres desenlaces. Se conservan todas las copias, incluidas las colisiones. Los intervalos del cambio de rendimiento se calcularán con 10.000 remuestreos de manos completas dentro de cada serie. No se fusionarán videos hermanos para decidir sobre uno.

| Serie | Manos | Recuperaciones en 7,5–8,5 s | Fuera de esa banda | Controles |
|---|---:|---:|---:|---:|
| Desarrollo | 16 | 24 | 24 | 96 |
| Examen concentrado | 32 | 72 | 24 | 192 |
| Réplica amplia | 32 | 24 | 72 | 192 |
| Confirmación centrada en el límite | 32 | 48 | 48 | 192 |

La nueva distribución exige informar los resultados dentro y fuera de la banda y en cada serie. El indicador principal es la proporción de resultados útiles entre las 288 recuperaciones reservadas. Se presentan además la cobertura de respuesta, la frecuencia de aciertos y el error absoluto medio en todas las cifras evaluables y en las cifras comunes. Se cuentan las emisiones nuevas en controles y cada error de lado nuevo respecto de los comparadores, incluso si otro caso mejoró.

## Cinco intervenciones

1. Reconstruir el instante de cruce y examinar su persistencia en ventanas de 0,5, 1 y 1,5 s, sin añadir el retraso de confirmación al T90.
2. Separar los parámetros entrenables del detector de recuperación y del estimador de tiempo. La red de detección revisa qué había ocurrido con distintos retrasos. Se comprueba que sus salidas intermedias sean causales respecto de los tensores de entrada. El registro de imagen previo y la decisión final siguen siendo retrospectivos.
3. Entrenar familias con la mezcla temporal original, equilibrada, adelantada y retrasada. La familia se fija mediante pesos de muestreo de entrenamiento. Ninguna recibe la duración verdadera ni la etiqueta del contexto en inferencia.
4. Aprender por separado la confianza en el cruce y en el lado de 8 s. Ajustar la incertidumbre de forma agrupada por mano en datos históricos y comprobarla ante los tres cambios de distribución.
5. Contrastar la persistencia en el mismo tejido bajo varias exclusiones regionales para rescatar resultados o detectar una contradicción.

## Decisión

Se exige que el candidato aumente resultados útiles y respuestas, y reduzca el error de cifras comunes frente a 478R y 489T en el agregado. Debe mantener o aumentar los resultados útiles dentro y fuera de la banda y en cada serie respecto a 478R. No se admite ningún falso positivo nuevo ni nuevo error de lado respecto a 478R o 489T. Además se revisarán por separado 484R y 490. Si se abre un control que alguno de estos dos evitaba, se descarta sustituir los lectores por la política nueva. Los resultados de las variantes exploratorias no pueden reemplazar los de la prueba fijada. Estas condiciones no autorizan un uso clínico.
