# Auditoría pareada de Capilar 84–88

Este programa compara lecturas ya producidas sobre simulaciones. No entrena, elige umbrales ni abre vídeos. Solo necesita Python 3.9 o posterior con la biblioteca estándar.

Desde `Research/Ciclos84` se ejecuta así.

```sh
python3 -B auditoria/pruebas.py -v
python3 -B auditoria/medir.py Lecturas.json Pares.json
```

La CLI acepta una ruta de entrada y otra de salida. Devuelve un error si la estructura no es válida. Si se completa, escribe el JSON por reemplazo y emite un resumen por consola. Un rechazo experimental es un resultado válido del programa, con `pass=false`. Para automatizar la elección hay que consultar ese campo además de comprobar el éxito del comando. `sha256` identifica los bytes exactos de la entrada. El orden de las filas no afecta a las métricas.

## Entrada

Una lista JSON de 480 filas (48 manos) o 960 (96 manos), con la mitad de las manos por brazo. Cada `seed` identifica una mano y debe tener exactamente diez posiciones `slot`, cada una con `key` única. `arm` debe ser `prueba` o `testigo`, y mantenerse junto con `camera` y `glove` (booleano) en toda la mano. Los tiempos son segundos. `start` indica la retirada simulada en el vídeo y `T` el T90 simulado relativo a ella, o `null` para un control sin cruce. `mode` y otros metadatos son opcionales para el auditor.

| Posiciones | Señal |
|---|---|
| 0, 6 | Rápida completa, sin y con rebote. Mismo inicio y mismo T90 de 1,25 a menos de 4 s. |
| 2, 7 | Larga completa, sin y con rebote. Mismo inicio y mismo T90 entre 4 y 9,5 s. |
| 1, 3 | Detenciones rápida y larga |
| 4, 5 | Nulo y todavía activo |
| 8, 9 | Detención con brillo y con aparente rebote óptico |

Las cuatro claves obligatorias de lectura son `origin` (82B), `anchor` (83 congelado), `base` (campeón previo congelado) y `event` (candidato). Cada una vale `null` si se abstiene o contiene `t90` (duración estimada, mayor que 0 y hasta 10), `at` (instante de anuncio en el vídeo) y `onset` (retirada estimada en el vídeo). No se evalúan ventanas intermedias ni se supone que el lector final sea causal.

## Cómo se decide

Un falso positivo (FP) es una cifra en un control o un anuncio anterior al cruce verdadero (`at + 1e-7 < start + T`). Una cifra posterior o simultánea en un caso que cruza es válida. Un acierto exige además error absoluto **menor que 0,5 s**, sin redondear. `precision` es aciertos entre válidos. `coverage` es válidos entre casos con cruce. `yield_hits` es aciertos entre casos con cruce. `hitsPerEmission` incluye los FP en el denominador. `mae` es el error absoluto medio de las cifras válidas, en segundos. `commonMAEBase` y `commonMAEEvent` restringen la comparación a las mismas lecturas válidas para ambos lectores.

Cada pareja contribuye una vez. `bothHit` requiere aciertos en ambas variantes, y `stableHit` requiere además que al quitar el rebote la cifra se desplace menos de 0,2 s (tolerancia numérica de 1e-12 s en el límite). El denominador de las tasas de ambos criterios incluye todas las parejas, incluso si hubo abstención. `shiftRate` usa las parejas con dos cifras válidas. El signo del desplazamiento es sin rebote menos con rebote.

La puerta experimental principal `pass` es la conjunción de los siguientes requisitos.

1. Ninguna clave con FP nuevo respecto de `base` y ninguna respecto de `anchor`, incluyendo anticipaciones. Corregir otro FP no compensa uno nuevo.
2. En el total y también en los lentos (T90 ≥6 s), al menos tantos válidos, aciertos, parejas con dos aciertos y precisión como la base. El MAE no puede subir en ninguno de los dos grupos. Se requieren casos con cruce, parejas y cifras válidas de ambos lectores en cada grupo.
3. Aumento global de válidos o aciertos, o descenso global del MAE superior a 1e-12 s.

`gate.checks`, `gate.failed`, `gate.missingDenominators` y `gate.strict` explican la decisión. Un empate completo conserva la base. `gate.nonInferior` resume las desigualdades observadas sin exigir mejora estricta. Es una comparación descriptiva y carece de margen o prueba estadística de no inferioridad. La estabilidad adicional y las cifras posteriores a diez segundos (`firstAfter10`) o posteriores al propio instante de anuncio (`clockBeyondObservation`) son diagnósticos auxiliares.

## Réplicas

- `replication.prueba` y `replication.testigo` aplican toda la puerta por separado en cada brazo, incluida la mejora estricta. `replication.pass` exige que la puerta global y ambas pasen. `replication.noRegressionBoth` admite empates por brazo, manteniendo los demás requisitos y denominadores. Un brazo sin suficientes datos impide declarar réplica estricta.
- `vs83` y `replication.vs83.{prueba,testigo}` repiten la comparación global y por brazo con 83 como referencia de eficacia. En todas las comparaciones se conservan las dos restricciones de FP. Estas claves no endurecen la selección experimental contra la base.
- Para una réplica independiente se deben congelar candidato, comparador, política y auditor antes de abrir las 96 manos de confirmación. Hay que verificar fuera del auditor que las semillas, vídeos y perfiles no se hayan utilizado en entrenamiento, selección u otras pruebas. Se informa el resultado completo de esa nueva ejecución, tanto si confirma como si contradice el desarrollo. Para afirmar mejora estricta replicada frente a 83 se exige que pasen la puerta global `vs83` y las dos puertas por brazo de `replication.vs83`. Si se cambia el candidato después de ver los datos, ese conjunto pierde su condición de confirmación.

## Lectura del JSON

- `global`, `prueba` y `testigo` tienen bloques `all` (incluye los controles), `fast` (<4 s), `long` (≥4 s), `slow` (≥6 s), `original`, `rebound`, `optical`, `slots` y `bands`. Las bandas comienzan en 0, 3, 4, 6 y 8 s y excluyen el extremo derecho. `paired.total`, `paired.fast`, `paired.long`, `paired.slow` y `pairedBands` muestran parejas. En la raíz, `glove.true`, `glove.false` y `camera` describen los subgrupos disponibles.
- Cada bloque informa las cuatro versiones. `delta` es candidato menos base. `gainKeys` y `lossKeys` identifican los cambios de acierto. Para parejas se usa la clave de la variante sin rebote. `newFPs` y `newFPsAnchor` enumeran FP nuevos contra base y 83. `sharedFPs` y `recoveredFPs` tienen también la variante con sufijo `Anchor`.
- `ci` resume 10 000 remuestreos de manos completas elegibles con reemplazo dentro de cada brazo, manteniendo el emparejamiento de lecturas y el tamaño de cada estrato. Se calculan percentiles 2,5 y 97,5 sobre la diferencia de tasas o de MAE. `gainRate` y `lossRate` son tasas separadas de ganancias y pérdidas. La semilla es fija. Se incluyen intervalos para el total y lentos en cada brazo y en conjunto, además de rápidos y largos en conjunto. En el total y lentos globales, `ciVs83` contrasta con la referencia congelada. `usableDraws` y `usableDrawsVs83` cuentan réplicas con denominadores definidos. Un valor indefinido se guarda como `null`.
- `global.risk.anyNewFP.base` y `global.risk.anyNewFP.anchor` cuentan manos con al menos un FP nuevo. Si no hay ninguno, `upper95IfZero` es el límite binomial unilateral de 95 % para manos independientes de riesgo homogéneo. Ese supuesto es orientativo en estas simulaciones estratificadas.

Los intervalos son descriptivos y no corrigen la selección sucesiva a lo largo de las cinco rondas. Cero falsos positivos observados no demuestra riesgo cero. Estos resultados no constituyen validación clínica.
