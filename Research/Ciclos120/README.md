# Capilar 120–124 · Más color recuperado, más tiempos tardíos

**Se mantiene el 85 como referencia de investigación.** El 124 midió 19 de 128 rellenos lentos frente a 11 del 85. Acertó 15 frente a 10. Aumentó la cobertura y disminuyó la proporción de cifras precisas. Mantuvo los mismos dos falsos del 85, uno de ellos ausente en el 82B. El [dictamen](r125/Dictamen.json) es negativo conforme al [plan previo](Protocolo.md). No se cambió el motor del iPhone ni de macOS. Los resultados corresponden a simulaciones sin validación clínica.

[Laboratorio interactivo con 32 MP4](Panel.html) · [Tablas](Tablas.md) · [Método y reproducción](Metodo.md) · [CSV principal](r125/Lecturas.csv) · [CSV de deriva](r125/LecturasDeriva.csv) · [CSV de luz y movimiento](r125/LecturasEstres.csv)

## Examen principal con 96 manos y 960 videos nuevos

Una cifra válida se emite en un video con recuperación y una vez producido el cruce del 90 %. El acierto requiere además un error absoluto inferior a 0,50 s. El reloj empieza con la retirada del dedo del operador. La decisión es retrospectiva, a los 9,9 s del inicio estimado para las nuevas aperturas. Se incluyen los perfiles ausentes en la cobertura. Los denominadores excluyen los controles cuando se mide cobertura y precisión.

| Indicador | 82B | 85 | 117 | 124 |
|---|---:|---:|---:|---:|
| Cifras válidas de 384 | 102 | 104 | 110 | 116 |
| Cobertura | 26,6 % | 27,1 % | 28,6 % | 30,2 % |
| Aciertos | 91 | 93 | 96 | 102 |
| Aciertos entre válidas | 89,2 % | 89,4 % | 87,3 % | 87,9 % |
| Error absoluto medio | 0,268 s | 0,259 s | 0,235 s | 0,228 s |
| Errores de al menos 1 s | 3 | 2 | 1 | 0 |
| Falsos en 576 controles | 1 | 2 | 2 | 2 |
| Cifras de 128 recuperaciones desde 6 s | 11 | 11 | 13 | 19 |
| Aciertos desde 6 s | 10 | 10 | 11 | 15 |
| Error medio desde 6 s | 0,238 s | 0,259 s | 0,217 s | 0,261 s |

En las 104 cifras comunes al 85 y al 124 el error medio disminuyó 0,043 s. Tres errores pasaron a aciertos y tres aciertos pasaron a errores. Las doce aperturas adicionales frente al 85 dieron nueve aciertos. El intervalo descriptivo del 95 % de la diferencia global del error medio, por remuestreo de manos, abarcó de −0,067 a +0,006 s. El cambio de cobertura en lentos fue de +6,25 puntos porcentuales con intervalo de +2,34 a +10,94. El de precisión entre lentos medidos fue de −11,96 puntos con intervalo de −25,96 a +4,17. Esta muestra no establece que el promedio vaya a mejorar de forma estable en nuevos videos.

## Dónde se gana y dónde falla

* **De 6 a menos de 8 s.** Pasamos de 9 a 12 cifras sobre 64 recuperaciones, con ocho aciertos en ambos casos. El 124 sobreestimó una recuperación de 7,362 s en 0,506 s. El criterio fue estricto incluso en este caso.
* **Entre 8 y 10 s.** Pasamos de dos a siete cifras sobre 64 y acertamos las siete. El banco llega hasta 9,5 s. En la mano 5500031, la versión con rebote dio 8,654 s frente a 8,613 s simulados. La versión sin rebote no produjo cifra. Se pueden comparar ambas tomas en la penúltima pareja de Confirmación.
* De las 109 abstenciones lentas, 97 fallaron algún requisito de señal, 10 no superaron la puntuación exigida y dos no tuvieron perfil. El rótulo de señal insuficiente combina varias reglas, por lo que no prueba que falte información en la imagen.
* Con guante aumentaron las cifras de 43 a 48 y los aciertos de 42 a 47. Sin guante subieron de 61 a 68 y de 51 a 55. Hubo un falso en cada grupo. Las dos detenciones aceptadas por error tenían un déficit límite entre 10,5 y 11 %. La mano 5500048 fue el falso adicional respecto del 82B. [Errores por caso](r125/Errores.json).

| Prueba separada | Cifras 85 → 124 | Aciertos 85 → 124 | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|
| Deriva, 192 videos | 6 → 8 | 4 → 6 | 0,325 → 0,404 s | 0 → 2 | 0 → 0 |
| Luz y movimiento, 768 videos | 81 → 88 | 70 → 76 | 0,287 → 0,283 s | 3 → 1 | 0 → 0 |

En deriva, los dos errores grandes fueron en los originales de las parejas, sin la perturbación añadida. Un tiempo de 7,27 s recibió 8,33 s y otro de 6,61 s recibió 7,72 s. En las dos versiones con deriva se retiró la cifra. No podemos adjudicar esos errores grandes al cambio cromático artificial.

## El sesgo más relevante

El 124 usa la fecha propuesta para elegir cuánta evidencia exigir. En desarrollo, la exigencia bajó de 3,46 a 1,97 unidades de puntuación al pasar de una estimación de menos de 7,7 s a una de 7,7 s o más. Una sobreestimación puede facilitar que una cifra quede admitida.

En los tres bancos juntos, las 13 aperturas lentas propias del 124 frente al 117 entraron en la banda más tardía. Doce sobreestimaron el tiempo y doce no superaban el corte de la banda anterior. De las nueve con tiempo verdadero entre 6 y 8 s, todas sobreestimaron y sólo tres acertaron. El sesgo medio de esas nueve fue de +0,65 s. Hay versiones repetidas de una misma mano. Es un hallazgo posterior que requiere réplica. [Casos y márgenes](r125/Aperturas.json).

## ¿Aprendimos a reconstruir el tejido?

En 5.226 ventanas del examen principal cercanas al 90 % simulado, el error absoluto medio del RGB residual bajó de 1,170 niveles del 116 a 0,779 del 122, aproximadamente un tercio. La fracción común de la energía del error bajó del 85,4 % al 68,7 %. El error común absoluto pasó de 1,095 a 0,698 niveles. Las dos familias con memoria temporal obtuvieron **0,723 y 0,707** en el examen principal, frente a 1,026 y 1,010 sin memoria. [Color y cobertura por grupo](r125/Color.json).

El selector histórico eligió promediar el color reconstruido en la combinación final. Comparar los [cinco controles](r125/Aporte.json) sobre todas las recuperaciones lentas con perfil dio 55 aciertos internos con las zonas en su posición y 56 con las posiciones permutadas. Aquí se cuentan incluso las fechas que el programa habría descartado. No se probó un beneficio independiente de las coordenadas en esa última etapa.

La banda de color con objetivo del 90 % cubrió simultáneamente todas las ventanas y canales disponibles en 85 de 96 manos. La de déficit global cubrió 88 de 96, con semiancho mediano de 43,2 puntos porcentuales. Ningún lento tuvo su límite superior de déficit por debajo del 10 %. La banda conjunta sería demasiado ancha para usarla como prueba única de cruce.

Al alterar sólo los descriptores de entrada del 122 en el antiguo 119, un cambio común de verde movió la fecha interna de los lentos 0,406 s en promedio. Con signos opuestos de igual energía total fueron 0,143 s y con el cambio concentrado en el centro, 0,076 s. La intervención común cambió dos admisiones finales y perdió un acierto sin agregar falsos. Es una prueba de sensibilidad sobre descriptores con el resto de lectores fijos. [Perturbación](r122/Perturbacion.json) · [Control 116](r122/Control116.json) · [Decisiones](r124/Sensibilidad.json).

## Decisión siguiente

Primero separaría la decisión de que ocurrió el cruce del cálculo de su fecha. En manos nuevas compararía un corte único con la regla por bandas y mantendría fija la reconstrucción de color. Después variaría por separado la referencia común de iluminación y el veto de admisiones heredadas, siguiendo la [revisión final de Gemini Neon](r124/Neon.md). Exigiría que el beneficio persista en 6–8 s y en versiones con y sin rebote. El examen actual se conserva cerrado.

## Auditoría de ejecución

Se volvió a ejecutar cada uno de los 960 videos principales desde el MP4 individual. No cambió ninguna decisión de emitir o abstenerse de los cuatro lectores. La diferencia máxima de fecha fue inferior a 0,000001 s. Esta prueba comprueba la reproducibilidad del código. [Relectura completa](r125/RelecturaTotal.json) · [Cierre del lector antes del examen](r125/Sello.json).

## Recursos

Se entrenaron doce redes de 132.173 parámetros con 36.000 pasos y 3.456.000 presentaciones de perfiles. Google Cloud alcanzó seis L4 simultáneas durante 113 s. El coste con esperas y compilación se estima en USD 0,75 y el acumulado desde el ciclo 77 en USD 16,56 del límite de USD 100. No se verificaron la factura ni el saldo de créditos. Se eliminaron los recursos temporales y se restablecieron los servicios y permisos. [Auditoría de nube](Nube.json).
