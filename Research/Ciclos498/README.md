# Capilar 498–502 · Cuánto se puede recuperar cerca de ocho segundos

**Mantengo 496 como referencia experimental.** El nuevo lector acertó en dos recuperaciones adicionales de 8 a 8,5 s. Perdió dos aciertos justo por debajo de ocho y añadió tres avisos de prolongación incorrectos. Los controles con falso positivo fueron los mismos tres archivos. El balance no cumple los [criterios fijados](Plan502.md).

[Abrir el panel interactivo](Capilar502.html) · [Comparar todas las tomas](Comparacion502.csv) · [Examinar errores y cambios](Revision502.csv) · [Reproducir](Reproducir.md)

## Pregunta y comparación

El T90 de referencia es el primer cuadro con 90 % de recuperación programada en 13 regiones del pulpejo, contado desde que el operador comienza a retirarse. Por debajo de 8 s se exige una cifra con error absoluto inferior a 0,5 s. A partir de 8 s solo se acepta el aviso ≥8 s. La decisión puede revisar hasta 9,9 s desde la retirada detectada. Avisar que es prolongado exige comprobar que el tejido alcanzó el 90 %. Una detención en 89 o 89,5 % exige abstención.

El [banco](Banco502.md) incluyó ocho manos de desarrollo y 64 nuevas de evaluación, con tres codificaciones por mano y desenlace. Se midieron las mismas 192 recuperaciones y 384 controles en ambos lectores. La franja principal contiene 24 manos con tres codificaciones cada una. Todas las manos son simuladas. Nueve tomas de una mano con reposo oculto quedaron en los denominadores. Hay tres pares de archivos idénticos con etiquetas opuestas fuera de la franja principal. No se alteró la reserva 2.1.5.

| Indicador | 496 | 502 |
|---|---:|---:|
| Respuestas en 8–8,5 s | 7/72 (9,7 %) | 9/72 (12,5 %) |
| Avisos correctos en 8–8,5 s | 2/72 (2,8 %) | 4/72 (5,6 %) |
| Aciertos entre las respuestas en esa franja | 2/7 (28,6 %) | 4/9 (44,4 %) |
| Cifras equivocadamente inferiores a 8 s en esa franja | 5 | 5 |
| Aciertos entre 7,5 y menos de 8 s | 12/48 | 10/48 |
| Respuestas en todas las recuperaciones | 53/192 | 56/192 |
| Resultados útiles en todas las recuperaciones | 39/192 | 39/192 |
| Avisos de prolongación correctos entre todos los avisos | 9/10 (90,0 %) | 11/15 (73,3 %) |
| Confusiones de lado de ocho segundos | 8 | 11 |
| Error absoluto medio de las 34 cifras comparables | 0,288 s | 0,299 s |
| Falsos positivos en detenciones | 3/192 | 3/192 |
| Falsos positivos sin blanqueamiento | 0/192 | 0/192 |
| Emisiones anteriores al cruce programado | 0 | 0 |

El primer porcentaje de precisión solo considera recuperaciones verdaderas de 8 a 8,5 s. La fiabilidad de recibir un aviso ≥8 s en la mezcla completa se representa mejor por los 11 avisos correctos entre 15. No deben confundirse ambos indicadores. Se cuenta como falso positivo cualquier respuesta en un control o una emisión anterior al cruce físico. Si el lector espera hasta el final y asigna después el lado incorrecto, se cuenta como error de lado. Si se usa la palabra falso positivo para toda alerta de prolongación equivocada, esos errores **sí aumentaron, de uno a cuatro**.

## Dónde se gana y dónde se pierde

* Se recuperaron dos abstenciones en 8,27 y 8,47 s. Ambas son de la serie réplica en RGB sin pérdida. Los cuatro aciertos de 502 representan tres manos. En CRF 18 se mantuvo un acierto sobre 24 y en CRF 28 ambos lectores se abstuvieron en las 24 tomas. Ninguno acertó en las seis observaciones de 8,00 s exactos.
* Dos cifras correctas para 7,73 y 7,90 s se cambiaron por avisos de prolongación. Una abstención de 7,13 s también pasó a aviso. Los cinco adelantos de la franja objetivo siguieron presentes. Por tanto, el aumento procede de nuevas respuestas.
* De las 63 abstenciones en 8–8,5 s, 38 carecieron de corroboración de llegada, 11 de cierre óptico suficiente, 11 de seguimiento para la revisión y tres de apoyo temporal de la red. Se trata del primer motivo de salida de la regla, no de causas independientes.
* Al remuestrear 10.000 veces manos completas dentro de cada serie, el intervalo percentil del 95 % del cambio de rendimiento útil en la franja fue de 0 a +5,6 puntos porcentuales. El cambio de aciertos útiles globales estuvo entre −4 y +4 archivos. Las mejoras se concentran en dos manos y son compatibles con una ganancia nula. Los controles están correlacionados por mano. Observar cero activaciones nuevas no establece un riesgo poblacional nulo.

## Qué aportó cada ciclo

1. [498](Residual498.md) reconstruyó el déficit local a ocho segundos usando ventanas antes y después del límite, con una medida de ruido y desacuerdo.
2. [499](Errores499.md) revisó los 21 adelantos históricos. Corregir la retirada no resolvía ninguno. En 12 casos coincidían los cinco relojes en la misma conclusión equivocada.
3. [500](Red500.md) entrenó 16 redes con datos históricos en Google Cloud. En las 120 recuperaciones nuevas de 7,5 a 8,5 s el AUC para ordenar los dos lados mejoró de 0,667 a 0,750 frente a la red 494. El [análisis exploratorio](Separacion502.json) estima un intervalo de +0,009 a +0,162 para la diferencia, remuestreando 40 manos. En cambio, para separar llegadas de controles el AUC cambió de 0,934 a 0,938, con un intervalo para la diferencia que incluye cero. Estas puntuaciones miden orden y no garantizan una decisión acertada ni una probabilidad calibrada.
4. [501](Contrastes501.md) aisló movimiento, vecino y compresión en 768 películas históricas regeneradas. Con compresión intensa, solo 15 de 112 pares mostraron una diferencia local persistente en el T90. Medio segundo después fueron 50 y a 9,9 s desde la retirada, 80. Al conservar cualquiera de las cuatro ventanas en 8,5, 9, 9,5 y 9,9 s, la diferencia persistente se observó en 98 parejas. Es una medición experimental con acceso a ambos videos de cada par. El lector solo recibe una toma.
5. [502](Decision502.md) integró las comprobaciones y comparó con 496 bajo un [sello local](Sello502.json). Se releyeron [42 MP4](Paridad502.json) individualmente. Coincidieron el lado, la decisión de responder y el motivo. La discrepancia temporal máxima fue inferior a 0,000001 s.

## Qué conviene conservar

| Experimento sobre el mismo examen | Útiles en 8–8,5 s | Útiles globales | Errores de lado | FP en controles |
|---|---:|---:|---:|---:|
| 496 | 2 | 39 | 8 | 3 |
| 502 | 4 | 39 | 11 | 3 |
| 502 sin recuperar abstenciones | 2 | 37 | 10 | 3 |
| 502 sin cambiar el lado de cifras existentes | 4 | 41 | 9 | 3 |
| 502 sin filtro residual | 16 | 52 | 12 | 4 |
| 502 sin la nueva red | 4 | 38 | 12 | 3 |
| Retrasar toda cifra desde 7,5 s | 5 | 36 | 11 | 3 |

La [decisión registrada](Referencia502.json) conserva 496. Las variantes ayudan a entender el efecto de cada componente y no compiten por la promoción. Eliminar el filtro residual permitió 16 aciertos en la franja pero añadió un falso positivo. Mantener las cifras de 496 y revisar solo sus abstenciones merece una prueba independiente. Un aviso nuevo resultó incorrecto incluso en esa variante.

Priorizaría tres pruebas. Primero, entrenar el contraste entre llegada y detención con series temporales que conserven evidencia local intermitente. Segundo, comprobar que la misma región del pulpejo explica el avance en varias ventanas aun con cambios de compresión y cámara. Tercero, añadir un criterio específico de falsas alarmas ≥8 s en recuperaciones anteriores al límite, además de los controles. La nueva comparación requiere otras manos. Las simulaciones no establecen precisión clínica ni rendimiento en iPhone. La app de iPhone queda sin cambios. El trabajo se guardó en Git local.
