# Capilar 252–256 · Cómo reconocer el final de un relleno lento

[Panel interactivo](Panel.html) · [2.304 lecturas](Tomas.csv) · [Protocolo previo](Protocolo.md) · [Reproducción](Reproducir.md) · [Decisiones con Opus y Neon](Colaboracion.md)

**Mantengo el 244 como referencia de investigación.** Entre 672 recuperaciones lentas simuladas, el 256 entregó cuatro cifras más y sumó cuatro aciertos. El error absoluto medio subió de 0,2265 a 0,2346 s. En la confirmación ambas cifras adicionales se adelantaron más de medio segundo. No se introdujeron nuevas identidades de falso positivo frente al 244. Quedan fallos compartidos. La versión experimental no debe sustituir al lector de referencia con esta evidencia.

El objetivo sigue siendo el tiempo desde que comienza la retirada del operador hasta el 90 % de recuperación del color del pulpejo. La decisión se toma a los 9,9 s de la retirada estimada. El lector presenta «≥8 s» solo si admite un cruce en ese rango. En otros casos puede abstenerse. La recuperación programada en el simulador da la referencia temporal. Estos resultados no acreditan validez clínica ni precisión en videos de pacientes.

## Cuántos tiempos se obtienen y cuántos son correctos

La cobertura divide las cifras válidas por todas las recuperaciones, incluidas las que se quedaron sin seguimiento. La precisión temporal divide los aciertos con error absoluto <0,50 s por las cifras válidas. El error medio es el promedio de los errores absolutos en esas cifras. Un control con cifra o una decisión anterior al cruce real es un falso positivo (FP).

| Banco de 6 a <8 s | Lector | Cifras | Cobertura | Aciertos | Precisión | Error medio | Errores ≥1 s |
|---|---|---:|---:|---:|---:|---:|---:|
| Examen | 244 | 108/480 | 22,50 % | 96 | 88,89 % | 0,2202 s | 0 |
| Examen | 250 | 111/480 | 23,13 % | 99 | 89,19 % | 0,2291 s | 1 |
| Examen | 256 | 110/480 | 22,92 % | 99 | 90,00 % | 0,2213 s | 0 |
| Confirmación | 244 | 55/192 | 28,65 % | 47 | 85,45 % | 0,2389 s | 0 |
| Confirmación | 250 | 55/192 | 28,65 % | 48 | 87,27 % | 0,2395 s | 0 |
| Confirmación | 256 | 57/192 | 29,69 % | 48 | 84,21 % | 0,2602 s | 1 |

En las 163 mediciones lentas comunes de ambos bancos el error medio pasó de 0,22650 a 0,22621 s. Dos casos cruzaron el umbral de acierto al corregir 3,6 y 11,9 ms. Aun así, con un corte de 0,40 s cada versión acertó 135 de las 163. De las cuatro cifras nuevas, dos acertaron en el examen y las dos de confirmación fallaron. Su error medio conjunto fue de 0,575 s. [Sensibilidad al corte](Sensibilidad.json).

En el examen, el intervalo central del 95 % de la diferencia de error fue de −0,0015 a +0,0052 s. En la confirmación fue de +0,0026 a +0,0656 s. Se reponderaron 30.000 veces las manos dentro de cada banco. Las variantes de una misma mano se mantienen juntas. El intervalo solo caracteriza la variación de la muestra observada.

| Otros grupos | Cifras 244 → 256 | Aciertos 244 → 256 | Error medio 244 → 256 | FP 244 → 256 |
|---|---:|---:|---:|---:|
| Examen completo, 864 recuperaciones y 1.056 controles | 211 → 213 | 191 → 194 | 0,2098 → 0,2104 s | 1 → 1 |
| Reto lento, contraste base, 192 recuperaciones | 17 → 18 | 13 → 14 | 0,2883 → 0,2876 s | 0 → 0 |
| Reto lento, contraste alto, 192 recuperaciones | 81 → 82 | 74 → 76 | 0,2027 → 0,2036 s | 0 → 0 |
| Confirmación, 192 recuperaciones y 192 controles | 55 → 57 | 47 → 48 | 0,2389 → 0,2602 s | 0 → 0 |
| Archivo, 20.160 lecturas con variantes correlacionadas | 2.127 → 2.145 | 1.984 → 1.999 | 0,1998 → 0,2006 s | 3 → 3 |

Entre las 370 abstenciones lentas del examen, el primer motivo fue cruce incierto en 259, meseta sin confirmar en 38, margen óptico en 25, cola ambigua en 18, seguimiento insuficiente en 15, geometría en 11 y ausencia de registro en 4. Un caso puede fallar varias pruebas. En las 110 cifras aceptadas el lector consiguió 99 aciertos. Responder siempre siete segundos en ese mismo subconjunto habría acertado 57. [Resultados completos](Resultado.json).

## Dos falsos finales distintos

* **Archivo, detención al 89,42 %.** El 250 comunicó 7,60 s. El 256 se abstuvo tanto en ese control como en el video que sí cruzaba a los 7,64 s. La red nueva asignó 95,45 % de probabilidad de cruce al control y 96,98 % al cruce verdadero. La exigencia adicional de meseta evitó ambas admisiones. Sigue sin distinguir con seguridad esos desenlaces.
* **Examen, detención al 88,81 %.** El 244 y el 256 comunicaron 3,26 s. El 250 también lo admitió. Las tres versiones omitieron el cruce verdadero de su pareja a los 3,19 s. La retirada estimada fue correcta. Los primeros píxeles cambiaron a los 3,13 s, la primera diferencia en las zonas apareció a los 3,38 s y la diferencia persistente de verde menos rojo de más de 0,1 unidades llegó a los 5,38 s. En este control la red nueva atribuyó más probabilidad al cruce que en la recuperación verdadera. Conservar las admisiones previas conserva también sus errores.

En 163 parejas del examen cuyo control llegó al 89 % sin cruzar, el 256 acertó el tiempo y rechazó el control en 40, frente a 39 del 244. En confirmación fueron 21 frente a 20 de 64. La comparación por identidad está en la [auditoría](Auditoria.json). Una tasa de cero FP adicionales observados no garantiza que el riesgo sea cero en videos nuevos.

## Qué enseñaron las cinco pruebas

1. **252 · Red que intenta refutar el cruce.** Cuatro GPU L4 entrenaron ocho redes en 25.600 pasos, con 6.285 perfiles de entrenamiento y 1.915 de selección. En selección, la rama regional pasó de 54 a 64 parejas bien separadas con tiempo acertado sobre 178 cerca del límite. Al reducir el contraste, los controles con confianza alta aumentaron de 52 a 65. Estas alertas internas se diferencian de las cifras que emite el lector completo. En el examen, el error cuadrático de probabilidad de cruce de las redes combinadas empeoró de 0,1352 a 0,1448 frente a 250. [Entrenamiento y pruebas de estrés](nube/README.md).
2. **253 · Gemelos.** 1.647 parejas de 445 manos de desarrollo produjeron 13.176 comparaciones de perfiles dependientes en ocho condiciones. Con igual inicio y colas intactas el modelo ordenó bien el 90,2 %. Al igualar también la cola, las 1.647 parejas empataron. Los [864 pares de MP4 nuevos](banco/Gemelos.md) permiten localizar la primera diferencia por fotograma, píxel, zona y canal. En dos parejas los píxeles seguían idénticos más de un segundo después del T90.
3. **254 · Dos futuros posibles.** A partir de las primeras 22 ventanas se pronostican cuatro segundos de señal bajo cruce y bajo detención. Se pondera la diferencia por la covarianza de siete señales en cuatro bloques. Al sumar residuos contiguos de otras manos la capacidad de ordenar las parejas cayó al 75,5 %. Con la falange sola fue 51,2 %. Cerca de 1 % de falsas alarmas la sensibilidad de la cola con ruido fue de 3,4 a 13,0 % según campaña. [Trasplantes](Trasplante255.json).
4. **255 · Incertidumbre y reloj.** El incremento diferencial de R² al predecir un lado del pulpejo desde el opuesto fue 0,00032, con intervalo de −0,00028 a 0,00091. El lector exige acuerdo entre redes, hipótesis de cola, márgenes ópticos y relojes para añadir una cifra. En desarrollo acertó las seis adicionales. Al retirar cada campaña de la elección de umbrales dejando los modelos fijos, las propuestas para las campañas omitidas acertaron solo una de cinco. Es un análisis de fragilidad posterior, sin reajustar la política. [Estabilidad](Estabilidad256.json).
5. **256 · Antes y después de H.264.** La opción de laboratorio «Señales 256» compara cinco regiones del pulpejo y dos de la falange en memoria. La señal directa ya tiene procesamiento de cámara. Las posiciones son fijas. En dos estímulos sintéticos, el orden esperado de ambas señales se conservó en 68/68 cuadros directos y 55/68 comprimidos. Se compilaron los cambios para iOS sin firma y se auditaron 1.254 pares de cuadros sintéticos en macOS. Falta comprobar la cámara física. La ruta habitual de medición del iPhone se mantiene. [Uso y limitaciones](captura/README.md).

## Dónde avanzar

En un [análisis exploratorio](Movimiento.json) posterior al cierre, comparé las cuatro versiones de la misma recuperación, con y sin movimiento y con y sin variación de luz. En 95 manos completas del reto lento el movimiento adelantó el tiempo interno medio 0,205 s, con intervalo del 95 % de 0,121 a 0,296 s. En otras 48 manos de confirmación lo adelantó 0,171 s, intervalo de 0,071 a 0,284 s. El inicio estimado permaneció igual dentro de cada mano. El margen verde frente a rojo aumentó en ambos bancos. La dirección del cambio de error absoluto varió entre bancos. Estos datos incluyen predicciones que nunca se mostraron y no justifican sumar una corrección fija.

Las cuatro cifras nuevas del reto lento correspondieron al brazo con movimiento. En el examen las dos recuperaciones cercanas a 6,1 s se sobreestimaron unos 0,3 s. En confirmación, 7,74 y 7,10 s se convirtieron en 6,71 y 6,47 s. La prioridad es entrenar con versiones de la misma mano que conserven el T90 al moverla, contrastar por separado el centro y la periferia y exigir que se conserve la distinción entre cruce y detención. Probarlo con otras manos y comprobar el color antes de comprimir en datos reales con referencia independiente. [Datos por intervención](Movimiento.csv).

## Controles de reproducibilidad y coste

La política quedó [sellada](Sello.json) antes del examen, commit local `e6078d3`. No se empleó la reserva 2.1.5. Al agregar 512 lecturas históricas sin dato de contraste se añadió un adaptador documentado en la reproducción. El sello, la decisión y los criterios quedaron intactos. En [57 relecturas de MP4](Relectura.json) coincidieron las decisiones de los tres lectores con las de sus matrices, con diferencia temporal máxima inferior a 0,000001 s.

Estimación técnica de esta ronda en Google Cloud, USD 0,34 de ejecución y compilación o USD 0,47 incluyendo esperas. Acumulado estimado USD 27,61 de USD 100 autorizados. El importe de factura y la aplicación efectiva de créditos no se verificaron. Se retiraron los recursos temporales y se comprobó el [cierre](nube/Cierre.json). Solo se enviaron perfiles simulados al entrenamiento. La grabación personal de 3,66 s se comprobó localmente y no alcanza los 9,9 s posteriores a la retirada que requiere esta prueba retrospectiva.
