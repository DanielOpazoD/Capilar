# 445 · Qué cambia al elegir otro final

Cada punto es el primer fotograma en que la recuperación programada del objetivo alcanza el porcentaje indicado. La trayectoria se muestrea a 30 Hz desde el comienzo de la retirada. Es una variable interna de la simulación. La relación con el color en pantalla depende de la luz, los reflejos, la trayectoria de cada zona y la compresión.

En el examen y la réplica hay 64 manos. Contamos una vez cada trayectoria porque se reutiliza en el brazo con vecino. Hay 64 objetivos completos, 64 parciales y 64 sin blanqueamiento. Los nulos carecen de recuperación definida.

| Corte | Completos que lo alcanzan en 10 s | Parciales que lo alcanzan | Nulos |
|---|---:|---:|---:|
| 70 % | 64 | 64 | 0 |
| 77,5 % | 64 | 53 | 0 |
| 80 % | 64 | 53 | 0 |
| 85 % | 64 | 43 | 0 |
| 88,5 % | 64 | 23 | 0 |
| 90 % | 64 | 0 | 0 |
| 95 % | 32 | 0 | 0 |

Al 88,5 % la mediana de adelanto en las recuperaciones completas fue de 0,48 s en el examen y 0,47 s en la réplica. El 95 % deja sin cruce observado a la mitad de las recuperaciones que sí alcanzaron el 90 %. Los recuentos de esta tabla describen definiciones del objetivo, no decisiones del lector. Cambiar el criterio redefine los controles y el denominador. Los 23 parciales que llegan al 88,5 % serían positivos legítimos para esa pregunta.

## Comparación humana

La percepción de una duración incluye la elección del inicio y la del final. La diferencia entre la cifra entregada y el T90 puede contener errores de ambas marcas y correcciones posteriores. Si solo se dispone de la cifra, el porcentaje a esa duración supone un comienzo exacto. La prueba 447 registra los dos instantes si se activa el reloj y conserva la cifra final por separado.

El estudio [Man versus machine](https://pmc.ncbi.nlm.nih.gov/articles/PMC6678056/) encontró tendencia a subestimar retornos al color basal prolongados y variación al repetir videos. Allí la comparación cuantitativa usaba retorno al basal y tiempo al pico. Esa observación motiva el estudio de repetibilidad y no fija un porcentaje para este generador.

Ejecutar `"$P" -B umbrales445.py` con el banco local reconstruye las [71 referencias por serie](Umbrales445.json). La opción `--personal CSV CURVAS` analiza el formato local anterior de Curvas.csv y data.json. Para cada observación omitida elige el menor corte que minimiza la diferencia absoluta en las demás sobre niveles completos. El mínimo de la muestra es descriptivo y hay empates. Estos datos personales se mantienen fuera de Git.
