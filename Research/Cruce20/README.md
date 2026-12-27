# Capilar · concordancia local del T90

15 de diciembre de 2026. Prueba técnica con video sintético en Mac. El prototipo de iPhone comparte el código. El error de una toma real sigue siendo desconocido.

En Mac, abre **Ver T90 y motores → Revisión experimental · 0,50 s**. En iPhone, despliega la revisión bajo la gráfica del color. La cifra es el tiempo desde la retirada hasta el cruce observado del 90 %. El nuevo modelo decide si hay evidencia para mostrar esa cifra en esta revisión. El resultado principal, el intervalo, la exportación CSV y el reloj se conservan.

## Qué cambió

Se entrenó un clasificador de 145 árboles de gradiente con 3.102 observaciones históricas simuladas y 57 variables. El objetivo de entrenamiento reserva margen al marcar como favorables los errores inferiores a 0,40 s. El umbral de evaluación es estrictamente inferior a 0,50 s. Se usa la peor diferencia entre el T90 de referencia visible y las dos representaciones del cruce, interna y redondeada a centésimas. El error absoluto medio usa el valor interno.

El nuevo selector se aplica a los casos restantes de [Fuentes19](../Fuentes19/README.md). Se conservan las cifras anteriores, incluidos sus errores. Para incorporar una cifra adicional se exige identidad fiable del dedo, color estable, seguimiento suficiente, ausencia de alerta de luz o destello y los límites del [selector](../../Sources/ColorRisk.swift). Se mantienen las restricciones de cadencia de la revisión. Fable 5.2 sugirió comprobar la concordancia espacial de zonas con actividad de color. La implementación exige lo siguiente.

* Al menos tres de cuatro cuadrantes tienen su primer cruce interpolado a 0,15 s o menos del conjunto. En cada cuadrante que vota, el color RGB medio debe cambiar en al menos el 20 % de los pasos de la ventana de ±0,35 s.
* En el conjunto de zonas debe haber un cambio RGB en los 0,10 s previos o en el cruce y otro en los 0,10 s posteriores. La ausencia de cambios puede deberse a compresión, cuantización o una señal débil.
* El panel informa de la coincidencia también en las cifras anteriores. La advertencia alcanzó el error previo de 0,794 s y otras 14 lecturas que sí cumplían el objetivo. Por sí sola no identifica con certeza los errores.

## Resultados de los dos ensayos

Cada lote incluye 800 maniobras, con 480 recuperaciones completas, 240 controles y 80 cortes. Se generaron dos copias de la mitad de las maniobras por lote. En total se evaluaron 3.200 archivos de 1.600 escenas. Las copias son observaciones relacionadas. Los controles y los cortes quedan fuera del denominador de cobertura.

| Lote y fuente | Completos | Cifra o intervalo | Cifras antes → ahora | Con error < 0,50 s ahora | Mayor error añadido |
|---|---:|---:|---:|---:|---:|
| 1 · original | 480 | 215 | 23 → 29 | 28 | 0,238 s |
| 1 · HEVC | 234 | 63 | 2 → 2 | 2 | — |
| 1 · H.264 | 234 | 74 | 2 → 2 | 2 | — |
| 2 · original | 480 | 227 | 34 → 42 | 42 | 0,410 s |
| 2 · HEVC | 238 | 79 | 4 → 5 | 5 | 0,475 s |
| 2 · H.264 | 238 | 86 | 8 → 8 | 8 | — |

El [primer ensayo](Plan.md) falló el criterio de ganancia en copias. Para el [segundo](Segunda.md) se congeló de nuevo la misma regla y se modificó la codificación de la mitad de las copias. El segundo lote ganó nueve cifras en nueve escenas y cumplió los criterios numéricos. La única cifra añadida en HEVC quedó a apenas 0,025 s del límite. Ningún lote consiguió cifras en el estrato de compresión intensa. Con una sola ganancia es prematuro atribuir una mejora general a un códec o al escalado.

En los originales de ambos lotes la cobertura de cifras pasó de 57/960 (5,94 %) a 71/960 (7,40 %). Las cifras dentro del objetivo pasaron de 56 a 70. El error absoluto medio pasó de 0,131 a 0,144 s al incorporar los cruces adicionales. Los 14 nuevos originales tuvieron un error medio de 0,193 s. El caso 0207 del primer lote mantiene 8,27 s frente a una referencia de unos 9,06 s. El resultado principal de la app se mantuvo en 42 cifras, con 40 dentro del objetivo. Las selecciones se solapan y no deben sumarse.

No hubo cifras puntuales en los 480 controles originales ni en sus 486 copias. El control 0218 del primer lote siguió produciendo un intervalo en H.264 intenso. Si se considera cualquier lectura como falso positivo, es un caso. Los 160 cortes originales y sus 170 copias tampoco recibieron cifras. Una abstención o un intervalo no cuentan como un acierto puntual.

### Cobertura en originales por situación

| Situación | Completos | Cifras antes | Cifras ahora |
|---|---:|---:|---:|
| Con guante | 480 | 29 | 37 |
| Sin guante | 480 | 28 | 34 |
| Varios dedos | 480 | 20 | 28 |
| Un dedo | 480 | 37 | 43 |
| T90 visible < 3 s | 290 | 26 | 30 |
| 3 a menos de 5 s | 191 | 10 | 17 |
| 5 a menos de 7 s | 193 | 11 | 13 |
| 7 s o más | 286 | 10 | 11 |

Los grupos de guante, dedos y duración describen las mismas escenas desde tres perspectivas. El simulador varía entre 20, 25, 30 y 36 fotogramas por segundo, cuatro familias de recuperación, cuatro colores de guante y ocho configuraciones de escena. Parte de las recuperaciones se simula con luz fija, mayor contraste y sin ruido ni movimiento. Los resultados dependen de esta mezcla y de la decodificación local.

### Qué se pierde en las copias

Entre los originales completos con copia, 30 recibieron cifra con la revisión ampliada. De sus 60 copias, 14 la conservaron. De las 46 pérdidas, 16 pasaron a intervalo sin cambio de color a ambos lados del cruce, 15 a intervalo sin suficientes cuadrantes concordantes, 7 a intervalo pese a la concordancia y 8 a rechazo del motor. Si concurren dos problemas, se clasifica primero la falta de cambio temporal. Otras tres copias H.264 obtuvieron cifra aunque el original carecía de ella. Los motivos son observaciones del algoritmo y pueden coexistir con otros fallos.

El siguiente ensayo debería medir las mismas escenas generadas directamente a distintas resoluciones, con controles de exposición y pausas conocidas. Ampliar una imagen pequeña antes de recodificarla, como en el segundo ensayo, mantiene el detalle anatómico de partida. Para estimar el error real hacen falta grabaciones independientes y una referencia temporal externa.

[Datos del lote 1](primera.json) · [Datos del lote 2](segunda.json) · [Reproducción](Reproducir.md)
