# Capilar 198–202 · Más precisión entre las mediciones aceptadas

[Laboratorio interactivo](Panel.html) · [1.920 videos en CSV](Tomas.csv) · [Método](Metodo.md) · [Reproducción](Reproducir.md) · [Protocolo](Protocolo.md)

**El 202 acertó en 148 de 158 tiempos válidos.** La precisión subió a 93,7 % y se redujeron a la mitad los errores de al menos un segundo frente al 196. La cobertura bajó y persistió un falso positivo común a todos los lectores. El 202 queda en investigación. Se conserva el 178 como referencia y no se modificaron las aplicaciones de iPhone y Mac.

Todos los videos de esta comparación son sintéticos. El objetivo es el tiempo desde la retirada del operador hasta la recuperación del 90 % del color del pulpejo. No se ha demostrado validez clínica, superioridad frente a personas ni equivalencia entre la recuperación del color en cámara y el flujo sanguíneo.

## Examen 203

Los modelos y las reglas quedaron [sellados](Sello.json) antes de abrir los resultados. La comparación incluyó [240 manos nuevas](banco/README.md), 864 recuperaciones y 1.056 controles. Se obtuvieron 1.899 perfiles. Las 21 pérdidas, ocho de ellas en recuperaciones, permanecen en los denominadores. El 202 dio al menos un tiempo válido en 76 manos.

| Lector | Tiempos válidos | Cobertura | Aciertos | Precisión | Error absoluto medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 178 | 156 | 18,1 % | 136 | 87,2 % | 0,250 s | 4 | 1 |
| 182 | 162 | 18,8 % | 144 | 88,9 % | 0,255 s | 4 | 1 |
| 190 | 168 | 19,4 % | 148 | 88,1 % | 0,241 s | 4 | 1 |
| 196 | 168 | 19,4 % | 151 | 89,9 % | 0,247 s | 4 | 1 |
| 196 sin curvas nuevas | 164 | 19,0 % | 148 | 90,2 % | 0,235 s | 4 | 1 |
| **202** | **158** | **18,3 %** | **148** | **93,7 %** | **0,205 s** | **2** | **1** |

La cobertura divide los tiempos válidos por las 864 recuperaciones. La precisión es la proporción de esos tiempos con error absoluto estrictamente menor de 0,50 s. Se considera falso positivo anunciar un cruce en un control o antes de que se produzca. Una fecha reconstruida demasiado temprana que se anuncia después del cruce se penaliza por su error en segundos. En el 202 hubo 159 anuncios, uno de ellos en un control. El porcentaje de todas las recuperaciones que acabaron en un acierto fue 148/864, un 17,1 %.

### Cuánto mejoró el reloj y cuánto cambió la selección

Al comparar con 196 se compartieron 153 tiempos válidos. En esos mismos videos el error absoluto medio pasó de 0,214 a 0,209 s y los aciertos de 142 a 143. El 202 añadió cinco recuperaciones y acertó en las cinco. Retiró 15 medidas que incluían nueve aciertos y dos errores grandes. Gran parte de la reducción del error global se debe a qué casos se aceptaron.

Con 30.000 remuestreos bayesianos por mano, el intervalo central del 95 % de la diferencia de precisión respecto al 196 fue de +0,68 a +7,83 puntos porcentuales. El de cobertura fue de −2,47 a −0,09 puntos y el de error absoluto medio de −0,0915 a −0,0142 s. Son intervalos de las políticas completas, cada una con su selección. Se conservaron las repeticiones por mano y los tres grupos de simulación. El [protocolo de promoción](Resultado.json) falló en cobertura, aciertos y ausencia de falsos. La meta adicional de 30 % de cobertura también quedó pendiente.

### Qué pasó con el único falso positivo

El [control](Caso.json) de la mano simulada 10300048 tenía tres dedos visibles, guante, giro y cámara con ajuste automático. La recuperación se detuvo al **89,65 %**. La toma emparejada sí cruzó a 1,771 s y el 202 estimó 1,758 s. Para el control informó 1,603 s pese a que no hubo cruce. El anuncio retrospectivo se realizó 9,87 s después de la retirada real.

La decisión se heredó del 190. El filtro para admisiones nuevas exige una puntuación de cruce superior a 3,8. Este caso obtuvo 3,66. El veto a decisiones heredadas solo evaluó el riesgo de un error de fecha grande y lo dejó pasar. Son puntuaciones internas, no probabilidades. Entre las 154 emisiones heredadas, siete estaban por debajo del límite de cruce para casos nuevos. Seis eran aciertos y una era el falso. La auditoría identifica una asimetría del lector. No se cambió el umbral después de ver el resultado.

## Cuándo acertó el 202

| Duración simulada | Recuperaciones | Medidas | Aciertos | Error absoluto medio |
|---|---:|---:|---:|---:|
| Menos de 3 s | 130 | 61 | 56 | 0,176 s |
| 3 a menos de 6 s | 158 | 33 | 31 | 0,283 s |
| 6 a menos de 8 s | 480 | 61 | 59 | 0,186 s |
| Desde 8 s | 96 | 3 | 2 | 0,339 s |

Se usan los tiempos internos para puntuar. La salida individual agrupa el resultado desde 8 s. El error medio absoluto del inicio fue de 0,012 s. Los diez errores de medio segundo o más persistieron al sustituir la retirada por la real manteniendo fijo el final reconstruido.

En el reto lento específico, incluido dentro de los 480 casos de 6–8 s, el 202 acertó 54 de 55 cifras y el 196 acertó 52 de 57. El 202 solo midió 55 de las 384 recuperaciones del reto. Con contraste base obtuvo seis cifras de 192 y acertó las seis. Con contraste aumentado obtuvo 49 de 192 y acertó 48. Esos grupos también difieren en exposición. No permiten atribuir por sí solos la diferencia a una única causa.

## Resultados de los cinco ciclos

1. **198, seguimiento.** Al anclar las ventanas a la primera vista del tejido, los adelantos por iluminación pasaron de 24 a cero en las 24 parejas históricas comparables. Los 114 ensayos de sustitución del futuro dejaron intactos los valores previos. En 48 parejas con movimiento conocido, la discrepancia mediana del centro bajó de 1,26 a 1,04 píxeles. [Geometría y límites del seguimiento](registro/README.md).
2. **199, señales débiles.** En el reto lento, la integración adaptativa elevó el error medio de la fecha interna en 0,026 s promediando los dos tipos de reloj. El intervalo descriptivo por mano de −0,006 a +0,055 s incluye cero. El componente no demostró una mejora uniforme.
3. **200, forma individual.** Con integración adaptativa y cuatro distribuciones temporales, en el reto lento el sesgo cerca de 6 s bajó de +0,404 a +0,139 s frente al reloj simple. Cerca de 8 s pasó de −0,258 a −0,212 s. El error absoluto medio de todas las fechas internas del reto aumentó de 0,445 a 0,492 s. Corregir el sesgo de los extremos no bastó para mejorar el conjunto.
4. **201, confianza.** Cuatro GPU NVIDIA L4 entrenaron ocho redes en 25.600 pasos. Las 15.320 predicciones de selección respetaron el orden entre confianza de acierto a medio segundo, a un segundo y de cruce. El promedio de las redes redujo el error cuadrático de probabilidad de cruce en el reto lento a 0,0829 frente a 0,0863 del reloj simple. [Auditoría del entrenamiento](nube/README.md).
5. **202, decisión.** El veto redujo los errores grandes a costa de retirar mediciones válidas. Las [49 relecturas directas de MP4](Relectura.json) incluyeron todos los cambios de admisión frente al 190. Coincidieron las decisiones por lote y por archivo, con diferencias de tiempo inferiores a una millonésima de segundo.

## Transferencia y prueba de la alternativa de Gemini Neon

Se probaron [192 videos de otras 48 manos](Integridad-transferencia.json). Las curvas lognormal y de Gompertz compartían mano y T90 entre 4 y 9 s. El 196 acertó 22 de 25 cifras y el 202 acertó **25 de 27**, con cobertura del 28,1 % y cero falsos en 96 controles. Hubo diez aciertos en 11 medidas lognormales y 15 en 16 de Gompertz. En 12 de las 45 manos con ambas recuperaciones registradas, las fechas internas de la red difirieron al menos medio segundo según la curva. Persiste sensibilidad a la forma.

El [modelo de riesgo por ventana](hazard200.py) sugerido por [Gemini Neon](Neon.md) se evaluó con ambos registros. Sobre las mismas 92 recuperaciones disponibles, el anclaje de 198 redujo su error interno de 0,682 a 0,631 s. Al exigir confirmación se aceptaron solo cuatro de 96 y se acertaron dos, sin falsos en 96 controles. La vía queda como experimento. El 202 sigue siendo retrospectivo. La curva de probabilidad en el visor no representa el porcentaje físico de color recuperado.

En los 192 videos históricos de 185 el 202 acertó las 17 cifras emitidas. En los 1.920 del 197 acertó 159 de 184. No hubo falsos en esos dos bancos históricos. No se suman al examen independiente.

## Siguiente decisión

Priorizaría separar la evidencia de que el cruce ocurrió de la confianza en su fecha también en los casos heredados. Probaría pares casi idénticos que se detengan entre 88 y 90 % o continúen lentamente, midiendo cuántos aciertos se pierden por cada falso evitado. Haría la selección en desarrollo y reservaría nuevas manos para examinarla. Antes de modificar la aplicación se necesitan pruebas con videos reales autorizados y una referencia externa.

El [registro de cómputo](nube/Nube.json) estima 0,37 USD en esta ronda con espera y 23,88 USD acumulados desde el ciclo 77 sobre el límite de 100 USD. No es la factura conciliada. Se verificó la retirada de los recursos temporales y la restauración de los servicios y permisos previos.
