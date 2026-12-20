# Capilar 82 · ¿Reconoce el llenado aunque el color no rebote?

**La versión 82 aumenta la cobertura global, pero no alcanza la meta en los rellenos lentos.** En los casos de seis segundos o más la única lectura adicional falló por poco. El error medio también aumentó. No hubo falsos nuevos frente a 81. Se conservó un falso de la versión anterior y no se modificó la aplicación instalada.

[Abrir el laboratorio interactivo](Panel.html) · [Ver las 1.200 lecturas](Comparacion.csv) · [Auditoría por mano](auditoria/Pares.json) · [Cómo reproducir](Reproducir.md)

## Qué significan los resultados

El tiempo empieza cuando se inicia la retirada del dedo del operador. El objetivo es el instante en que el tejido del pulpejo recupera el 90 % de su color según la curva latente de la simulación. El modelo ve el video, no esa curva. Las cifras nuevas son retrospectivas y requieren observar aproximadamente diez segundos tras soltar. No equivalen a una alarma en el instante del cruce.

Un acierto exige una medición con error absoluto menor de 0,50 s. La cobertura divide las cifras válidas por las películas con cruce, incluidas las rechazadas. Una emisión en un control sin cruce o antes del cruce real es un falso positivo. La exactitud de las cifras válidas y la de todas las emisiones se informan por separado.

## Examen principal

Los dos lectores analizaron las mismas 120 manos simuladas nuevas. Cada una produjo dos recuperaciones distintas, ambas con y sin rebote, y seis controles. Las 480 películas positivas representan 240 recuperaciones, de las cuales 80 duraron al menos 6 s. Las 720 negativas incluyen detenciones, ausencia de señal, recuperación activa sin cruce en la ventana y falsas recuperaciones ópticas.

| Indicador | Capilar 81 | Capilar 82 |
|---|---:|---:|
| Cifras válidas entre 480 películas positivas | 88 (18,33 %) | 116 (24,17 %) |
| Aciertos entre las cifras válidas | 75/88 (85,2 %) | 94/116 (81,0 %) |
| Aciertos entre todas las emisiones | 75/89 (84,3 %) | 94/117 (80,3 %) |
| Aciertos sobre todas las positivas | 15,63 % | 19,58 % |
| Error absoluto medio | 0,276 s | 0,299 s |
| Percentil 90 del error | 0,589 s | 0,651 s |
| Aciertos con y sin rebote en el mismo cruce | 28/240 | 38/240 |
| Aciertos en ambas versiones y cambio menor de 0,20 s | 26/240 | 35/240 |
| Falsos en controles | 1/720 | 1/720 |
| Emisiones prematuras | 0 | 0 |

Los intervalos del 95 % se obtuvieron con 10.000 remuestreos de manos, separados por brazo. El aumento de cobertura fue de 5,83 puntos porcentuales (intervalo de 3,33 a 8,54) y la diferencia en pares acertados de 4,17 puntos (1,67 a 7,08). La diferencia de error medio fue de +0,023 s (−0,010 a +0,058). La cobertura no puede bajar por diseño porque 82 conserva todas las emisiones de 81. De las 28 cifras añadidas, 19 acertaron y su error medio fue 0,372 s. Las cifras de la ronda anterior proceden de otra muestra y no sirven para comparar versiones directamente.

### Duración, contraste y guantes

Cada celda resume cifras válidas, aciertos y error absoluto medio en segundos. Las últimas cuatro filas reagrupan los mismos videos.

| Condición | Películas positivas | 81 | 82 |
|---|---:|---:|---:|
| Menos de 3 s | 172 | 55 · 49 · 0,244 | 76 · 66 · 0,250 |
| 3 a menos de 4 s | 68 | 9 · 7 · 0,317 | 12 · 7 · 0,432 |
| 4 a menos de 6 s | 80 | 9 · 8 · 0,306 | 12 · 10 · 0,398 |
| 6 a menos de 8 s | 80 | 9 · 7 · 0,285 | 9 · 7 · 0,285 |
| 8 a 9,5 s | 80 | 6 · 4 · 0,446 | 7 · 4 · 0,455 |
| Contraste ampliado | 240 | 63 · 57 · 0,238 | 82 · 70 · 0,266 |
| Contraste original | 240 | 25 · 18 · 0,372 | 34 · 24 · 0,379 |
| Con guante | 256 | 56 · 46 · 0,296 | 72 · 56 · 0,332 |
| Sin guante | 224 | 32 · 29 · 0,241 | 44 · 38 · 0,246 |

### Qué frenó los casos lentos

Desde los 6 s, la cobertura pasó de 15/160 a 16/160, con 11 aciertos en ambas versiones del lector. El error medio pasó de 0,350 a 0,360 s. Entre los 144 rechazos de 82, 81 no superaron el margen de admisión y 63 carecieron de evidencia suficiente o presentaron desacuerdo entre relojes. Sin rebote hubo tres aciertos en 80 casos, frente a ocho con rebote. Solo tres pares acertaron por ambos lados. La mejora robusta de los rápidos no se reprodujo en los lentos.

Los [diagnósticos internos](Resultados.json) ayudan a explicar el resultado. En el especialista, penalizar el desacuerdo entre pares redujo el cambio medio de la estimación de 0,097 a 0,034 s, pero aumentó su error de 0,953 a 0,987 s en los 160 perfiles lentos. Puede producir dos estimaciones estables y equivocadas. Al cortar el perfil medio segundo después del T90 verdadero, el reloj especializado con invariancia se desplazó en promedio 0,571 s y su error fue de 1,090 s. En 14 casos la ventana nominal alcanzaba más allá del último centro disponible. Este ensayo usa la referencia para definir el corte y solo mide el reloj interno. No demuestra causalidad de la cadena de video.

### Un falso que sobrevivió

En la mano 3690023, la detención con un cambio cromático local recibió una lectura de 8,92 s en ambos motores. La misma detención limpia y con destello blanco quedaron sin cifra. Puede compararse en el tercer escenario del panel. La puntuación de la película problemática fue 4,056, inferior al corte nuevo de 4,852. La lectura entró por la conservación de la fecha de 81.

Como [diagnóstico posterior](auditoria/Veto.json), exigir también ese corte a todas las lecturas heredadas habría rechazado el falso y seis aciertos previos, tres de ellos lentos. No se cambió el umbral. El mismo control habría retirado dos aciertos en el desafío adicional.

En el [desafío de iluminación simétrica](Desafio.csv) se repitieron un cruce largo y una detención en otras 24 manos, con tres condiciones de luz. Ambos lectores acertaron 2/24 sin intervención, 0/24 con destello y 2/24 con cambio cromático. Ninguna recuperación acertó en las tres condiciones. Hubo cero falsos en 72 controles. Esa cifra debe interpretarse junto con la escasez de lecturas.

## Qué se implementó y cómo se controló

El [método](Metodo.md) entrena un clasificador y un reloj separados, compara pares con y sin rebote, incluye detenciones con artefactos y añade un especialista en tiempos largos. Fable 5.2 propuso exponer también los cruces a las mismas alteraciones ópticas. Gemini Neon sugirió una transición gradual del experto y una prueba con el final del video oculto. Se incorporaron al diseño. No se envió video personal a la nube.

El [protocolo](Plan.md) y la [elección de la regla](Decision.md) precedieron al examen. La primera ejecución de la auditoría buscaba el denominador de lentos un nivel por encima de su ubicación real. Se corrigió la comprobación por lector, preservando el [sello inicial](SelloInicial.json). El [sello actualizado](Sello.json) cambia únicamente la huella del evaluador. Se comprobó con una comparación binaria que las 1.200 lecturas antes y después fueran idénticas.

Las seis GPU NVIDIA L4 de Google Cloud completaron doce redes, 57.600 pasos y 4.608.000 presentaciones de ejemplos repetidos. Las seis coincidieron durante 43,49 s. El [registro de ejecución](Nube.json) estima USD 0,38–0,58 por cómputo y compilación, según se incluyan las esperas. No se verificaron factura, créditos, transferencia, almacenamiento ni impuestos. Se eliminaron los recursos temporales y se restauraron permisos y servicios.

**Alcance.** El simulador verifica diferencias controladas de color y movimiento. Es una prueba técnica dentro de una familia de generadores. La grabación personal se volvió a leer localmente y el lector se abstuvo por falta de perfil. No hay estimación de precisión clínica ni comparación válida con un observador humano. Se mantuvieron intactas la reserva 2.1.5 y las aplicaciones de Mac y iPhone.

## Réplica independiente de la corrección 82B

Después de cerrar el examen principal, fijamos [otra prueba](replica/Plan.md) para aislar la corrección de la fecha. Se generaron otras 96 manos, cada una con una recuperación de 6 a 9,5 s con y sin rebote y cuatro controles. Se comparan las tres versiones sobre las mismas 576 películas. No se suman al examen anterior. La corrección combina la mediana temporal de los seis especialistas y dos regresiones. El peso crece gradualmente entre 4 y 6 s hasta 0,5 y el cambio máximo es de 0,25 s. No permite admitir más casos que 82.

| Versión | Cifras / 192 positivas | Aciertos | Error medio | Aciertos en ambas / 96 | Falsos / 384 |
|---|---:|---:|---:|---:|---:|
| 81 | 14 (7,29 %) | 10/14 | 0,344 s | 3 | 1 |
| 82 | 15 (7,81 %) | 11/15 | 0,324 s | 4 | 1 |
| 82B | 15 (7,81 %) | 12/15 | 0,282 s | 4 | 1 |

En 10 de 15 cifras, la corrección de 82B acercó el resultado a la referencia. El cambio medio de error fue de −0,042 s respecto a 82. El intervalo exploratorio del 95 % mediante 10.000 remuestreos de manos fue de −0,086 a −0,012 s. **Estas 15 cifras proceden de solo 11 manos.** El acierto adicional ocurrió con rebote. Sin rebote, tanto 82 como 82B acertaron solo 4 de 96. El mismo control con alteración cromática de la mano 3710054 produjo un falso en las tres versiones.

La principal limitación sigue siendo reconocer un final lento sin depender de un cambio óptico posterior. La reducción de error sobre pocas admisiones respalda seguir probando la corrección. No cambia la conclusión del estudio principal ni justifica sustituir el lector de la aplicación.

[Comparación por película](replica/Comparacion.csv) · [Resultado de la réplica](replica/Resultados.json) · [Código del lector 82B](lector82b.py)

## Controles de reproducción

Se releyeron individualmente 147 archivos de los dos primeros exámenes y 22 de la réplica, con todas las emisiones y una muestra de las abstenciones. Las diferencias máximas respecto a lotes fueron 0,0154 s y 0,0038 s respectivamente, redondeadas hacia arriba. Se conservaron las decisiones de emisión. El paquete contiene los registros recuperados por lotes y las diferencias individuales. En total se generaron 2.820 películas de 330 manos sintéticas entre desarrollo y los tres exámenes, sin contar los bancos históricos reutilizados.
