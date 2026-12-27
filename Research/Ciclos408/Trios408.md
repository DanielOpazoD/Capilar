# Capilar 408 · La misma mano a tres velocidades

El objetivo es enseñar al reloj cómo cambia el tiempo al modificar la recuperación sin cambiar el resto de la toma simulada. Cada mano se recrea con tres tiempos distintos. Las diferencias entre esos tiempos también varían entre manos. El lector recibe una toma a la vez. El orden de las escenas, las duraciones, el códec y las semillas solo sirven para organizar el entrenamiento y comprobar sus datos.

## Construcción de los ejemplos

Las 24 manos de entrenamiento tienen semillas 30803001 a 30803024. Diez usan guante. Cada mano aporta dos cinéticas, Hill y doble exponencial, con dos configuraciones de iluminación y movimiento. En una configuración hay luz estable y en la otra la exposición desciende. El desplazamiento adicional acompaña a la luz estable en la mitad de las manos y al descenso en la otra mitad. Esto equilibra las combinaciones en el conjunto, aunque dentro de una mano las intervenciones de luz y movimiento están ligadas.

Cada escena se genera a 30 cuadros/s. Se comprueba el primer cruce del 90 % del color simulado desde el inicio de la retirada. El RGB previo a ese instante de retirada tiene la misma huella en las 32 películas de cada mano. Para cada escena y tiempo se comprimen los mismos cuadros con H.264 en CRF 18 y 28. La identidad se comprueba antes de la compresión. El códec puede cambiar el contenido previo por su uso de cuadros vecinos.

| Posición en el trío | Mínimo observado | Media observada | Máximo observado |
|---|---:|---:|---:|
| Primera | 5,57 s | 6,03 s | 6,33 s |
| Segunda | 6,90 s | 7,31 s | 7,73 s |
| Tercera | 8,00 s | 8,25 s | 8,50 s |

El primer salto osciló entre 0,60 y 1,87 s. El segundo osciló entre 0,37 y 1,60 s. Los 42 tiempos distintos cubren bandas discontinuas y la tercera posición siempre es prolongada. Estas dependencias limitan las inferencias sobre velocidades intermedias.

Cada trío lleva un control que inicia su recuperación con una de las tres velocidades y se detiene al 88, 89, 89,5 o 89,9 %. Se reparte la velocidad de los controles por igual entre las tres posiciones. Se obtuvieron 576 llegadas y 192 detenciones. Una llegada a 8,067 s y su detención al 89,9 % quedaron codificadas en el mismo archivo por contenido. Ocurrió en la mano 30803018, curva Hill, luz estable, desplazamiento adicional y CRF 28. Se excluyeron las dos películas indistinguibles del entrenamiento. La otra compresión se mantuvo.

En total, 766 perfiles entraron al entrenamiento, con 575 llegadas, 191 detenciones y 191 tríos completos. La retirada detectada se desvió como máximo un cuadro de la simulada. Se verificó que ni las semillas ni las huellas de archivo coincidieran con los 10.664 intentos históricos de 370 a 406. En 179 de las 191 detenciones el emparejador histórico también validó su trayectoria con la llegada correcta. Las otras 12 quedaron para supervisión individual. Al interpolar cerca de la detención, la discrepancia máxima del déficit fue de 0,000135 a 0,000158 en esas 12 películas. La tolerancia histórica se mantuvo en 0,00002.

## Archivos y reproducción

Desde el repositorio completo, con los ciclos anteriores disponibles, ejecutar los comandos desde Research/Ciclos408.

```bash
source ./entorno.sh
bash trios408.sh render
bash trios408.sh extract
"$P" -B -m unittest pruebas408t
```

[Generador](trios408.py) · [Pruebas](pruebas408t.py) · [Unión con el banco histórico](datos408.py)

En `build/ciclos408/trios/trios408.npz` se conservan X con 38 ventanas de 124 señales y las etiquetas en otra matriz. Las columnas de `labels` son el T90 con cero para las detenciones, el indicador de detención, el indicador de doble exponencial, el déficit realineado en 38 ventanas y el índice local de la pareja o −1. El índice de pareja se comprueba con la trayectoria anterior a la detención. Cada fila de `trios` contiene los índices de tres llegadas en orden de T90. Los índices remiten a la matriz del archivo y pueden ser discontinuos. El campo `slot` de una detención indica de cuál de las tres velocidades procede. Los perfiles ausentes o con huellas repetidas se filtran antes de construir los índices.

## Comprobación adicional independiente

Se reservan 12 manos separadas con semillas 30804001 a 30804012. En cada una se fijan tres tiempos de 6,5, 7,5 y 8,5 s para las ocho configuraciones de cinética, luz con movimiento y calidad de compresión. Hay 96 tríos y 288 películas, sin detenciones. El banco mantiene las repeticiones y marca las ausencias de perfil con `valid`. No permite medir falsas alarmas. El análisis debe resumirse por mano para tener en cuenta la dependencia entre las ocho configuraciones. Esta comprobación mide sensibilidad al cambio y no sustituye el examen en una población más amplia.

```bash
bash velocidad412.sh render
bash velocidad412.sh extract
```

El [generador de control](velocidad412.py) escribe en `build/ciclos408/velocidad/velocidad412.npz`. Se mantiene separado del entrenamiento, la elección de reglas y la calibración.
