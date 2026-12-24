# 424 · ¿Se conserva el tiempo cuando cambia la forma de recuperación?

El diagnóstico estudia dos preguntas. Al alargar en dos segundos la recuperación de la misma mano, ¿cuánto se mueve cada reloj? Al cambiar la forma de la recuperación manteniendo el T90, ¿cuánto se desplaza su estimación? Un reloj constante puede ser estable ante la forma y, a la vez, no detectar que cambia el tiempo. Por eso los resultados se interpretan juntos.

## Diseño

Las 12 manos simuladas de semillas 31004001 a 31004012 se reservan para el diagnóstico. Cada una aporta 24 películas. Se cruzan tres T90 exactos de 6,5, 7,5 y 8,5 s, dos formas de recuperación (Hill y doble), dos combinaciones de iluminación y movimiento y dos niveles de compresión H.264 (CRF 18 y 28). El generador reutiliza los componentes de 415 sin generar ejemplos de entrenamiento ni detenciones.

En `build/ciclos420/velocidad/velocidad424.npz`, `X` contiene 38 ventanas de 124 canales por película. Se conserva la estructura de 418. Antes de inferir se exigen 288 lecturas válidas. Las etiquetas, las semillas y los índices de emparejamiento se usan para comprobar el diseño y evaluar las salidas. El predictor recibe únicamente `X`.

- **96 tríos**. Cada fila de `trios` identifica las tres duraciones en orden ascendente, manteniendo los demás factores de la toma.
- **144 pares**. Cada fila de `formas` identifica una llegada Hill y una doble al mismo tiempo y en la misma escena.
- **48 pares de tríos**. Permiten comparar el cambio de extremo a extremo entre las dos formas, incluso cuando se desconoce el origen de cada reloj.

## Cómo leer Velocidad424.json

El bloque `418` usa el conjunto anterior. Los bloques `ancla`, `gradiente`, `zonas`, `ambos` y `conjunto` son los lectores nuevos. Las métricas de primer nivel de cada bloque describen la mediana. El subbloque `anchored` aplica las mismas métricas al reloj con ancla absoluta. `speed` solo admite diferencias dentro del trío. Una constante distinta por trío no cambia ninguna métrica de este último reloj.

En el entrenamiento 420, el reloj absoluto se calcula sumando 7 s al valor relativo. Por construcción, ese desplazamiento conserva la ordenación y los cambios temporales, salvo redondeo numérico. Una mejora simultánea de esos contrastes en `speed` y `anchored` cuenta como una sola observación. El valor adicional de `anchored` consiste en poder medir el error absoluto y el sesgo respecto del T90 real, y compararlos con la mediana.

| Campo | Qué cuantifica | Referencia ideal |
|---|---|---:|
| `ordered` | Tríos en orden estrictamente creciente | 96 |
| `delta` | Cambio medio entre 6,5 y 8,5 s | 2 s |
| `maeDelta` | Media del error absoluto de ese cambio | 0 s |
| `firstStep`, `secondStep` | Cambio en cada tramo consecutivo | 1 s |
| `formaDeltaAbs` | Diferencia absoluta de los cambios entre ambas formas | 0 s |
| `mae` | Error absoluto medio de los tiempos | 0 s |
| `mae65`, `mae75`, `mae85` | Error absoluto medio en cada duración | 0 s |
| `bias65`, `bias75`, `bias85` | Media de estimación menos tiempo real en cada duración | 0 s |
| `formaMAE` | Diferencia absoluta media entre doble y Hill a igual T90 | 0 s |

`vs418` resta la mediana de 418. `vsMedian` resta la mediana del propio modelo. `vs418Speed` resta las diferencias temporales del reloj relativo anterior. Una variación negativa en el error absoluto indica una mejora. El signo del sesgo indica adelanto o atraso. Se informa cada cambio junto a un intervalo percentil del 95 % por 10.000 remuestreos de 12 manos con reemplazo y semilla 424. Al comparar modelos se resta primero dentro de la misma mano. Cada remuestreo conserva juntas sus 24 tomas.

El diagnóstico usa solo recuperaciones que llegan al 90 %. Para saber si el cambio mejora la cobertura o genera falsos positivos se necesita el banco separado con detenciones y la política de decisión. Los intervalos describen la variación entre estas manos simuladas. No constituyen validación clínica.

## Reproducción

Desde `Capilar/Research/Ciclos420` con las dependencias de los ciclos anteriores instaladas.

```bash
source ./entorno.sh
bash velocidad424.sh render
bash velocidad424.sh extract
"$P" -B -m unittest pruebasVelocidad424
```

Las pruebas utilizan predicciones ficticias y comprueban la invariancia ante desplazamientos, las comparaciones pareadas de los cinco modelos, el rechazo de entradas inconsistentes y el remuestreo por mano. La evaluación se ejecuta después del sellado con `"$P" -B diagnostico424.py`. Antes de leer las matrices y predecir se exige `lector424.verify()`.
