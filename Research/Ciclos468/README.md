# Capilar 468–472 · ¿Se recuperó el tejido que se comprimió?

[Panel de resultados](Capilar472.html) · [Visor por zonas](Relojes469.html) · [Lecturas individuales](Comparacion472.csv) · [Reproducción y entrenamiento](Reproducir.md)

**Se conserva 460 como referencia experimental histórica y 466S como comparador de la ronda.** El lector original 472 añadió un falso positivo. La revisión 472R se diseñó después de ese hallazgo y debe juzgarse en las manos posteriores. No se modificaron el lector del iPhone, el corte del 90 % ni la reserva 2.1.5. Todos los resultados corresponden a simulación.

## Qué se midió

El reloj se inicia con la retirada estimada del operador y el objetivo es el primer cruce programado del 90 %. El análisis es retrospectivo. Las 19 muestras regionales llegan a 9,5 s y la decisión puede utilizar hasta 9,9 s desde la retirada estimada. El tiempo de procesamiento del archivo se mide aparte. No se presupone que el ojo humano se detenga al mismo porcentaje.

Una cifra es evaluable si el episodio realmente alcanza el 90 % antes de 8 s y la salida es una cifra válida. Acierto significa error absoluto inferior a 0,5 s. La cobertura incluye las abstenciones en el denominador. El error absoluto medio (MAE) solo incluye las cifras evaluables. Si el cruce ocurre a partir de 8 s, solo se evalúa la categoría prolongada. Un falso positivo (FP) es una salida en un control o una decisión emitida antes del cruce verdadero. Se registran aparte las confusiones de lado en 8 s. Una cifra pequeña de FP no protege frente a esos errores.

## Los cinco experimentos

1. **[468, huella y deformación](Superficie468.md).** En la toma RGB de cada una de las primeras 48 manos, el error de seguimiento bajó de 0,216 a 0,186 píxeles. Cuando la huella era identificable, el error del centro bajó de 2,401 a 1,205 píxeles, con 39 mejoras y cinco retrocesos. Otras cuatro manos carecían de registro inicial válido. La mayor área explica gran parte del tejido adicional captado. El nuevo centroide se auditó y la malla alimentó los relojes regionales. El perfil de la red sigue anclado en el registro afín anterior.
2. **[469, relojes regionales](Relojes469.md).** Se corrigió el cambio de color usando testigos de la falange y se contrastaron 37 zonas. En 67 recuperaciones históricas con ambas lecturas el MAE pasó de 0,689 a 0,558 s. La regla de estabilidad más estricta solo aceptó 11 de 216 recuperaciones y las 11 eran RGB. Por eso las regiones aportan evidencia complementaria.
3. **[470, iluminación local](Diagnostico470.json).** Dos perturbaciones artificiales se aplicaron a los perfiles de 432 archivos, manteniendo fijas las etiquetas y los testigos. La variación media absoluta de la puntuación de cruce fue 0,144 y 0,207 en la red de referencia, 0,110 y 0,187 al entrenar con perturbaciones, y 0,102 y 0,173 al combinar ambos objetivos. En el último modelo 66 y 103 puntuaciones cruzaron el umbral exploratorio de 0,5. Estos cambios son de una salida interna y no equivalen a decisiones finales.
4. **[471, frontera de 8 s](train471.py).** En 90 recuperaciones desde 7 s de la prueba principal, el área bajo la curva ROC para separar las de 8 s o más pasó de 0,520 en el detector temporal 464 a 0,651 en el conjunto espacial. La variante entrenada con iluminación obtuvo 0,685. Para distinguir cruces de detenciones entre 288 episodios con blanqueamiento, el detector previo fue mejor, 0,898 frente a 0,877. Las redes aportan información diferente. No hay evidencia suficiente para convertir sus puntuaciones en probabilidades clínicas.
5. **[472, evaluación pareada](Banco472.md).** Cada mano aporta una recuperación, una detención al 89 o 89,5 % y un control sin blanqueamiento del objetivo. Los tres formatos de cada escena cuentan como archivos correlacionados. El vecino puede cambiar de color en los controles. Las primeras 48 manos incluyen 32 con guante y 36 con cambio en otro dedo. La prueba no cubre toda la diversidad de cámaras, reflejos especulares y anatomías reales.

## Por qué falló la primera versión

[Decisión sellada](Decision472.md) · [Informe](Resultados472.json) · [Lecturas](Evaluacion472.csv)

| 48 manos, 432 archivos | Cifras / 108 | Aciertos | MAE | FP / 288 | Error de lado |
|---|---:|---:|---:|---:|---:|
| 460 | 41 | 26 | 0,463 s | 5 | 6 |
| 466 | 41 | 27 | 0,412 s | 4 | 6 |
| 466S | 41 | 26 | 0,465 s | 4 | 6 |
| 472 | 41 | 28 | 0,383 s | 5 | 6 |
| 472T, sin nuevas lecturas | 41 | 28 | 0,383 s | 4 | 6 |
| 472R, retrospectivo | 44 | 30 | 0,381 s | 4 | 6 |

Entre 6 y menos de 8 s, 472 conservó las 33 cifras de 90 posibles y subió de 19 a 21 aciertos frente a 466S. El MAE descendió de 0,493 a 0,392 s. Al remuestrear por mano, el intervalo del 95 % de la diferencia de MAE en las cifras comunes fue de −0,157 a −0,044 s. El de aciertos fue de 0 a 5. En el conjunto completo, solo 6 de 36 recuperaciones prolongadas se clasificaron correctamente como tales.

El FP nuevo ocurrió con RGB conservado, guante y un vecino que cambia de color en la mano 31028052. No hubo blanqueamiento del objetivo. Las regiones y la red espacial produjeron 6,35 y 6,84 s. La red temporal 464 dio al cruce una puntuación de solo 0,224. La concordancia de dos cálculos sobre los mismos píxeles puede reforzar una equivocación. No está demostrado que el vecino sea la única causa del error.

En el otro extremo, con compresión fuerte, nueve de 30 recuperaciones lentas tenían los mismos píxeles que su detención emparejada hasta el T90. En cuatro la igualdad persistió al menos 0,5 s más. El video de una recuperación de 6,27 s fue idéntico incluso como archivo a su control al 89,5 %. El lector se abstuvo en ambos. El formato impone un límite que un algoritmo de análisis de esos mismos bytes no puede eliminar. [Auditoría de colisiones](Colisiones472.json)

## Qué se cambió y cómo se volvió a probar

La [revisión 472R](DecisionRevision472.md) exige corroboración de dos detectores históricos antes de abrir una medición regional. Tres estimaciones votan sobre el lado de 8 s. El tiempo nuevo combina el reloj temporal histórico con la malla y la red espacial. Las 48 manos iniciales influyeron en el diseño y se excluyen de la prueba independiente de esta revisión.

[Primera ampliación](Contraste472.json) · [Criterio final](DecisionConfirmacion472.md) · [Confirmación y resumen](Verificacion472.json)

| Rellenos de 6 a menos de 8 s | Cifras 466S → 472R | Aciertos 466S → 472R | MAE 466S → 472R |
|---|---:|---:|---:|
| Ampliación de 16 manos, 30 archivos lentos | 11 → 12 | 7 → 7 | 0,436 → 0,450 s |
| Confirmación de 24 manos, 45 archivos lentos | 21 → 21 | 15 → 18 | 0,349 → 0,305 s |
| Ambas, 75 archivos lentos | 32 → 33 | 22 → 25 | 0,379 → 0,357 s |
| RGB conservado, 25 | 16 → 19 | 13 → 17 | 0,304 → 0,291 s |
| Compresión moderada, 25 | 10 → 10 | 6 → 7 | 0,405 → 0,370 s |
| Compresión fuerte, 25 | 6 → 4 | 3 → 1 | 0,534 → 0,642 s |

**La ganancia es pequeña y depende del formato.** La cobertura lenta pasó de 42,7 % a 44,0 %. De las 33 cifras de 472R, 25 quedaron a menos de medio segundo (75,8 %). Esto representa un tercio de los 75 archivos elegibles. Se ganaron seis aciertos y se perdieron tres respecto de 466S. El MAE de las 30 cifras comunes pasó de 0,400 a 0,372 s. El intervalo del 95 % del cambio pareado por mano fue de −0,098 a +0,046 s. Para los aciertos fue de −3 a +9. Ambos incluyen cero. Se ensayaron 25 manos lentas distintas en tres formatos.

| Todas las 40 manos posteriores, 360 archivos | Cifras / 90 | Aciertos / 90 | MAE | FP / 240 | Error de lado |
|---|---:|---:|---:|---:|---:|
| 460 | 39 | 27 | 0,390 s | 3 | 8 |
| 466S | 40 | 28 | 0,384 s | 3 | 9 |
| 472R | 41 | 30 | 0,366 s | 2 | 9 |

Los dos FP fueron detenciones al 89,5 % bajo compresión fuerte. No hubo FP nuevos por archivo frente a ninguna de las cinco referencias. Se registraron 306 abstenciones entre los 360 archivos, incluidos los controles. Hubo dos clasificaciones prolongadas correctas de 30, ocho episodios prolongados recibieron una cifra menor de 8 s y 20 quedaron sin resolver. La novena confusión de lado fue un tiempo de 5,87 s clasificado como prolongado. Las nueve estaban presentes en 466S. Una era nueva frente a 460, con referencia de 8,27 s y lectura de 7,63 s. En la primera ampliación los aciertos globales bajaron de 10 a 9. Estos resultados impiden promover 472R con los criterios fijados.

En el total exploratorio de 88 manos, 792 archivos, 472R obtuvo 69 cifras y 48 aciertos en 165 archivos lentos frente a 65 y 41 de 466S. El MAE pasó de 0,437 a 0,375 s. Los FP totales bajaron de siete a seis en 528 controles. Este conjunto incluye los casos utilizados para diseñar la revisión y sobreestima la ganancia independiente observada.

## Decisión de ingeniería

Conservar el seguimiento y los relojes por zona como herramientas de análisis. En una próxima ronda, priorizar un ensayo pareado de la misma captura directa y su copia comprimida, con un canal de evidencia de contacto que compruebe el blanqueamiento del objetivo antes de interpretar la recuperación. Evaluar la frontera de 8 s separando evidencia de cruce y duración, con especial atención a los tres sujetos simulados que explican las ocho subestimaciones prolongadas. El RGB conservado del simulador no equivale a una captura real del iPhone. Falta contrastar estas hipótesis con material real autorizado y una referencia temporal independiente.
