# Capilar 48 · Huella del pulpejo en los primeros 10 s

**En el último examen, 48C dio 11 aciertos más que 47 con los mismos 40 falsos positivos. Solo dos de esos aciertos procedieron de una medición adicional.** La principal mejora fue fechar mejor el final de recuperaciones que el programa ya identificaba. El aumento de cobertura es pequeño e incierto.

Todo el trabajo de esta ronda es experimental, en Python y con manos simuladas. Las aplicaciones de iPhone y Mac conservan su algoritmo. No se usaron videos personales ni la reserva 2.1.5. La comparación no acredita rendimiento en personas ni superioridad frente a un observador humano.

## Último examen independiente

Se utilizaron 840 manos nuevas en 2.160 MP4. Hubo 1.080 cruces dentro de la ventana y 1.080 tomas sin cruce. Una cifra cuenta como cobertura si el motor la emitió una vez alcanzado el T90 del simulador. Para ser acierto hace falta además un error absoluto menor de 0,50 s. Un cierre en un video sin cruce o anterior al cruce verdadero es falso. El error medio absoluto se calcula sobre las cifras posteriores al cruce. Las abstenciones quedan en el denominador de la cobertura.

| Motor | Cifras tras el cruce | Cobertura | Aciertos <0,50 s | Error medio | Falsos | Aciertos con espera <5 s |
|---|---:|---:|---:|---:|---:|---:|
| 47 | 294 | 27,2 % | 171 | 0,580 s | 40 | 151 |
| 48T · Corrección temporal | 294 | 27,2 % | 180 | 0,560 s | 40 | 160 |
| 48 · Mapa completo | 349 | 32,3 % | 208 | 0,573 s | 40 | 172 |
| 48B · Control del núcleo | 320 | 29,6 % | 192 | 0,565 s | 40 | 165 |
| **48C · Núcleo y reposo** | **296** | **27,4 %** | **182** | **0,559 s** | **40** | **161** |

Las versiones 48 y 48B dieron más cifras en esta serie, pero habían añadido falsos positivos en ensayos anteriores. Se mantiene la decisión de descartarlas para ampliar las mediciones. **48T queda como lector conservador y 48C como candidato experimental.** Puede compararse con el mismo video mediante `lector48.py --motor 48C archivo.mp4`.

- **Precisión.** En las 294 cifras comunes, el error bajó de 0,580 a 0,560 s. La diferencia media fue −0,020 s con intervalo de −0,032 a −0,007 s al remuestrear por mano 5.000 veces. La ganancia de aciertos fue de 11 [2, 21]. Nueve se deben a la corrección del reloj rápido.
- **Cobertura.** La ganancia de dos cifras tiene intervalo [0, 5]. Ambas acertaron y solo una llegó antes de 5 s adicionales tras el cruce. Una se obtuvo en los 960 videos de la serie heterogénea y otra en los 1.200 de la comparación con detenciones. Todas las cifras anteriores se conservaron.
- **Falsos.** En 48C hubo 40/1.080, un 3,7 % de las tomas sin cruce, y ninguna emisión prematura. Fueron las mismas 40 tomas de 47. En la prueba difícil hubo 36/600 detenciones al 89 % con cifra falsa, 30 planas y 6 asintóticas. No se alcanzó el objetivo de cero absolutos. La ausencia de falsos nuevos en este conjunto no garantiza que el riesgo sea idéntico en otras cámaras o manos.
- **Límite temporal.** De 191 cruces entre 6 y 8 s, 48C informó 15 y acertó en 2. En 74 cruces de 8 a 10 s no informó ninguno. De los 784 cruces sin cifra, 560 quedaron ambiguos y 80 sin mapa utilizable. La imposibilidad de confirmar el final no prueba que el relleno siga activo al segundo 10.

[Resultados del examen final](datos/Final48C.json) · [Resultados de la réplica anterior](datos/Replica48B.json) · [Protocolo final fijado antes de medir](PlanC.md)

## Por qué hubo tres pruebas

| Serie | Manos | Videos | Qué se decidió |
|---|---:|---:|---|
| [Estudio inicial](PrimeraPrueba.md) | 1.032 | 3.720 | La propuesta 48 añadió dos falsos positivos. Se descartó. |
| [Réplica del control central](PlanB.md) | 840 | 2.160 | 48B elevó las cifras de 281 a 297 y los aciertos de 148 a 160. Apareció otro falso positivo nuevo. Se descartó. |
| [Examen final](PlanC.md) | 840 | 2.160 | Se compararon las cinco versiones después de fijar el control del color previo. |

En total se examinaron 8.040 videos de 2.712 manos simuladas. Los ensayos se hicieron sucesivamente. Los casos que sirvieron para corregir un error dejan de ser independientes para probar la nueva regla. Por eso se usa la última serie para estimar su rendimiento y se mantienen las anteriores como historial. [Comprobación de archivos y manos](datos/Integridad48.json).

En la segunda prueba, un pulpejo detenido al 89 % se interpretó como si hubiese cruzado el 90 % a los 5,88 s. El centro y el mapa completo coincidían en el tiempo. Al cambiar un nivel de rojo y azul en el reposo, el índice de apoyo de la huella completa cayó de 0,997 a 0,503. El índice es un promedio de votos del modelo. No es una probabilidad clínica.

**48C** comprueba el reposo en ambas direcciones, con el mapa completo y con el núcleo. Esas cuatro lecturas solo pueden impedir una cifra. Nunca cambian el tiempo propuesto. **48T** conserva únicamente la corrección del adelanto del motor rápido. Es la opción predeterminada del lector de investigación.

## Qué mide la herramienta

El resultado buscado es el T90 del cambio óptico de la zona comprimida del pulpejo, contado desde el primer movimiento de retirada del operador. La observación termina a los 10 s. La cámara registra una señal indirecta de color. Si el video es ambiguo, una abstención no permite clasificar la recuperación como prolongada.

Se estudian seis capacidades. La identidad anatómica sigue el mismo tejido. La óptica separa parcialmente color y brillo. La espacial compara zonas y dirección. La temporal describe ritmo, pausas y reanudaciones. La incertidumbre registra desacuerdo entre estimadores. La sexta es **observabilidad**, que pregunta qué parte de la recuperación vio realmente la cámara y cuánto depende la conclusión de puntos poco fiables.

En 48B, la revisión adicional llega alrededor de 9,8 s desde la retirada detectada. Primero se comprueba la huella de 25 puntos frente a la falange. Después se repite la lectura con los 9 puntos interiores y se exige acuerdo entre ambas. La referencia previa a la compresión solo tiene poder de veto. El motor conserva los cierres anteriores dentro del plazo, con una corrección de 0,15 s en la vía rápida.

## Qué aprendimos antes de la réplica

En el [primer experimento](PrimeraPrueba.md) se fijaron las reglas antes de puntuar 3.720 MP4. Capilar 48 amplió las cifras emitidas tras el cruce de 571 a 676 y elevó los aciertos de 330 a 391. También subieron los falsos de 33 a 35. Se descartó esa versión para sustituir a 47.

Las dos detenciones mal interpretadas fueron una plana y otra gradual al 89 %. Fable 5.2 propuso examinar la persistencia de la huella y modificar solo la velocidad del tejido. Gemini Neon propuso contrastar la observabilidad, la deriva de iluminación, las detenciones suaves y la independencia del reposo. Esas pruebas revelaron que la estabilidad del instante por sí sola podía coexistir con una falsa confirmación.

Durante la auditoría de 3.411 mapas, en 76 tomas algún punto del borde tocó un dedo vecino. Ninguno de los nueve centros de parches interiores lo hizo. Los dos falsos adicionales tampoco invadieron al vecino. Retirar el anillo examina la sensibilidad al tejido incluido, sin demostrar que un cambio de dedo fuera la causa de los errores.

En el [reanálisis exploratorio](datos/Exploratorio48B.json) de esos mismos videos, 48B alcanzó 607 cifras, 359 aciertos y los 33 falsos de 47. El diseño de 48B se eligió después de ver esos casos. Por eso la prueba independiente se informa por separado.

## Límites para el siguiente experimento

- Al invertir el gradiente a igual recuperación media, se ordenaron bien 78 de 92 pares legibles sobre 96. Al cambiar también la luz, fueron 64 de 87. La comparación sin los descriptores espaciales nuevos alcanzó tantos aciertos como 48. Esta ronda no demuestra que el mapa por sí solo mejore el reloj.
- En los 96 pares de la réplica con el mismo tejido y distinta luz, 48B emitió 56 cifras con iluminación de base y 10 al añadir brillo. Solo hubo siete parejas con dos cifras comparables y dos variaron menos de 0,25 s. En los 96 controles con brillo y sin blanqueamiento no emitió cifras. El desafío principal es mantener información útil cuando la luz se desplaza por el pulpejo.
- En la primera prueba, ni 47 ni 48 dieron cifras en 284 cruces de 8 a 10 s. Asumir que el último color registrado equivale al final introduce un sesgo. La siguiente prueba debería conservar dos referencias independientes y verificar si el cambio sigue al tejido incluso cuando el reflejo se mueve. La duda se mantiene como tal al terminar la ventana.
- La réplica utiliza manos nuevas de la misma familia de simulación. La textura real, el cambio de presión, el movimiento fuera del plano y la respuesta de distintas cámaras requieren una evaluación externa con videos autorizados y una referencia independiente.

[Seis capacidades y reproducción](Metodo.md) · [Plan inicial](Plan.md) · [Decisión de 48B](PlanB.md) · [Resultados de la réplica](datos/Replica48B.json) · [Prueba de luz](datos/Iluminacion48B.json) · [Pruebas del lector](datos/Pruebas48B.json)
