# Capilar 378–382 · ¿Cuándo creer que el pulpejo volvió al 90 %?

[Abrir el laboratorio](Capilar382.html) · [Protocolo](Plan.md) · [Decisión previa a la prueba](Decision380.md) · [Reproducción](Reproducir.md) · [Resultados](Resultados382.json) · [Por intento](Evaluacion382.csv) · [Alertas](Alertas382.csv)

**Decisión. Mantener 376 como base experimental.** El candidato 382 dio cinco aciertos puntuales más y eliminó tres falsas alarmas, sin añadir ninguna frente a 376. La cobertura total mejoró en una sola cifra. En la réplica reaparecieron errores ausentes en referencias más antiguas. El conjunto no superó todos los criterios establecidos antes de la apertura. No se modificó la app, el modelo de referencia ni la reserva 2.1.5. La prueba es retrospectiva y simulada, sin validación clínica.

## Resultado en las 140 manos simuladas nuevas

Las 420 recuperaciones incluyen 64 menores de 6 s, 194 de 6 a menos de 8 s y 162 de al menos 8 s. Los 420 controles comprenden 160 casos sin recuperación y 260 detenciones antes del 90 %. Hay 840 intentos y 839 MP4 distintos. No se excluyeron abandonos del seguimiento, rechazos ni archivos coincidentes. No hubo coincidencias de identificador, semilla o archivo con los 6.104 intentos de desarrollo.

| Indicador conjunto, incluidos los casos de estrés | 376 | 382 |
|---|---:|---:|
| Recuperaciones con cifra tras el cruce | 68/420 (16,2 %) | 69/420 (16,4 %) |
| Cifras correctas en todas las recuperaciones | 32/420 (7,6 %) | 37/420 (8,8 %) |
| Aciertos entre cifras posteriores al cruce | 32/68 (47,1 %) | 37/69 (53,6 %) |
| Error absoluto medio entre esas cifras | 0,752 s | 0,624 s |
| Errores de al menos un segundo | 16 | 15 |
| Falsas alarmas en controles | 12/420 (2,86 %) | 9/420 (2,14 %) |
| Confirmaciones anteriores al cruce | 0 | 0 |
| Recuperaciones ≥8 s clasificadas correctamente | 0/162 | 0/162 |
| Recuperaciones ≥8 s subestimadas | 13 | 12 |

Se mide desde el comienzo de la retirada. Una cifra acertada exige cruce real del 90 % simulado, error absoluto inferior a 0,5 s y lado correcto de 8 s. La salida ≥8 s basta cuando se confirma un cruce prolongado. Una detención antes de ese nivel sigue siendo un control. Se excluyen los falsos positivos del cálculo de error temporal porque carecen de T90. Los porcentajes describen esta mezcla artificial de dificultades.

| Tramo | Cifras 376 → 382 | Aciertos 376 → 382 | Error medio 376 → 382 |
|---|---:|---:|---:|
| Menos de 6 s, 64 intentos | 23 → 24 | 15 → 18 | 0,541 → 0,389 s |
| 6 a menos de 8 s, 194 | 32 → 33 | 17 → 19 | 0,566 → 0,527 s |
| Desde 6 s, 356 | 45 → 45 | 17 → 19 | 0,860 → 0,750 s |

En 382, de las 162 recuperaciones de 8 s o más quedaron 150 sin respuesta. Las otras 12 recibieron una cifra demasiado corta. Esta es la limitación de mayor importancia. El tiempo transcurrido por sí solo no permite decidir si hubo recuperación.

## Prueba principal y criterio de cambio

Se reservó el análisis primario a las recuperaciones de 6 s o más de las primeras 40 manos. Los 100 pares con luz descendente forman una prueba de estrés independiente. Los videos de cada mano están relacionados.

| Serie | Cifras lentas | Aciertos lentos | Error medio lento | Falsas alarmas en controles |
|---|---:|---:|---:|---:|
| Primera, 20 manos | 10 → 10 | 8 → 8 | 0,326 → 0,275 s | 0 → 0 |
| Réplica, 20 manos | 13 → 14 | 1 → 2 | 1,615 → 1,432 s | 6 → 5 |
| Principal, ambas | 23 → 24 | 9 → 10 | 1,055 → 0,950 s | 6 → 5 |
| Estrés, 100 manos | 22 → 21 | 8 → 9 | 0,657 → 0,521 s | 6 → 4 |

En las 23 cifras lentas comunes de la principal, el error bajó de 1,055 a 0,980 s. En las 21 comunes del estrés bajó de 0,572 a 0,521 s. En la principal, los intervalos percentiles del 95 % de 10.000 remuestreos estratificados por mano fueron de 0 a 3 cifras adicionales y de 0 a 3 aciertos adicionales. El cambio del error medio entre cifras emitidas fue de −0,207 a −0,009 s. La ganancia de cobertura depende de una única trayectoria. La réplica combina curvas dobles, iluminación espacial, movimiento y otra distribución de compresión. Estas diferencias impiden atribuir su peor resultado a una sola causa.

Las nueve falsas alarmas finales fueron detenciones. Ocho ocurrieron con luz descendente. En la mano 29802005, detenida al 89,5 %, 376 ya daba una cifra y 382 la mantuvo con probabilidad de cruce de 0,919 pese al error. Las versiones 334R, 364 y 370R se abstenían. La réplica también sumó tres subestimaciones frente a 334R y dos frente a 364. Frente a 376, ningún archivo añadió una falsa alarma ni un error de categoría. No se reajustó la regla ni se sustituyó el conjunto por el grupo que mejor rindió en una parte de la prueba.

## Qué se probó en los cinco ciclos

1. **378.** Se estimó el cambio común de iluminación a partir del exterior y la falange. Se conservaron 13 zonas del pulpejo. El método actual no reconstruye un campo de luz independiente por píxel. [Método y limitaciones](Luz378.md).
2. **379.** Se entrenaron 16 redes temporales en cuatro familias, con o sin las variables de iluminación y con o sin ponderación adicional de errores previos. Se usaron 4.574 perfiles de entrenamiento, 414 para elegir la época y 416 para calibrar. [Modelo, pérdida y ejecución](nube/README.md).
3. **380.** Se separaron ausencia, detención y cruce. El tiempo se predijo condicionado al cruce. El lector integra esas probabilidades con el respaldo espacial y los relojes anteriores. [Reglas](politica380.py) · [Calibración](Calibracion380.json).
4. **381.** Se analizó el inicio en 2.540 recortes de 420 videos simulados previos. En la comparación, 216 de 220 inicios quedaron a menos de 0,1 s, con 0 detecciones en 440 recortes sin retirada. A 15 cuadros por segundo fueron 215 de 220. La comprobación de color no confirmó ninguno de los siete finales presentes en los recortes extendidos. En la grabación real de 3,602 s hay un posible inicio entre 1,702 y 1,735 s del video. Quedan 1,90 s y solo una de seis observaciones tiene visibilidad suficiente. Sin T90 y sin referencia independiente. [Estudio de videos cortos](Cortos381.md).
5. **382.** Se fijó la política antes de puntuar las manos nuevas. Se comprobaron las 44 relecturas seleccionadas desde los MP4, incluidos todos los cambios de emisión o categoría frente a 376. Coincidieron con la evaluación por lotes con una diferencia máxima inferior a una millonésima de segundo. [Sello](Sello382.json) · [Relecturas](Paridad382.json).

## Qué aprendimos sobre el color y la cámara

En las 64 trayectorias lentas de la principal, 16 tuvieron una respuesta en alguna de cuatro luces y ninguna en todas. Entre las 62 con cuatro perfiles, a los 9 s la dispersión media entre luces de la estimación de color fue de 1,89 puntos porcentuales con la red de 376 y 1,96 con el conjunto. El error medio de ese color fue 1,62 y 1,63 puntos respectivamente. La mejora de tiempo no demostró una reconstrucción de color más estable.

En los 100 pares de estrés se varió si una curva alcanzaba el objetivo o se detenía. El conjunto asignó mayor probabilidad de cruce al caso recuperado en 92 pares. En 18 la diferencia absoluta fue menor de cinco puntos porcentuales. Hubo solo 8 pares con resultado útil en la recuperación y abstención en la detención, frente a 6 de 376. El orden relativo resulta prometedor, pero en la práctica se recibe una sola película. [Análisis pareado](Pares382.json).

La calibración global tampoco mejoró. En los 628 perfiles principales, la puntuación de Brier del conjunto pasó de 0,1089 a 0,1097 con el ajuste de temperatura. Un valor menor es mejor. El intervalo central nominal del 90 % cubrió 243/248 recuperaciones lentas con perfil y tuvo un ancho medio de 3,42 s. Es demasiado ancho para justificar por sí solo una cifra de alta precisión. La alternativa de iluminación local ordenó bien 94 pares de estrés, pero tuvo mayor error temporal condicional que la familia de referencia en ambas pruebas. [Probabilidades por familia](Probabilidad382.json).

### Una diferencia que el archivo perdió

En un análisis posterior se reconstituyó la mano 29804093. Una versión se recuperaba en 9,067 s y la otra se detenía al 89 %. Los flujos a la entrada del codificador diferían en 20.068 bytes. Se verificó cada huella y se recodificaron ambos flujos seis veces.

| CRF | 0 | 15 | 18 | 21 | 25 | 28 |
|---|---:|---:|---:|---:|---:|---:|
| Fotogramas decodificados con alguna diferencia | 43 | 41 | 40 | 41 | 36 | 0 |

Con CRF 28 los MP4 eran idénticos byte por byte. Ambas lecturas dieron la misma probabilidad de cruce de 0,384 y se abstuvieron. Con los otros ajustes sobrevivieron diferencias. Su mera presencia no acredita que permitan medir el tiempo. Este único par tampoco establece un nivel de compresión adecuado para el iPhone. [Registro de recodificación](Compresion382.json).

## Próxima prueba que priorizaría

Entrenar en ejemplos de la misma mano con recuperación y detención casi idénticas, usando la diferencia entre desenlaces como objetivo adicional. Reservar manos completas y cruzar por separado cinética, compresión, luz y movimiento. Medir cuánto cambia el error entre señal de cámara y archivo codificado de la misma toma. En el iPhone se necesitan capturas directas sincronizadas con el MOV y marcas independientes. Si la señal ya es indistinguible antes de la compresión, la prioridad pasa a ser la adquisición. Mantener los intentos indistinguibles en el denominador de cobertura.

## Recursos y comprobaciones

Cuatro tareas con una NVIDIA L4 cada una en dos regiones de Google Cloud Run. Las cuatro coincidieron durante unos 29 s. Se realizaron 27.200 pasos y 3.481.600 presentaciones, con repetición de ejemplos. Se enviaron el código necesario y tensores simulados. La grabación real se procesó localmente. El cómputo estimado fue de 0,172 USD por duración de ejecución y 0,190 USD incluyendo espera según la tarifa de referencia de la serie. Se desconoce el cargo definitivo, incluidos costes auxiliares y créditos. Se eliminaron los dos trabajos, el bucket y la cuenta temporal. Los servicios y las vinculaciones de cuentas de servicio volvieron al inventario inicial. [Registro de Google Cloud](nube/Nube.json).
