# 426 · Conservar la sensibilidad al cambio de velocidad

El reloj relativo de 418 aprende diferencias entre velocidades de la misma mano. Su valor en un video aislado puede tener un origen distinto al de otra piel o iluminación. Se congelaron las 16 redes de 418. Para cada toma, el nuevo reloj suma a la señal de velocidad un origen estimado a partir de las 124 señales en tres periodos, su desviación temporal y 42 salidas auxiliares de 418. La velocidad entra una sola vez, con coeficiente uno. No se utiliza la identidad de la mano, la codificación ni una segunda grabación para hacer la lectura. El resultado está condicionado a que exista recuperación. Por sí solo no confirma un cruce.

## Cómo se estima el origen

Se ajusta una regresión del tiempo real menos la salida de velocidad. Se estandarizan las 538 variables en la muestra de ajuste y se limitan a cuatro desviaciones. Se penalizan el tamaño de los coeficientes y la variación del origen entre los extremos del mismo trío. Finalmente se impone que la variación **media** del origen entre 6,5 y 8,5 s sea cero en los tríos de entrenamiento. Esta restricción conserva la diferencia media del reloj congelado en desarrollo, sin garantía de que se conserve en cada escena o mano nueva. La regla y los dos pesos de regularización se eligieron explorando variantes en datos históricos.

La calibración usa 864 películas de los tríos de 412, 418 y 424 y otras 1.360 recuperaciones válidas desde 5,8 s de los bancos 400 a 418. No hay controles en el ajuste del origen. Por eso tampoco corresponde interpretar sus segundos como prueba a favor de una recuperación. Los casos de menos de 5,8 s están fuera del dominio de ajuste.

## Desarrollo por grupos

Cada diagnóstico de velocidad se dejó fuera por turno. Para medir el error en los demás videos se retiraron juntos los 1.360 casos históricos. Los modelos anteriores se mantienen fijos. La selección del método ya vio estos resultados y requiere una prueba en manos nuevas.

| Lectura | Separación media al sumar 2 s | Error en la separación | Tríos ordenados de 288 | Error en tríos | Error en 1.360 casos |
|---|---:|---:|---:|---:|---:|
| Mediana 418 | 0,802 | 1,198 | 233 | 0,608 | 0,547 |
| Reloj con origen 426 | 1,636 | 0,702 | 235 | 0,779 | 0,899 |
| 20 % del reloj con origen y 80 % de la mediana | 0,969 | 1,032 | 233 | 0,580 | 0,555 |

Todos los errores son medias de valores absolutos en segundos. El reloj relativo de 418 daba una separación media de 1,787 s. El ajuste final conserva exactamente ese promedio en entrenamiento. En los tríos excluidos, el nuevo reloj recupera buena parte de la diferencia pero pierde exactitud en la cifra absoluta. La mezcla es una comparación descriptiva, sin autorización para aumentar por sí misma la cobertura.

## Reproducción

Con los archivos intermedios de 412, 418 y 424 disponibles, ejecutar desde el directorio de esta ronda.

```bash
source ./entorno.sh
"$P" -B ancla426.py
"$P" -B -m unittest pruebasAncla426
"$P" -B fuera426.py
```

El último comando necesita también screen.npy y extra424.jsonl de historico426.py. Genera fixed-oof.npy con una lectura auxiliar por cada una de las 4.800 tomas históricas, incluso si después se descartan por seguimiento inválido. Para cada bloque de 960 excluye ese banco completo del ajuste del origen. Los tríos de velocidad son otros tejidos y se mantienen. Debe conservarse el filtro de validez de la política. Los pesos finales son [Pesos426.npz](Pesos426.npz). [Resultados de desarrollo](Ancla426.json).
