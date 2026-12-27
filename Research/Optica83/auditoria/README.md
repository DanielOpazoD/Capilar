# Auditoría independiente de Capilar 83

El programa recalcula las métricas de los instantes guardados en Lecturas.json, sin acceder a los pesos, los perfiles de color ni las películas. Funciona con Python estándar. Desde el directorio de la ronda, ejecutar

```sh
python3 -B auditoria/pruebas.py
python3 -B auditoria/revisar.py
```

Las pruebas usan únicamente datos ficticios. El segundo comando lee Lecturas.json y escribe auditoria/Pares.json. La copia local pares82.py conserva las definiciones de la ronda anterior y se importa desde revisar.py. No se necesita una instalación de Capilar 82.

## Tres mediciones distintas

- `82B` corresponde a `base`, el comparador.
- `online` corresponde a la primera emisión única del reloj desde los perfiles, tras evaluar sucesivamente las ventanas. La disponibilidad de una predicción desde el perfil no demuestra causalidad en la extracción de imágenes.
- `83` corresponde a `event`, la emisión del lector híbrido final.

Cada registro incluye la identidad de la película y la mano, la intervención, el grupo, la cámara, el guante, el inicio y el T90 del simulador. Cada emisión incluye la duración estimada, la retirada estimada y el instante de anuncio. Un valor nulo en una vía indica abstención de esa vía. Se exigen 48 manos por brazo, diez películas por mano y claves únicas.

## Admisión, tiempos y aciertos

Los bloques `global`, `prueba` y `testigo` presentan el conjunto y cada brazo. Dentro de ellos, `all` incluye todas las películas, `original` los seis casos originales, `rebound` los dos cruces con rebote y `optical` los dos controles de detención con perturbaciones de luz. `slots` separa las diez intervenciones. `camera` y `glove` desglosan el conjunto por cámara y guante.

En cada subgrupo, `valid` exige cruce real y anuncio cuando ya ocurrió. El error absoluto `mae` y el percentil 90 `p90` se calculan entre las cifras válidas. `hit` exige además un error estrictamente menor de 0,50 s. `coverage` y `yield_hits` dividen las cifras válidas y los aciertos respectivamente por todos los cruces. `precision` divide los aciertos por las cifras válidas, y `hitsPerEmission` por todas las emisiones, incluidas las falsas.

Las categorías `fast`, `long` y `slow` seleccionan T90 menor de 4 s, de al menos 4 s y de al menos 6 s. El sufijo `Original` restringe a los cruces sin rebote. `bands` y `pairedBands` separan por límites inferiores 0, 3, 4, 6 y 8 s. Estos subgrupos excluyen los controles sin T90, por lo que su seguridad debe estudiarse asimismo con `all`.

## Riesgo de vigilar repetidamente las ventanas

`risk.online.cumulative` informa cuántas películas habían producido una primera emisión al llegar a cada plazo desde la retirada verdadera, en incrementos de 0,25 s hasta 10 s. Cada película cuenta como máximo una vez por plazo. Una emisión prematura sigue siendo prematura después del cruce. Los plazos son acumulativos, correlacionados y no deben sumarse. Las emisiones posteriores a 10 s quedan en el resumen total y se indican en `firstAfter10`. La auditoría no dispone de falsas alarmas repetidas tras la primera emisión. Los mismos cálculos para el lector final y el comparador describen únicamente la disponibilidad de sus resultados.

- `false_control` cuenta emisiones en películas sin cruce. `early` cuenta anuncios antes del cruce verdadero, aunque el valor predicho sea exacto. La tolerancia de comparación temporal es 0,0000001 s. La suma es `fp`.
- `leadWhenEarly` mide cuánto se adelantó el anuncio. `absErrorWhenEarly` mide el error absoluto de esas predicciones anticipadas. `delayWhenValid` mide la demora de anuncio tras el cruce. `underestimatedByHalfSecond` y `overestimatedByHalfSecond` cuentan las cifras válidas con desviación de al menos medio segundo por defecto o exceso. `clockBeyondObservation` identifica duraciones que exceden el tiempo transcurrido desde la retirada estimada al anunciarse.
- `newFPs` y `sharedFPs` identifican los falsos de 83 nuevos y compartidos con 82B. Las claves `onlineNewFPs` y `onlineSharedFPs` hacen lo mismo para el reloj desde perfiles. `risk.sharedAll` da los falsos comunes a las tres vías. Un falso corregido en una película distinta no anula uno nuevo.
- `risk.online.hands` calcula el riesgo de al menos un falso, uno nuevo o un anuncio anticipado por mano en todo el conjunto de ventanas y películas. Si no se observa ninguno, el límite unilateral exacto del 95 % bajo independencia entre manos es 1 menos 0,05 elevado a la potencia 1/n. Los intervalos empíricos de remuestreo pueden degenerar en cero en esas circunstancias.
- `reason.online` y `reason.83` agrupan el campo registrado `reason` solo entre las abstenciones correspondientes. La misma etiqueta de la película se usa en ambas vías y no necesariamente identifica la causa independiente de cada abstención. Se separan cruces, controles y bandas.

## Estabilidad e incertidumbre

`global.paired.slow` compara las fechas sin y con rebote en los pares lentos. `bothHit` exige acertar las dos versiones. `stableHit` exige además un desplazamiento menor de 0,20 s. Se incluyen todas las parejas en los denominadores, incluso si ninguna versión tuvo cifra. El desplazamiento se calcula solo con dos cifras válidas y se define como la fecha sin rebote menos la fecha con rebote. Para el conjunto de pares usar `paired.total`.

La comparación principal indica el cambio de 82B a 83. Las diferencias del reloj desde perfiles frente a 82B están en `onlineComparison`. Las tasas e intervalos se expresan como fracciones. Multiplicar por cien da puntos porcentuales en las diferencias de tasas. `gainLoss.slow.83.pairs.ci` proporciona además los intervalos de los aciertos ganados y perdidos por separado como fracciones de todos los pares del estrato. Para aciertos individuales usar `clips`. Las claves de rango disponibles son total, fast, long, slow y los límites inferiores de las bandas.

Los intervalos percentiles del 95 % usan 10.000 remuestreos con reemplazo de manos completas, estratificados por brazo, preservando la correspondencia entre versiones. Los cocientes sin denominador se devuelven como nulos. `usableDraws` informa cuántas réplicas permiten calcular cada diferencia. Las comparaciones son descriptivas, sin ajuste por multiplicidad ni validación clínica.
