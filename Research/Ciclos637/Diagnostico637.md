# Por qué 636 se abstiene aunque el reloj sea preciso

**En la serie general, 636 no recuperó ninguna llegada que 629 hubiese omitido.** En cambio, cuando 636 se abstuvo a pesar de tener todas las entradas válidas, su reloj interno ya estaba a menos de 0,5 s del T90 en el 96,8 % de las llegadas con cámara base y en el 87,9 % con deriva. El problema principal para estas tomas es decidir si ocurrió una recuperación. Una recuperación incompleta que la luz hace parecer completa también produce tiempos convincentes.

## Qué se comparó

Se reutilizaron j636 y k636 para diagnóstico. Suman 4.096 familias simuladas. Cada familia aporta una llegada tisular, seis controles y un caso pendiente. Las tres exposiciones repiten las mismas familias. El reloj observa 10 s tras una retirada conocida y puede emitir tiempos en (0, 8] s. Los aciertos se cuentan sobre todas las llegadas y exigen un error absoluto estrictamente inferior a 0,5 s. El tramo límite corresponde al T90 de referencia entre 7,5 y 8 s.

| Cámara | Llegadas | Cifras 629 → 636 | Aciertos 629 → 636 | FP 629 → 636 en 24.576 controles | Anticipaciones 629 → 636 en 4.096 pendientes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 4.096 | 1.440 → 1.490 | 1.424 → 1.477 | 192 → 188 | 7 → 5 |
| Tono | 4.096 | 1.546 → 1.587 | 1.490 → 1.534 | 230 → 229 | 71 → 59 |
| Deriva | 4.096 | 428 → 443 | 408 → 431 | 71 → 71 | 0 → 0 |

No hubo alarmas nuevas por identidad en esas comparaciones. La ausencia de nuevas alarmas convive con falsas mediciones heredadas. Esta revisión es retrospectiva y no valida un lector nuevo. El script también presenta d630 por separado porque parte de ese banco ya intervino en el entrenamiento de 632.

## Qué ocurre en el origen general

De las 1.536 llegadas de este origen en cada exposición, 636 retiró una cifra previa en base y tres en tono. En deriva retuvo las 274 de 629. En d630, con otras 384 llegadas generales, la cobertura se mantuvo idéntica en las tres cámaras.

| Cámara | Sin cifra | Descartadas por 598 | Por 607 | Posteriores sin reloj válido | Válidas aún sin cifra | De estas con reloj acertado y en ventana |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 684 | 192 | 15 | 1 | 476 | 461 |
| Tono | 619 | 187 | 6 | 4 | 422 | 396 |
| Deriva | 1.262 | 547 | 10 | 5 | 700 | 615 |

Los descartes son sucesivos y excluyentes. La validez heredada incluye criterios del modelo además de la calidad de la grabación. En deriva, de los 547 descartes de 598, 71 fallaron en la comprobación de señal, 164 en el margen de recuperación y 312 en la dispersión de 0,45 o más, en ese orden. Esto no implica que relajar 598 por sí solo sea seguro. En ese mismo grupo 598 excluyó 591 controles mixtos y 1.285 casos pendientes.

Todas las abstenciones válidas del grupo general incumplieron al menos uno de los tres umbrales de puntuación requeridos por 633C para rescatar una cifra. Hay varios motivos concurrentes. En base, tono y deriva respectivamente, 417, 372 y 673 abstenciones válidas tuvieron una réplica débil de 625 o 631. Los criterios del déficit final fallaron en 231, 223 y 384. El desacuerdo temporal de 0,18 s o más entre 632 y 631 afectó a 66, 85 y 204. En entradas ya admitidas por 629 se aplica un veto diferente. El análisis de estas condiciones caracteriza la señal y no atribuye causalidad a un corte aislado.

## Qué se perdió entre 7,5 y 8 s

| Cámara | Llegadas | Cifras 629 → 636 | Acertadas 629 → 636 | Ganadas | Retiradas |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 1.024 | 187 → 189 | 186 → 189 | 2 | 0 |
| Tono | 1.024 | 263 → 262 | 247 → 242 | 1 | 2 |
| Deriva | 1.024 | 36 → 36 | 34 → 35 | 1 | 1 |

Las tres retiradas eran aciertos. Los dos selectores rechazaron las tomas de tono 9401095.0 y 9501095.0 por el margen de 630 inferior a −0,75. En deriva 9401374.0 tenía un margen de −0,49 y una señal tardía positiva con reloj de 7,777 s. El reloj sin veto habría acertado en las tres. La condición compartida de veto impide interpretar estos votos como independientes.

Los otros tres aciertos perdidos en tono son correcciones que adelantaron tiempos ya tempranos. Los casos 9400790.0, 9400999.0 y 9501039.0 pasaron de errores absolutos de 0,496, 0,490 y 0,467 s a 0,542, 0,510 y 0,523 s. En los dos últimos, el reloj 631 por sí solo habría acertado. El mismo proceso convirtió un error en acierto en base y otro en deriva.

## Por qué la escena mixta engaña al reloj

En los generadores del grupo general, una perturbación óptica local compensa parte del color que falta en una recuperación detenida. La escena mixta y la llegada de la misma familia comparten fondo, movimiento y parte del patrón temporal. La primera carece de T90 tisular. En la tabla, «cerca» significa que la fecha falsa se aproxima a menos de 0,5 s del T90 de la **otra** escena. Sigue siendo una falsa alarma.

| Cámara | FP mixtos en general | De ellos cerca | Parejas con ambos relojes válidos | Mediana de diferencia entre relojes internos | Menor desacuerdo entre 625 y 631 | Menor residuo final de fase 631 | Mayor margen de 632 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 121 | 116 | 1.232 | 82 ms | 62,3 % | 90,3 % | 92,5 % |
| Tono | 148 | 139 | 1.282 | 82 ms | 60,3 % | 90,2 % | 92,7 % |
| Deriva | 43 | 40 | 886 | 79 ms | 56,5 % | 87,4 % | 86,1 % |

Las tres últimas columnas indican cuántas veces cada regla ordena la llegada por encima de la mixta **dentro de cada pareja válida**, dando medio acierto a un empate. Es una comparación posterior a la inferencia. Un teléfono recibe una sola toma, así que estos porcentajes no estiman la especificidad frente a un umbral individual.

**Siguiente hipótesis.** Entrenar por separado el reconocimiento de recuperación incompleta frente a cambios locales de luz y el riesgo de cruce posterior a 8 s. Dar más peso a la parte final de la trayectoria del residuo y medir si añade información sobre el simple acuerdo temporal. Comprobar específicamente los aciertos compartidos que empeoran por adelantos y contar por identidad cada falsa alarma nueva. Reservar otras familias para decidir si la hipótesis mejora el rendimiento.

## Reproducción local

Desde la raíz del repositorio, con las cachés históricas ya disponibles, el programa imprime las tablas en pantalla. Verifica el lector 629 contra las salidas almacenadas, la correspondencia familiar, la reconstrucción del reloj emitido por 636 y las condiciones de entrada. No modifica lectores ni entrena modelos.

```sh
export CAPILAR_PYTHON="$PWD/build/r63/verificar/.venv/bin/python3"
cd Research/Ciclos637
. ./entorno.sh
"$P" -B diagnostico637.py
```
