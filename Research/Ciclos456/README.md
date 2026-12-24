# Capilar 456–460 · Cuándo se puede confiar en el color

[Panel interactivo](Capilar460.html) · [Experimento con una misma curva](Identidad456.html) · [432 lecturas](Evaluacion460.csv) · [Reproducción y recepción de datos](Reproducir.md)

**Decisión de investigación.** Se conserva 448 como comparador. 460 estima mejor el tiempo medio de las cifras que emite, pero solo añadió una medición y volvió a aceptar dos controles que 454 rechazaba. La revisión 460R corrigió ambos en retrospectiva. En las manos nuevas el veto nunca se activó. No hay evidencia para reemplazar el motor del iPhone. La reserva 2.1.5 permanece intacta. Todas las pruebas de rendimiento son simulaciones, sin validación clínica.

## Qué medimos

Se cuentan segundos desde que comienza la retirada del operador hasta el primer cruce programado del 90 % en el pulpejo comprimido. El lector estima la retirada y analiza retrospectivamente hasta 9,9 s desde ella. Una estimación de 7,4 s no significa que en ese instante el sistema ya pudiera entregarla. A partir de 8 s se evalúa la categoría prolongada. Se separan tres errores.

- Una cifra puede alejarse del tiempo de referencia. El acierto requiere menos de 0,5 s de error absoluto. El error medio absoluto (MAE) solo se calcula sobre cifras evaluables.
- Informar recuperación en un control o emitir antes del cruce es un falso positivo (FP). Los seis de 460 correspondieron a recuperaciones detenidas.
- Confundir los lados de 8 s se contabiliza aparte, incluso cuando la diferencia temporal podría ser pequeña.

## Prueba principal con política fijada de antemano

[Decisión](Decision460.md) · [Métricas e incidencias](Resultados460.json) · [Diseño del banco](Banco460.md)

48 manos, dos particiones de 24. Cada una tiene recuperación completa, detención parcial y ausencia de blanqueamiento. Cada episodio se codificó de tres maneras. Los 432 videos representan 144 episodios. De los 144 videos con recuperación, 108 tienen T90 inferior a 8 s, incluidos 90 entre 6 y menos de 8 s. Los 36 restantes requieren la categoría prolongada. Hay 288 controles. Los formatos correlacionados no cuentan como manos independientes.

| Lector | Cifras / 108 | Cobertura | Aciertos / 108 | MAE | FP / 288 | Lado erróneo |
|---|---:|---:|---:|---:|---:|---:|
| 376 | 40 | 37,0 % | 21 | 0,514 s | 7 | 9 |
| 448 | 42 | 38,9 % | 29 | 0,402 s | 6 | 5 |
| 454 | 44 | 40,7 % | 30 | 0,431 s | 4 | 5 |
| 460 | 43 | 39,8 % | 31 | 0,386 s | 6 | 5 |

460 dio 55 salidas y 377 abstenciones. Hubo 43 cifras evaluables con 31 aciertos, una categoría prolongada correcta, cinco errores de lado y seis FP. En los 42 casos comunes con 448 el MAE pasó de 0,402 a 0,387 s. El cambio de aciertos fue +3 y −1. La diferencia neta estimada de +2 tiene un intervalo de remuestreo del 95 % de −2 a +6 aciertos, y la diferencia de MAE común de −0,048 a +0,017 s. Son 10.000 remuestreos por manos, estratificados por partición. La mejora es incierta.

| Subgrupo | Cifras 448 → 460 | Aciertos 448 → 460 | MAE 448 → 460 |
|---|---:|---:|---:|
| 6 a menos de 8 s, 90 videos | 29 → 30 | 20 → 21 | 0,400 → 0,387 s |
| 7 a menos de 8 s, 54 videos | 12 → 13 | 7 → 8 | 0,449 → 0,454 s |
| RGB conservado, 6 a menos de 8 s, 30 videos | 14 → 15 | 9 → 10 | 0,429 → 0,435 s |
| Compresión moderada, 6 a menos de 8 s, 30 videos | 11 → 11 | 7 → 7 | 0,396 → 0,362 s |
| Compresión fuerte, 6 a menos de 8 s, 30 videos | 4 → 4 | 4 → 4 | 0,306 → 0,273 s |

En examen el MAE global empeoró de 0,452 a 0,483 s sin más aciertos. En réplica mejoró de 0,342 a 0,276 s y se ganaron dos aciertos. La única ampliación de 460 frente a 448 fue una toma RGB con T90 de 7,77 s estimada en 7,41 s. El deterioro de MAE en RGB lento y los dos FP adicionales frente a 454 impiden la promoción según los criterios previos.

## Las cinco pruebas

1. [456 · Ajuste exponencial](Metodo456.md). La aproximación independiente del canal rojo sobre 144 tomas de desarrollo produjo cifras T95 en 63 de 96 controles. Es una reconstrucción con diferencias de captura, selección espacial y sentido de la señal. Esta tasa pertenece a nuestra implementación simulada. Una curva perfectamente ajustada puede representar un T90 de 6 s o una detención al 89 % si cambia el reposo.
2. [457 · Criterio visual](Percepcion457.md). Comparar 85 %, 88,5 %, 90 % y 95 % separa la apariencia del objetivo. Ocho de los 16 controles detenidos de desarrollo alcanzan el 88,5 %. Las respuestas personales están fuera del repositorio. Se conserva T90.
3. [458 · Pérdida de contraste](Perdida458.json). Las 16 redes temporales combinan convoluciones dilatadas, contexto de la secuencia, evolución de cinco niveles y distribución de tiempos. Cuatro variantes estudian reconstrucción del contraste, detenciones, su combinación y una base compartida. En el banco principal el área bajo la curva ROC de detección del cruce fue 0,957 para el conjunto, 0,958 para la variante combinada y 0,935 para el detector de 448. Esto no garantiza precisión de T90. La distorsión estimada ordenó razonablemente los 288 archivos comprimidos según el cambio de contraste frente al RGB pareado (Spearman 0,787), pero su media fue 0,086 frente a 0,165 observada, en unidades del contraste normalizado. En compresión fuerte el indicador de borrado distinguió mal las cuatro parejas sin diferencias hasta T90 + 0,5 s (AUC 0,523). Solo marcó una de cuatro al umbral 0,10 sobre la media de la pareja. [Una pareja completa era idéntica](Colisiones460.json) y 460 se abstuvo en ambas tomas.
4. [459 · Seguimiento local](Seguimiento459.md). En 16 manos de desarrollo seguir el punto elegido redujo el error medio de 4,45 a 0,19 píxeles en 3.886 zonas comunes. Una elección inicial equivocada se puede conservar con precisión. La corrección mediana exploratoria redujo el error al centro real de 3,75 a 2,30 píxeles. Queda para validación independiente.
5. [460 · Decisión por video](politica460.py). Se conservó 448 con revisión temporal limitada y una vía de ampliación mediante red, árboles de forma temporal y registro. Solo revisar el tiempo dio 30 aciertos. Solo ampliar dio 30. Juntas dieron 31. Sin el veto espacial hubo una cifra más y un error de lado más. Quitar la alarma de pérdida mantuvo las métricas agregadas. El lector no ve las etiquetas, el formato declarado ni las otras tomas de la misma mano.

## Segundo ensayo de seguridad

[Regla 460R](DecisionRevision460.md) · [Resultados separados](Revision460.json)

Sobre las manos ya observadas, vetar salidas que 454 rechazó cuando la distorsión estimada supera 0,04 redujo los FP de seis a cuatro sin perder cifras. Esta es una hipótesis formulada después del examen. La fijamos antes de otra prueba de 16 manos y 144 videos inéditos. En estos hubo 36 tiempos menores de 8 s, 12 prolongados y 96 controles.

| Lector | Cifras / 36 | Aciertos / 36 | MAE | FP / 96 | Lado erróneo |
|---|---:|---:|---:|---:|---:|
| 448 | 11 | 7 | 0,416 s | 0 | 2 |
| 454 | 13 | 9 | 0,429 s | 0 | 1 |
| 460 y 460R | 11 | 6 | 0,405 s | 0 | 2 |

La regla nunca se activó en esta extensión. La ausencia de nuevos FP en 96 controles no prueba que corrija los errores previos. Sumando descriptivamente las dos pruebas **solo para los motores originales**, 460 logró 37 aciertos y 54 cifras de 144, frente a 36 y 53 de 448, y 39 y 57 de 454. Los FP fueron 6, 6 y 4 de 384 respectivamente. La prioridad siguiente es comprobar el centro inicial y la referencia de reposo en episodios reales, y repetir las detenciones próximas al corte con compresión fuerte, antes de ampliar la aceptación.
