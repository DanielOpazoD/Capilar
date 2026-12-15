# Plan de la ronda 16

## Objetivos y límites

Se evalúa un modelo del error del T90 y un detector de cambios de color parecidos a un reflejo fijo. Ninguno elige dedo, mueve la retirada, cambia el T90, cambia el intervalo original ni convierte un rechazo o un intervalo en una cifra. Los resultados son técnicos y experimentales. No se usan vídeos personales, respuestas humanas ni la reserva 2.1.5.

Se conserva como referencia la revisión abe693f. La extracción de señales solo añade variables después de cerrar la medición. Las predicciones de los lotes de prueba se generarán sin abrir las referencias para ajustar los modelos. Las reglas siguientes se fijan antes de leer sus resultados. Si una vía falla, la decisión se documenta sin elegir otro umbral con esos mismos lotes.

## Partición por semilla

* Desarrollo histórico de las rondas 13, 14 y 15. Hay 2.194 lecturas de recuperaciones completas. Se añaden al entrenamiento las lecturas válidas del refuerzo de 480 bases con reflejo fijo y 120 variantes sin reflejo. El peso total por semilla es uno. El primer piloto de 550 lecturas mostró mala cobertura con reflejo. El de 720 favoreció los árboles de gradiente con color por su menor anchura y su pérdida en las mesetas estables. Los pilotos son desarrollo.
* Calibración independiente de 960 recuperaciones completas de 0,5 a 10 s. Se mezclan 480 generales, 240 largas y 240 con reflejo fijo. Los casos con lectura se usan una sola vez para fijar los factores de escala y el umbral de la alerta.
* Prueba y réplica generales de 800 escenas cada una. Por serie hay 480 completas, 240 controles y 80 cortes previos al T90. Además hay una serie de 400 tomas largas con 240 completas, 120 controles y 40 cortes. Se evalúan separadamente 240 bases emparejadas con y sin reflejo fijo. Los pares se remuestrean por semilla y se distingue entre todas las bases y las que obtienen lectura en ambas condiciones.

## Modelo

El tiempo de referencia se calcula restando al instante continuo de cruce el del primer cuadro de retirada. Se predicen los cuantiles 0,075 y 0,925 del logaritmo del cociente entre referencia y T90 observado. Se usan 80 árboles por extremo, profundidad 2, tasa 0,055 y al menos 16 muestras por hoja. Se compara con solo tiempos, tiempos y calidad, y el mismo conjunto más la trayectoria en RGB. Las zonas y canales comparten señal.

Cada semiancho logarítmico parte de 0,035 como mínimo. Se aplica calibración conforme por separado a meseta estable y al resto con el cuantil empírico superior de orden entero techo de (n+1) × 0,96. La puntuación es el error logarítmico absoluto dividido por el semiancho del lado correspondiente. Se exige al menos un cuadro por lado. La cobertura empírica depende del simulador y de la mezcla de casos. No es una garantía individual.

Un clasificador de gradiente de 80 árboles de profundidad 2 se entrena únicamente con casos con etiqueta explícita de reflejo fijo o ausencia de reflejo localizado. Se excluye el reflejo móvil de su entrenamiento. Se señala si el margen bruto supera el cuantil conforme 0,98 de las lecturas sin reflejo localizado de calibración. Si se señala, el intervalo de prueba incluye todo el anterior. No se presenta la puntuación como probabilidad.

Fuera de 0,5 a 10 s observados, de 19 a 37 cuadros por segundo equivalentes en la retirada o con variables incompletas, se conserva el resultado original. Si la meseta sigue cambiando, no se propone otro intervalo finito. Tampoco se muestra un rango que exceda el doble del extremo superior previo o más de 40 s. Los casos sin rango adicional se contabilizan con el rango original. También se informa el rendimiento en los casos con cálculo, el de intervalos sin cifra y el de las cifras ya emitidas.

## Decisión previa

1. Exigir igualdad de las decisiones, los relojes y la zona con y sin el modelo en una repetición directa. Ninguna cifra adicional, ningún falso positivo nuevo y ningún corte convertido en cifra. Se compara además el cálculo de Swift con el de Python para todos los vectores de evaluación.
2. Para enseñar el rango en «Ver T90 y motores» se exige al menos 94 % de cobertura de la referencia en cada serie general y 92 % en la de duración larga. En el conjunto de las dos generales se exige un descenso de al menos 10 % en anchura mediana y mejora de la pérdida de intervalo con límite superior del 95 % por debajo de cero. Se informa también por serie. La pérdida es la anchura más cuarenta veces la distancia de la referencia al intervalo cuando queda fuera. En los pares con reflejo fijo se tolera como máximo una caída de cinco puntos de cobertura frente al intervalo previo en las tomas con reflejo y lectura, según el límite inferior del 95 % del cambio. Se usan 5.000 remuestreos pareados por escena. Si falla la protección óptica, se mantiene el rango nuevo solo en investigación fuera de la app.
3. La advertencia de color se evalúa independientemente. Se exige detectar al menos la mitad de los reflejos fijos con lectura del conjunto emparejado y avisar erróneamente en un máximo del 5 % de lecturas sin reflejo localizado, tanto en los pares como en las dos series generales reunidas. Se cuentan los rechazos aparte. Se exige un mínimo de 30 lecturas con reflejo y 60 sin él en los pares. El aviso solo indica un patrón sospechoso.
4. No se adopta la corrección de puntos de la ronda 15 ni se usa el intervalo nuevo para aprobar cifras. Se preservan las exportaciones previas y se añaden las columnas de investigación al final.
