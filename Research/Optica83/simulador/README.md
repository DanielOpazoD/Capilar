# Simulador 83 · Datos de desarrollo y exámenes independientes

## Objetivo de entrenamiento

[latente83.py](latente83.py) reconstruye las 13 curvas originales de cada película de **ajuste** y **prueba** de 82, sin volver a renderizarla. Su promedio ponderado es el déficit global simulado `d`. Solo se ofrecen como etiquetas de desarrollo. El archivo `build/r83/latente.npz` contiene 1.500 claves y una matriz `d` de 1.500 × 38 valores float32. No contiene datos del testigo ni del desafío de 82, ni del examen de 83.

Para alinearse con las observaciones, el segundo 0 corresponde a la retirada estimada por el lector. La muestra de índice i usa el tiempo simulado 0,50 + 0,25 × i + inicio estimado − inicio simulado. La señal original de 30 cuadros por segundo se interpola linealmente entre fotogramas, sin extrapolar. Los 1.484 perfiles válidos tuvieron un desfase máximo de un cuadro, siempre adelantado o nulo. Los 16 fallidos se exportaron como ceros. La máscara de validez procede del perfil observado.

El déficit puede ser negativo en un rebote. También vale cero durante toda la observación si no hubo blanqueamiento, por lo que el primer valor bajo 0,10 aislado no identifica un cruce. El rango observado fue de −0,1228 a 0,9991. Para cada efecto óptico, las 149 parejas con perfiles válidos en ambos miembros conservaron exactamente la misma curva que el índice 3. La señal latente a 30 Hz se cotejó antes del muestreo en las 150 manos.

## Exámenes

| Grupo | Semillas nuevas | Manos | MP4 | Contraste |
|---|---:|---:|---:|---|
| Prueba | 3720001–3720048 | 48 | 480 | Ampliado |
| Testigo | 3721001–3721048 | 48 | 480 | Original |
| Desafío | 3730001–3730024 | 24 | 144 | 12 originales y 12 ampliadas |

[Prueba y testigo](peliculas83.py) reutilizan exactamente el orden de los diez índices y las comprobaciones de [82](../../Invariancia82/simulador/README.md). Hay 24 manos por cámara, ocho por cada banda de tiempo largo dentro de cada cámara. Cada mano aporta dos tiempos diferentes y sus repeticiones con rebote. Las observaciones de una misma mano deben permanecer agrupadas.

[El desafío](desafio83.py) se analiza por separado. En cada mano se alternan el cruce y la detención en tres condiciones. Los índices 0 y 1 no añaden perturbación, 2 y 3 añaden brillo, 4 y 5 añaden modulación cromática. El pulso mantiene la misma duración, inicio, orientación y amplitud en ambas clases. Su centro sigue una trayectoria sinusoidal en ejes rotados al azar, con 10 píxeles de recorrido longitudinal y hasta 2,1 de excursión transversal para un ancho de referencia de 90 píxeles. La mancha es elíptica y el cambio cromático abarca mayor área. Se aplica antes del procesamiento de la cámara. El máximo nominal se centra en el T90 del positivo con variación de ±0,35 s y se adelanta si el pulso excedería la ventana.

Las duraciones cortas (0,26 a 0,49 s) y largas (1,96 a 2,85 s) quedan fuera de las de los pulsos de 82. Cada combinación de cámara, contraste y banda de recuperación larga incluye una mano de cada duración. Las tres bandas son de 4 a menos de 6 s, de 6 a menos de 8 s y de 8 a menos de 9,5 s. Este diseño mide la respuesta del algoritmo a un cambio de distribución impuesto. La frecuencia de estos reflejos en pacientes queda por investigar.

## Reproducción

Desde esta carpeta, con las dependencias Python y FFmpeg de la simulación 82. La exportación de etiquetas requiere los perfiles previos de 82. Los generadores de examen requieren directorios de destino nuevos en `build/r83`. Cada manifiesto individual se publica después de comprobar los diez o seis archivos de la mano correspondiente.

```sh
. ./entorno.sh
python -Bu latente83.py
python -Bu peliculas83.py
python -Bu desafio83.py
python -Bu integridad83.py
python -B desafio83.py --verificar
python -B controles83.py -v
```

## Controles técnicos

La [auditoría del examen](Integridad.json) verificó las 576 parejas de las dos series de diez películas. Los prefijos decodificados fueron idénticos hasta el cuadro exigido y las variantes divergieron después en todos los casos. En prueba se usaron 16 manos por factor tisular, con 12 por cada exposición de 0,88, 1,16 y 1,48 y seis por cada exposición de 1,80 y 2,10. Al reducir de 60 a 48 manos con el mismo generador se conserva la diversidad de factores, con menos ejemplos en los dos niveles de exposición más altos. Las comparaciones entre rondas deben considerar esta diferencia.

El signo del cambio de verde central al máximo del pulso se comprobó con el método de 82. En prueba, la mediana fue +16,48 niveles en el brillo y −6,40 en la modulación cromática. En testigo fue +18,69 y −6,48, respectivamente. El signo esperado se observó en 191 de 192 comparaciones. Se conservó la excepción.

En [el desafío](Desafio.json), las 72 parejas de perfusión y 96 de iluminación preservaron el prefijo y divergieron después. El brillo elevó el verde en las 48 comparaciones con una mediana de +24,48 en cruces y +22,90 en detenciones. La modulación cromática redujo el verde en 45/48 comparaciones, con medianas de −5,03 y −5,08, respectivamente. Se mantuvieron los tres casos restantes. Se verificó la ausencia de solapamientos por semilla, clave y SHA-256 entre los 1.104 MP4 de 83 y los 2.244 de 82. Los cambios de color publicados son comprobaciones del simulador y no miden el rendimiento del lector.

## Referencia exclusiva para evaluación

[referencia83.py](referencia83.py) espera a que existan las 1.104 extracciones de observaciones de 83 y genera `build/r83/referencia.npz` únicamente para las 960 películas de prueba y testigo. Conserva el mismo eje de tiempo y formato de `latente.npz`. Del perfil solo utiliza la huella del archivo, la presencia de observaciones y la fecha estimada de retirada. El desafío sirve como condición de finalización de la extracción y no se incluye en el archivo. Esta referencia debe mantenerse fuera del entrenamiento y de la selección. Se usa para evaluar la reconstrucción tras sellar las decisiones del lector. Se reproduce con `python -B referencia83.py` en el entorno descrito arriba.
