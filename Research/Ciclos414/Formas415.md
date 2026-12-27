# 415 · La misma recuperación bajo dos cinéticas

Una llegada de tipo Hill y una de dos velocidades pueden cruzar el 90 % en el mismo momento y mostrar déficits de color diferentes durante el resto de la toma. Para aislar esta diferencia se mantienen fijos la mano, la iluminación, la posición, el movimiento programado, el contraste, la compresión y la retirada. Se comprueba en la trayectoria latente de cada película que el primer cruce ocurra en el cuadro previsto a 30 Hz.

## Diseño del entrenamiento

Las 24 manos simuladas con semillas 30903001 a 30903024 aportan tres tiempos cada una. Por cada tiempo se generan dos familias, dos combinaciones de luz y movimiento y dos ajustes H.264, CRF 18 y 28. Se comprueba por huella que ambas compresiones provienen del mismo flujo RGB. El RGB anterior a la retirada se conserva en las 32 películas de cada mano. La compresión puede alterar retrospectivamente los cuadros.

| Posición dentro de la escena | T90 mínimo | Media | T90 máximo |
|---|---:|---:|---:|
| Primera | 4,70 s | 5,80 s | 6,63 s |
| Segunda | 6,73 s | 7,36 s | 7,90 s |
| Tercera | 8,03 s | 8,34 s | 8,70 s |

Hay 56 tiempos distintos entre las 72 asignaciones. Los saltos entre las dos primeras duraciones van de 0,30 a 2,80 s y entre las dos últimas de 0,17 a 1,83 s. La tercera posición siempre queda del lado prolongado. La posición y los índices de emparejamiento solo se usan para construir la supervisión. No se deben pasar como atributos de entrada al lector. Los 192 controles se detienen al 88, 89, 89,5 o 89,9 % tras iniciar el curso de una de las tres velocidades. Ocho manos aportan controles para cada posición.

## Índices del entrenamiento

En `build/ciclos414/trios/trios415.npz`, X conserva las 38 ventanas y los 124 canales por video. La columna 0 de labels representa T en segundos, con cero para detención. Las columnas 1 y 2 indican detención y forma doble. Las columnas 3 a 40 representan el déficit de color alineado con la retirada detectada. La columna 41 apunta a la llegada o detención correspondiente y vale −1 si el emparejador histórico rechaza la comparación.

- Cada fila de `trios` contiene los índices de tres llegadas en orden temporal creciente bajo la misma familia y escena.
- Cada fila de `formas` enlaza una llegada Hill en la primera columna con su llegada doble en la segunda, a igual T90 y con los mismos parámetros de la toma.
- Los índices se refieren a la matriz original de este archivo. Si se reordenan las tomas o se concatenan matrices, también se debe ajustar la numeración de las parejas y los tríos.

## Qué se pierde en la compresión

En dos escenas, la llegada y su detención opuesta producen exactamente el mismo archivo MP4. Ambas son de tipo doble, con contraste de 1,1, luz descendente y CRF 28.

| Semilla | T90 de la llegada | Techo de la detención | Movimiento |
|---|---:|---:|---:|
| 30903003 | 8,17 s | 89,5 % | 1 |
| 30903016 | 5,43 s | 89,0 % | 0 |

Se retiraron de entrenamiento los cuatro archivos de estas dos parejas. La identidad binaria implica que el video por sí solo no permite decidir cuál trayectoria lo generó. La exclusión evita entrenar con etiquetas contradictorias y no demuestra que los demás controles sean separables. Los pares y los tríos comparten manos y fotogramas, por lo que la unidad independiente de este diseño sigue siendo la mano simulada.

## Auditoría de 415

Los 764 MP4 restantes se pudieron leer. Las comprobaciones de procedencia cruzaron semillas y huellas con las 11.624 filas de evaluación de 370 a 412, incluida 370R, y con los conjuntos locales de entrenamiento por tríos y de velocidad de 408. No se encontraron coincidencias. Hay 15 manos simuladas con guante y 9 sin él. En 510 archivos la retirada detectada coincide con el cuadro previsto y en 254 se adelanta un cuadro. Dentro de los tríos y de los pares de formas la retirada detectada coincide en todos sus miembros.

| Unidad | Disponibles | Diseñadas |
|---|---:|---:|
| Llegadas | 574 | 576 |
| Detenciones | 190 | 192 |
| Pares llegada y detención | 186 | 192 |
| Tríos Hill | 96 | 96 |
| Tríos de dos velocidades | 94 | 96 |
| Pares de ambas formas al mismo T90 | 286 | 288 |
| Pares de tríos completos | 94 | 96 |

En la mano 30903005, cuatro controles Hill de techo 88 % no superaron la prueba de trayectoria compartida. La mayor diferencia del déficit muestreado respecto de la trayectoria de llegada recortada fue 0,0000992. Se mantuvo la tolerancia previa de 0,00002. Esas cuatro detenciones sirven como ejemplos individuales, sin forzar su emparejamiento.

## 418 · Sensibilidad al tiempo y a la forma

El diagnóstico independiente de 12 manos simuladas con semillas 30904001 a 30904012 utiliza tres T90 exactos de 6,5, 7,5 y 8,5 s. Las 288 películas tienen huellas distintas y todas pudieron leerse. Seis manos usan guante y las otras seis no. Se obtuvieron 96 tríos completos, 48 de cada forma, y 144 parejas de igual T90. La retirada detectada coincide dentro de cada trío. En 156 tomas coincide con la simulada y en 132 se adelanta un cuadro. Por diseño todos los videos llegan al 90 %. Este conjunto permite medir la respuesta del reloj a cambios de tiempo y de forma. Para estimar falsos positivos, cobertura y abstención se necesita la evaluación separada con controles y la política de decisión completa.

`diagnostico418.py` exige el sello antes de inferir y escribe `Velocidad418.json`. Para cada lector se calculan los cambios entre posiciones sucesivas, la diferencia entre los extremos (ideal 2 s), su error absoluto medio, la proporción de tríos en orden estricto y la diferencia entre las dos formas en la respuesta a esos 2 s. En la mediana se añade el error absoluto del T90 y la separación entre doble y Hill en los 144 pares de igual T90. Un sesgo de forma cercano a cero puede ocultar desviaciones individuales, por lo que se informa además la media de las distancias absolutas. En `speed` solo se evalúan diferencias dentro de la misma escena y forma, y se comparan esas diferencias entre formas. Sumar una constante distinta a cada trío deja sus resultados invariantes.

Los intervalos descriptivos del 95 % usan los percentiles 2,5 y 97,5 de 10.000 remuestreos de 12 manos con reemplazo y semilla 418. Cada mano conserva sus 24 videos relacionados. Los cambios frente a 412 se calculan por mano antes del remuestreo. La incertidumbre se refiere a estas familias del simulador y doce manos, sin validación clínica.

## Reproducción local

Desde `Capilar/Research/Ciclos414` con las dependencias de 402 y 408 instaladas.

```bash
source ./entorno.sh
bash trios415.sh render
bash trios415.sh extract
bash velocidad418.sh render
bash velocidad418.sh extract
"$P" -B -m unittest pruebas415
```

La evaluación requiere previamente los pesos y el sello de 418. Con ellos se ejecuta `"$P" -B diagnostico418.py`.
