# Capilar 399 · Cuándo se conserva el color local

En los bancos simulados 384 y 390, al cambiar la luz sobre la misma recuperación, el contraste corregido por 399 varía **7,8 % y 5,0 % menos** que la mezcla de 378. El principal aporte procede de combinar referencias exteriores y de la falange. Las variables locales añaden muy poco para la iluminación y empeoran el contraste frente al movimiento. Conviene mantener 399 como canal complementario de investigación. Este ensayo por sí solo no prueba una mejora del T90, de la cobertura ni de los falsos positivos.

## Qué observa

`local399.extract(z)` obtiene 16 valores por cada una de las 38 ventanas de un perfil. Devuelve un tensor NumPy de tipo float32 y dimensiones N × 38 × 16. Rechaza entradas de forma incorrecta o valores no finitos en los perfiles y pone en cero los videos sin seguimiento válido.

- Los primeros 13 valores son el contraste de cada ancla del atlas de Capilar 80, situado en el centro y en dos anillos. Cada zona parte de la proyección de 0,74 g + 0,26 b de los dos canales de color relativos al rojo ya compensados por el procesamiento previo. Se resta la contaminación estimada, limitada a ±6 unidades, y se divide por 25.
- Se emplean ocho predictores generales. Seis proceden de los cambios logarítmicos RGB exteriores y de falange. Dos son diferencias cromáticas exteriores ponderadas por confianza y dispersión. A diferencia del detector 392, esta combinación aprende también del color de la falange.
- Siete predictores locales describen el rojo de cada corona, su interacción con la calidad de registro, el campo suavizado de b − 1,25 g y sus variaciones respecto a las tres primeras ventanas y al instante anterior. Se incluyen interacciones del campo con el desplazamiento del centro y la calidad de registro. La dirección 1,25 es una hipótesis cromática nominal. Puede excluir señal útil si cambia la cámara o el tejido.
- Dos salidas representan el gradiente del cambio del campo en los ejes del atlas. Otra mide inestabilidad aparente con la mediana zonal del desplazamiento penalizado por mala calidad de registro más el cambio absoluto del campo dividido por tres. La salida completa queda entre −3 y 4.

Los centros de las 13 anclas tienen radios 0, 0,78 y 1,49. Se asocian por orden a los tres resúmenes de 127 puntos del extractor 343. El segundo resumen corresponde al intervalo radial de 0,80 a 1,23, de modo que las cuatro anclas intermedias reciben información de una corona vecina. Es una aproximación espacial. Ni esos resúmenes ni el desplazamiento del centro proporcionan una deformación tridimensional medida. La normalización inicial usa tres ventanas, por lo que las primeras dos salidas requieren observaciones posteriores.

## Qué se entrenó

[El ajuste](ajustar399.py) usa 1.191 pares de los bancos históricos 360 y 378, con 100 manos simuladas en los cuatro conjuntos. Conserva la trayectoria, mano, movimiento y códec y varía la iluminación frente a la toma estable. Se exige seguimiento válido y el mismo inicio estimado en las dos tomas. Cada una de las 13 regresiones robustas aprende de las diferencias dentro de cada par, con mayor regularización de los siete términos locales. Las cinco iteraciones usan una transición de pérdida a 1,8 unidades. Los [coeficientes](Pesos399.json) quedan fijos antes del estudio. La inferencia procesa cada video de forma independiente.

## Prueba histórica

El [protocolo](Protocolo399.md) se aplicó a manos separadas de las del ajuste. Son bancos de desarrollo ya estudiados en rondas anteriores. El banco 384 aporta 640 perfiles válidos de 40 manos y su conjunto de estrés 200 de 100 manos. El 390 aporta 956 perfiles válidos de 960 de 24 manos. Las parejas comparten tomas y manos. El intervalo descriptivo del 95 % usa 5.000 remuestreos por mano, conservando todas sus parejas disponibles.

La tabla presenta la diferencia absoluta entre tomas, promediada entre 13 anclas, 38 ventanas y parejas. Menor es mejor. Se comparan el contraste de entrada, la mezcla de 378 y la salida de 399 sin y con los siete términos locales. Al quitarlos se mantienen los demás coeficientes. La última columna resta la mezcla de 378 del modelo completo. Las unidades son de contraste, distintas de los segundos.

| Banco y cambio | Pares usados / posibles | Entrada | 378 | 399 sin locales | 399 completo | Cambio frente a 378 e intervalo |
|---|---:|---:|---:|---:|---:|---:|
| 384 luz | 480 / 480 | 1,311 | 1,290 | 1,193 | 1,189 | −0,101 [−0,160 a −0,058] |
| 390 luz | 478 / 480 | 1,449 | 1,325 | 1,263 | 1,259 | −0,066 [−0,110 a −0,013] |
| 390 movimiento | 476 / 480 | 2,568 | 2,580 | 2,513 | 2,537 | −0,042 [−0,118 a +0,050] |
| 390 códec | 476 / 480 | 2,082 | 2,137 | 2,113 | 2,116 | −0,021 [−0,095 a +0,068] |

Con iluminación, la ventaja de incluir los términos locales sobre anularlos es menor de 0,005 en ambos bancos y los dos intervalos incluyen cero. Con movimiento empeoran el resultado en +0,024 [0,015 a 0,034]. El indicador de inestabilidad aumenta al añadir movimiento en 401/476 pares, frente a 434/476 para el propio desplazamiento del centro. También aumenta al cambiar la luz en 336/478 y al cambiar el códec en 302/476. Es poco específico.

### ¿Se pierde señal útil?

Se comparó una recuperación detenida con la trayectoria correspondiente que sigue recuperándose. Se esperaba un déficit mayor en la detenida, medido con la mediana espacial promediada en las últimas tres ventanas. El simulador aplica el límite de detención antes de interpolar. La prueba de correspondencia admite una sola diferencia inferior a 0,001 en la ventana que contiene la transición. Se mantienen todas las parejas alineadas y válidas. En 390 hubo un empate en cada método.

| Banco | Pares válidos / posibles | Orden esperado en entrada | 378 | 399 sin locales | 399 completo |
|---|---:|---:|---:|---:|---:|
| 384 | 160 / 160 | 142 | 141 | 137 | 141 |
| 384 estrés | 100 / 100 | 89 | 89 | 89 | 86 |
| 390 | 382 / 384 | 334 | 330 | 329 | 328 |

La pérdida de orden en estrés y en 390 muestra por qué la estabilidad de color es insuficiente para adoptar el método como único estimador. Identificar cuál de dos tomas conserva el mayor déficit tampoco equivale a detectar un falso final en una sola toma.

### Exploración adicional frente a 392

Tras el análisis anterior se separaron las parejas por ventana según la disponibilidad de la referencia de 392. Cuando ambas tomas disponían de ella, la discrepancia bajó de 1,329 a 1,069 en 384 (16.137 ventanas, 36 manos) y de 1,356 a 1,145 en 390 (13.099 ventanas, 18 manos). Cuando faltaba en ambas, comparar 392 daría una diferencia artificial de cero. Frente a 378, en ese subgrupo de 390 la discrepancia pasó de 1,589 a 1,569 con un cambio de −0,020 [−0,121 a +0,138] en solo ocho manos. Esta comparación exploratoria está condicionada por la selección de ventanas y por las distintas saturaciones de los métodos.

## Reproducción

Desde esta carpeta, con el entorno del proyecto y los perfiles históricos presentes, ejecutar

```sh
source entorno.sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$P" -Bu pruebas399.py
"$P" -Bu ajustar399.py
"$P" -Bu estudio399.py
"$P" -Bu soporte399.py
```

Las siete pruebas unitarias solo necesitan NumPy, [el extractor](local399.py) y sus pesos. El ajuste verifica el archivo existente antes de permitir su reutilización. Se reprodujeron en CPU los coeficientes y el [estudio](Estudio399.json) con igualdad exacta. El [desglose por soporte](Soporte399.json) se calcula por separado. Ninguno de estos análisis utiliza el banco de examen 400, videos clínicos ni la reserva 2.1.5.
