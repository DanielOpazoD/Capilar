# Decisión única para el examen 514

Se fija la regla tras el desarrollo y antes de cruzar el examen con las etiquetas. Se compara con 496 en el mismo banco. El objetivo es aumentar las respuestas útiles sin errores nuevos de activación o de lado de ocho segundos. Las condiciones conjuntas están en [Plan514.md](Plan514.md).

## Ramas del lector

* Si existe una cifra entre 7,5 y menos de 8 s, [513](Revision513.md) puede reemplazarla por ≥8 s cuando hay déficit a los ocho, cierre posterior sostenido, acuerdo con la proyección óptica y baja dispersión de los relojes. Se mantienen todas las demás respuestas.
* Ante una abstención, [510](Instante510.md) calcula hipótesis del T90 hasta los 8 s. Se exigen seguimiento y celdas persistentes, corroboración posterior del pronóstico y apoyo de llegada por la red [512](Red512.md). Una cifra nueva se limita al tramo estimado hasta 6,5 s y requiere que la curva regional cruce cerca de esa hipótesis y estabilice su color. Se entrega el tiempo fijado de antemano.
* Un aviso exige hipótesis óptica entre 8 y 9,5 s, baja incertidumbre óptica y corroboración. Hay dos vías. La primera exige alta evidencia de lado por el modelo óptico y de recuperación por dos lectores. La segunda exige concordancia de dos relojes neuronales y confirmación de llegada reforzada cuando la evidencia óptica de lado es débil. En ambas se rechaza un conflicto con la velocidad de recuperación o dispersión alta entre estimaciones.
* Las revisiones y nuevas decisiones se emiten a los 9,9 s desde la retirada estimada. Una hipótesis del T90 no constituye una medición por sí sola. La confirmación examina muestras posteriores y no refecha la curva. Los tiempos internos superiores a ocho se muestran solo como diagnóstico de laboratorio. Nunca se entregan como resultado puntual del lector.

## Desarrollo y sesgo de selección

Se ensayaron alternativas con 3.240 archivos de 360 manos, sin usar las tres series de examen 514. De ellos, 224 manos de 490 y 496 también participaron en el entrenamiento o selección de 512. Las otras 136 manos pertenecen a 502, 508 y las ocho de desarrollo de 514. Todos los datos utilizados para definir reglas cuentan como desarrollo. El [informe](Desarrollo514.json) separa estas etapas.

| Desarrollo | Aciertos 496 | Aciertos 514 | Respuestas añadidas | Cifras revisadas |
|---|---:|---:|---:|---:|
| 490 y 496 | 125 | 150 | 14 | 11 |
| 502 y 508 | 90 | 102 | 11 | 1 |
| Ocho manos nuevas | 4 | 4 | 0 | 0 |

Se agregaron 23 avisos correctos y dos cifras con error medio de 0,257 s y se corrigieron doce cifras cortas. Ningún error nuevo en esta exploración. La segunda vía de aviso se incorporó después de estudiar los errores históricos y suma ocho de esos avisos. El resultado de las ocho manos nuevas aconseja cautela. El material de desarrollo no demuestra generalización. Las comparaciones al retirar etapas son explicativas.

La política se aplica por toma. Las pruebas comprueban que ocultar identificadores y desenlaces no modifica las decisiones. Se informará cuántas veces la compresión mantiene indistinguibles a dos gemelos. La lectura de un paciente real nunca tendría acceso a una versión alternativa de su propia recuperación.
