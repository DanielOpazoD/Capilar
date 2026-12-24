# Capilar 510–514 · Reloj del pulpejo y confirmación posterior

**496 se conserva como referencia de investigación.** El candidato 514 recuperó dos mediciones de 8 a 8,5 s. Al revisar una cifra buena generó una falsa prolongación adicional. La precisión entre respuestas bajó de 76 a 75 %. El candidato incumplió los [criterios previos](Plan514.md). Se estudia por separado una réplica limitada a recuperar abstenciones.

[Abrir el laboratorio interactivo](Capilar514.html) · [Comparar las 432 tomas](Comparacion514.csv) · [Examinar errores](Revision514.csv) · [Reproducir](Reproducir.md)

## Examen principal

Se compararon los lectores en los mismos archivos sin ajuste posterior. El T90 simulado es el primer cruce del 90 % de la recuperación programada en 13 zonas del pulpejo desde el inicio de la retirada. Antes de ocho segundos se exige una cifra con error absoluto inferior a 0,5 s. Para T90 de ocho o más se exige una alerta ≥8 s tras corroborar la recuperación. Los controles se detienen al 89 o 89,5 % o no tienen blanqueamiento. Se contabiliza por separado la activación en controles, la decisión anterior al cruce y la elección del lado incorrecto de ocho segundos.

El [banco 514](Banco514.md) comprende ocho manos de desarrollo y 48 de evaluación. Las 48 manos aportan una recuperación y dos controles por mano, en RGB sin pérdida y H.264 con CRF 18 y 28. Hay 24 manos con cinética Weibull heterogénea y 24 con dos exponenciales. Se modificaron movimiento y ganancia de cámara. Se mantiene la separación de la reserva 2.1.5.

| Examen sintético | 496 | 514 |
|---|---:|---:|
| Cobertura de recuperaciones | 50/144 (34,7 %) | 52/144 (36,1 %) |
| Aciertos útiles sobre recuperaciones | 38/144 (26,4 %) | 39/144 (27,1 %) |
| Aciertos entre respuestas a recuperaciones | 76,0 % | 75,0 % |
| Cifras con error menor de 0,5 s | 22/29 | 21/28 |
| Error absoluto medio en cifras del lado correcto | 0,331 s | 0,341 s |
| Avisos correctos entre todas las alertas ≥8 s | 16/20 | 18/23 |
| Falsos positivos en controles | 3/288 | 3/288 |
| Decisiones anteriores al T90 | 0/144 | 0/144 |
| Falsas prolongaciones con T90 <8 s | 2/72 | 3/72 |
| Cifras cortas con T90 ≥8 s | 3/72 | 3/72 |
| Manos con al menos dos codificaciones acertadas | 9/48 | 9/48 |

| T90 programado | Archivos | Respuestas 496 → 514 | Aciertos 496 → 514 |
|---|---:|---:|---:|
| Menos de 7 s | 18 | 13 → 13 | 9 → 9 |
| 7 a menos de 8 s | 54 | 18 → 18 | 13 → 12 |
| 8 a 8,5 s | 54 | 14 → 16 | 11 → 13 |
| Más de 8,5 s | 18 | 5 → 5 | 5 → 5 |

Una alerta correcta permite clasificar la prolongación sin estimar una duración exacta. La cobertura incluye errores. La precisión se calcula entre las respuestas a recuperaciones. Los controles se contabilizan aparte. El error medio cambia porque se retiró una cifra acertada. Las tres codificaciones de cada toma están correlacionadas. Con 10.000 remuestreos por mano y serie, el intervalo del 95 % del cambio de cobertura fue de 0 a +3,47 puntos porcentuales. El de la fracción de aciertos útiles sobre todas las recuperaciones fue de −1,39 a +2,78 puntos. [Resultados completos](Resultados514.json).

## Reconstrucción de las tres diferencias

| Mano simulada | T90 | 496 | 514 | Interpretación |
|---|---:|---|---|---|
| 31058007 | 8,33 s | Sin respuesta | ≥8 s | La hipótesis óptica fue tardía y el tejido continuó recuperando color. |
| 31060002 | 8,00 s | Sin respuesta | ≥8 s | Concordaron dos relojes y se confirmó la llegada. |
| 31059016 | 7,73 s | 7,68 s | ≥8 s | La zona local cruzó a los 8,22 s y la revisión sustituyó una cifra correcta. |

Los tres cambios corresponden a RGB sin pérdida y cinética Weibull. No hubo ganancia de aciertos en las codificaciones comprimidas. El caso 31059016 ilustra una diferencia entre la medida en la zona local y el blanco simulado que agrega 13 zonas. La hipótesis óptica quedó en 8,10 s y el reloj neuronal en 8,07 s. Ambos apuntaron al lado equivocado. El déficit local a los ocho era de 10,89 % y el criterio de dispersión se superó por poco, con 0,146 s frente al límite de 0,15 s. El mero acuerdo no garantiza exactitud cuando se comparte el error espacial. Las otras dos versiones de esa mano quedaron sin respuesta.

## Qué aportó cada ciclo

* **[510](Instante510.md)** guardó cuatro hipótesis ópticas sin permitir que la comprobación posterior desplazara la fecha. En el examen, 91 de las 108 recuperaciones de 7 a 8,5 s tuvieron hipótesis y 42 se corroboraron. El error medio fue 0,920 s en las 91 y 0,393 s en las 42 seleccionadas. Son subconjuntos distintos. La corroboración por sí sola se equivocó de lado en doce de las 42.
* **[511](confirmar511.py)** combinó verificación posterior, dispersión y velocidad. Suprimir el freno añadió un falso positivo. Al evaluar los dos mecanismos de ampliación se conservaron las dos ganancias sin tocar respuestas anteriores. Entre las 40 abstenciones de 496 de 8 a 8,5 s, 15 no sostuvieron la recuperación, siete perdieron seguimiento y cuatro tuvieron tejido visible insuficiente.
* **[512](Red512.md)** incorporó máscaras y un reloj neuronal fijo. En este examen, 505 y 512 tuvieron AUC de 0,957 para detectar recuperación. Para distinguir el lado de ocho segundos en 7–8,5 s la AUC pasó de 0,767 a 0,738. El tiempo se estabilizó a costa de perder discriminación temporal. No hay evidencia suficiente para sustituir la red anterior de forma general.
* **[513](Revision513.md)** reabrió cifras de 7,5 a menos de 8 s. Las doce correcciones útiles de desarrollo no se replicaron. En examen, la única modificación fue perjudicial. La regla no se recomienda para la aplicación.
* **[514](Decision514.md)** comparó el lector completo y sus componentes por toma. Las 36 relecturas de MP4 [coincidieron](Paridad514.json) con las decisiones por lotes. Los 432 resultados se recalcularon desde las señales archivadas. Las variantes al retirar componentes son diagnósticas.

## ¿Es más robusta la memoria?

La [prueba de sensibilidad](Sensibilidad514.md) altera las señales espaciales de la matriz. En la fila y la columna se retiran cinco celdas a partir de los siete segundos. El desplazamiento absoluto medio del reloj interno se expresa en segundos. Una variación pequeña puede corresponder a una predicción estable pero equivocada.

| Intervención | Red 505 | Red 512 |
|---|---:|---:|
| Ocultar fila superior | 0,139 | 0,031 |
| Ocultar columna central | 0,207 | 0,030 |
| Ocultar columna después de 8,25 s | 0,073 | 0,000 |

La confirmación de 512 sí cambió después de 8,25 s. Su índice de recuperación se desplazó en promedio 0,042 sobre una escala de 0 a 1. [Resultados de sensibilidad](Sensibilidad514.json).

Hubo dos pares de entrada exactamente iguales tras la extracción. En CRF 28 la diferencia de píxeles apareció por primera vez en los cuadros 300 y 296 desde la retirada programada. La decisión se abstuvo en ambos miembros de cada par. Insistir en discriminar estos casos con la misma información induce riesgo de activar un control. [Auditoría de entradas y análisis por familia](Diagnostico514.json).

## Alcance

Las pruebas son retrospectivas y sintéticas. La cámara y el tejido simulados comparten elementos con los usados para entrenar y excluyen reflejos intensos. No se incorporaron nuevos videos de iPhone, no hay validación clínica y no se cambió la app instalada. Los datos derivados y pesos se incluyen en el paquete. Los videos y las credenciales permanecen fuera del archivo.

## Réplica independiente de la ampliación sin revisar cifras

Tras conocer el resultado anterior definimos [514R](Plan514R.md), exactamente la variante `sinRevision` del lector sellado, sin cambiar umbrales. Su resultado sobre el primer examen fue exploratorio. Se generaron 216 archivos distintos de otras 24 manos simuladas, con 72 recuperaciones y 144 controles. Se analizaron los MP4 individualmente. El tamaño y los criterios se fijaron antes de generar esos archivos.

| Segunda cohorte | 496 | 514R |
|---|---:|---:|
| Respuestas a recuperaciones | 30/72 (41,7 %) | 31/72 (43,1 %) |
| Aciertos entre respuestas | 13/30 (43,3 %) | 14/31 (45,2 %) |
| Aciertos en 8–8,5 s | 4/27 | 5/27 |
| Falsos positivos en controles | 2/144 | 2/144 |
| Falsas prolongaciones | 2/36 | 2/36 |
| Cifras demasiado cortas en prolongaciones | 5/36 | 5/36 |
| Error absoluto medio en cifras del lado correcto | 0,736 s | 0,736 s |

Se cumplieron los criterios técnicos de esta segunda prueba. La única mejora fue un aviso correcto para 8,17 s, mano 31062004 con curva biexponencial en RGB sin pérdida. Ambas versiones H.264 ya tenían acierto. El intervalo de remuestreo del 95 % del beneficio de cobertura fue de 0 a 4,17 puntos porcentuales. La mejora corresponde a una misma mano ya interpretada en otros formatos y el error de las cifras sigue excediendo la meta de medio segundo en esta cohorte. No se combinan los resultados de los dos exámenes para seleccionar el modelo.

[Resultados 514R](Resultados514R.json) · [216 tomas](Comparacion514R.csv) · [Lector 514R](lector514r.py)

## Próxima prioridad

Conservar 514R para investigar las abstenciones. Antes de volver a corregir una cifra existente, comprobar cuánto difiere el tiempo de cada zona del tiempo ponderado de las trece zonas y si ese desacuerdo anticipa errores compartidos por los relojes. El siguiente examen debería priorizar aciertos nuevos en H.264, con las codificaciones de una misma mano siempre juntas y con capturas reales independientes cuando estén disponibles.
