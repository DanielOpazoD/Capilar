# Auditoría independiente de Capilar 82

El programa usa exclusivamente Python estándar y las emisiones guardadas en Lecturas.json. No ejecuta el lector, no aprende parámetros y no verifica la fidelidad de la simulación. Desde el directorio de la ronda se pueden ejecutar estos dos comandos.

```sh
python3 -B auditoria/pruebas.py
python3 -B auditoria/pares.py
```

El primero usa solo ejemplos ficticios. El segundo lee Lecturas.json, comprueba la integridad de las series y escribe auditoria/Pares.json. Desde Python se puede importar `audit` desde `auditoria.pares` y llamar a `audit(rows)` con la lista de lecturas.

## Lecturas y denominadores

Cada mano se identifica por `seed` y aporta diez películas con distintas claves. Las posiciones 0 y 2 muestran cruces sin rebote y las posiciones 6 y 7 conservan ese T90 y agregan rebote. Las posiciones 1 y 3 son detenciones. Las 4 y 5 son controles nulo y activo. Las 8 y 9 presentan una detención larga con brillo y con rebote óptico aparente. La serie debe contener las diez posiciones, incluso cuando ambos lectores se abstienen.

- `global`, `prueba` y `testigo` describen el conjunto y cada brazo. Dentro de cada uno, `all` incluye todas las películas y `original` solo las posiciones 0 a 5. `rebound` contiene 6 y 7, y `optical`, 8 y 9. `slots` contiene las cifras por posición.
- `fast` comprende cruces de menos de 4 s. `long` incluye los de 4 s o más y `slow`, los de 6 s o más. El sufijo `Original` restringe el cálculo a cruces sin rebote. `bands` y `pairedBands` usan los límites inferiores 0, 3, 4, 6 y 8 s, con extremo superior excluido hasta la última banda. Estas categorías se basan en el T90 conocido y excluyen los controles sin cruce. Para valorar falsos positivos siempre se debe consultar también `all`.
- `camera` y `glove` desglosan las películas por cámara y uso de guante. Las comparaciones son descriptivas.
- Las claves `81` y `82` corresponden a las emisiones `base` y `event`. Una emisión sin cruce cuenta en `false_control`. Si el cruce existe, una emisión anterior al instante real de cruce, con tolerancia de 0,0000001 s, cuenta en `early`. Su suma es `fp`. `newFPs` contiene las claves de los falsos nuevos. Un falso corregido en otra película no compensa uno nuevo.
- `valid` cuenta las emisiones en cruces ya ocurridos. `hit` exige además error absoluto estrictamente menor de 0,50 s. `coverage` y `yield_hits` dividen válidas y aciertos respectivamente por todos los cruces. `precision` divide aciertos por válidas. `hitsPerEmission` los divide por todas las cifras, incluidos los falsos. `mae` promedia los errores absolutos entre las válidas. Los errores en películas comunes se resumen aparte en `commonMAE81` y `commonMAE82`.

## Pregunta primaria en parejas

En `global.paired.slow`, cada par cuenta una sola vez, con o sin cifra. `n` es el número de pares lentos. `81.bothHit` y `82.bothHit` cuentan los pares con acierto en **ambas** variantes. `gains` y `losses` cuentan las parejas que ganan y pierden esa condición al pasar de 81 a 82. Sus claves corresponden al video sin rebote. `delta.bothHitRate` y `ci.bothHitRate` expresan el cambio de fracción y su intervalo. Para todos los pares se sustituye `slow` por `total`.

Dentro de cada lector, `lostWhenRemoved` y `gainedWhenRemoved` cuentan los aciertos perdidos y ganados al retirar el rebote. `changed` identifica cambios de validez y `changedEmission` cambios de emisión, incluso si la cifra era prematura. `common` y `bothValid` cuentan los pares con dos fechas válidas. Solo en estos últimos se calcula el desplazamiento al retirar el rebote, es decir, el tiempo sin rebote menos el tiempo con rebote. `signedMean` conserva el signo. `meanAbsolute`, `median` y `max` resumen magnitudes absolutas. `shift` cuenta desplazamientos de al menos 0,20 s y `stableHit` exige aciertos en ambas variantes y desplazamiento inferior a 0,20 s.

## Incertidumbre

Todas las diferencias son 82 menos 81. Las tasas se expresan como fracciones. Multiplicar su diferencia por cien da puntos porcentuales. Se realizan 10.000 remuestreos con reemplazo de manos completas, conservando el tamaño por brazo dentro del estrato de interés y la correspondencia entre lectores. `ci` da los percentiles 2,5 y 97,5. Los cocientes sin denominador quedan nulos. `usableDraws` cuenta las réplicas con denominador en ambos lectores. Los intervalos de error y precisión, condicionales a que ambos lectores midan alguna vez, pueden ser frágiles con pocos casos. Los intervalos no corrigen por comparaciones múltiples ni permiten extrapolar a personas.
