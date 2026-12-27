# Capilar 435 · Reloj especializado y alerta de prolongación

## Qué se puede concluir

En desarrollo simulado, el reloj condicional mejora 9 aciertos entre 7 y 8 s y pierde 9 entre 6 y 7 s. Hay una razón para usarlo selectivamente. El resultado por sí solo no demuestra mayor cobertura. El reloj estima el tiempo **suponiendo que hay recuperación**. Quedan a cargo de la política de 436 la detección del evento, el rechazo de controles, la decisión de lado y la comprobación de que el cruce ya ocurrió.

## Tres salidas por toma

- `time` corrige el residuo de la mediana de 430 mediante regresión robusta regularizada con pérdida seudo-Huber de escala 0,4 s. Utiliza las recuperaciones a ambos lados de 8 s.
- `before` parte de la estimación condicional de 430 para un cruce anterior a 8 s. Se desplaza hacia `time` en una fracción de hasta 0,6 según el promedio de dos regresiones logísticas. La primera iguala el peso de los intervalos 2–6, 6–7, 7–8 y 8–8,5 s. La segunda respeta las frecuencias de entrenamiento. Ningún tiempo se recorta artificialmente a 8 s.
- `late` es una puntuación separada. Una tercera regresión logística da doble peso a llegadas desde 8 s para reducir la infradetección. Es una alerta experimental. La ponderación impide interpretarla como una probabilidad clínica calibrada.

La entrada breve contiene 33 campos de 430 y cuatro señales del perfil. La ampliada añade 24 resúmenes temporales de las medianas de dos grupos de 13 puntos, normalizadas por contraste inicial, e interacciones con la puntuación de doble componente. Cada toma se procesa aisladamente.

## Evaluación histórica

Se usaron las 1.420 recuperaciones válidas de 2 a 8,5 s en 178 manos de los bancos 400, 418, 424 y 430. Incluimos tanto abstenciones como respuestas de 430 para reducir el sesgo que produciría ajustar solo con las cifras ya emitidas. Cada banco se predice con los otros tres, verificando la separación de manos. Las redes de 430 ya habían visto 406 y 412. Se generan salidas en esas dos series para mantener la alineación de las filas, pero se excluyen del ajuste y de esta tabla. Los equipos históricos permanecen fijos. Se exploraron pesos de clases, regularización e interacciones sobre los mismos bancos, así que la comparación sigue siendo de desarrollo.

| Grupo | Tomas | MAE de mediana → time, s | MAE de before 430 → 435, s | Brier de p8 → late | Aciertos de before 430 → 435 |
|---|---:|---:|---:|---:|---:|
| 6 a menos de 7 s | 384 | 0,709 → 0,619 | 0,479 → 0,504 | 0,099 → 0,107 | 222 → 213 |
| 7 a menos de 8 s | 384 | 0,486 → 0,419 | 0,418 → 0,397 | 0,246 → 0,245 | 275 → 284 |
| 8 a 8,5 s | 368 | 0,449 → 0,567 | — | 0,249 → 0,226 | — |
| 7,8 a 8,2 s | 296 | 0,366 → 0,410 | — | 0,277 → 0,258 | — |
| Todos | 1.420 | 0,640 → 0,584 | — | 0,160 → 0,158 | — |

MAE es el error absoluto medio. Brier es la media del error cuadrático de la puntuación frente al indicador de T90 ≥ 8 s. Un acierto condicional requiere cifra menor de 8 s y error absoluto menor de 0,5 s. Se comparan las salidas internas en todos los ejemplos válidos de cada franja, independientemente de la decisión final. La franja 7,8–8,2 s se solapa con dos filas anteriores.

| Banco apartado | MAE de before en 7–8 s | Aciertos de before en 7–8 s | Brier en 7,8–8,2 s |
|---|---:|---:|---:|
| 400 | 0,380 → 0,361 | 74 → 74 | 0,343 → 0,323 |
| 418 | 0,376 → 0,386 | 74 → 77 | 0,256 → 0,221 |
| 424 | 0,439 → 0,422 | 69 → 69 | 0,236 → 0,232 |
| 430 | 0,476 → 0,419 | 58 → 64 | 0,276 → 0,256 |

En las 333 abstenciones previas de 7 a menos de 8 s, el MAE de `before` baja de 0,393 a 0,372 s. En las 51 respuestas previas baja de 0,575 a 0,557 s. Entre los 368 verdaderos prolongados, las puntuaciones inferiores a 0,1 bajan de 14 a 1. Sin embargo, la alerta de 0,5 o más afectaría a 12 de las 51 respuestas previas de 7–8 s frente a 3 antes. No conviene vetar automáticamente esas respuestas.

## Reproducción

Tras generar los tres históricos con `historico432.py`, desde esta carpeta se ejecuta lo siguiente.

```sh
source ./entorno.sh
"$P" -B reloj435.py
"$P" -B pruebasReloj435.py
```

`Reloj435.json` registra los resultados por banco. `Pesos435.npz` se ajusta con los cuatro bancos de desarrollo y se usa solo en inferencia. Las predicciones históricas de la política se leen de `$Z6/reloj435.jsonl` y mantienen fuera del ajuste cada banco evaluado.
