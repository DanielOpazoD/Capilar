# Decidir bajo incertidumbre en Capilar

[Explorar las decisiones](Decisiones.html) · [Resultados numéricos](resultados.json) · [Código](comparar.py)

## Qué se preguntó

Reanálisis exploratorio de las mismas predicciones del examen 173. ¿Qué probabilidad asignamos a que el 172 consiga más aciertos por recuperación que el 166, con la mezcla observada de escenarios? ¿Y si exigimos además que baje el error medio entre las mediciones que emite cada uno? No se reentrenó ningún motor ni se eligieron umbrales.

El protocolo original decidió por varios requisitos simultáneos de precisión, cobertura y seguridad. La prueba de signos dio p = 0,508 al comparar las seis manos que ganaron aciertos con las tres que los perdieron. Otras 231 empataron. Esa prueba no mide el tamaño del cambio ni la probabilidad de que una versión sea mejor. La [American Statistical Association](https://www.amstat.org/Asa/Files/pdfs/p-valuestatement.pdf) explica los límites de interpretar un umbral de significación como una decisión.

## Qué muestran los datos

El [bootstrap bayesiano de Rubin](https://people.eecs.berkeley.edu/~jordan/sail/readings/rubin.pdf) se aplicó por separado a 96, 48 y 96 manos sintéticas de los tres bancos. Cada una de 100.000 extracciones reasigna peso a manos completas con Dirichlet(1,…,1) en cada banco, normalizando a su tamaño inicial. Se preservan todas las variantes de una mano y su emparejamiento entre versiones. Se suman numeradores y denominadores ponderados antes de calcular cocientes. Se asume intercambiabilidad de las manos dentro de cada banco y se fija la mezcla de escenarios. No se extrapola a una población de pacientes.

| Magnitud del 172 menos la del 166 | Cambio observado | Intervalo creíble central del 95 % | Probabilidad de mejora |
|---|---:|---:|---:|
| Cobertura | +0,58 pp | +0,05 a +1,24 pp | 98,4 % |
| Aciertos sobre todas las recuperaciones | +0,46 pp | −0,25 a +1,31 pp | 89,6 % |
| Aciertos entre las cifras emitidas | −0,27 pp | −4,50 a +4,18 pp | 43,4 % |
| Error absoluto medio entre las cifras | +0,028 s | +0,004 a +0,060 s | 1,1 % |

La probabilidad conjunta de aumentar los aciertos y reducir el error medio fue 1,1 %. En el banco principal fue 64,9 % y en el reto lento, cerca del 0,1 %. Son comparaciones de estrategias completas, cada una con sus propias abstenciones. Las cantidades enviadas al gráfico se calculan en cada extracción conjunta. Los valores extremos pueden surgir de muy pocos casos discordantes. El remuestreo solo da peso a manos ya observadas y no detecta fallos inéditos. Por eso no se informa una probabilidad de riesgo cero. El falso histórico bajo deriva sigue abierto.

Al asignar +1 al acierto, 0 a la abstención, −1 al error entre 0,50 y menos de 1 s y −c al error de 1 s o mayor, la diferencia total observada es 4 − c. En el banco principal es 6 + c, en deriva es −c y en el reto lento es −2 − c. Esta elección didáctica permite explorar prioridades. Los falsos en controles y los anuncios previos al cruce son restricciones independientes en el código. Un error de fecha en una emisión posterior al cruce se contabiliza por magnitud.

## Propuesta para cada video

1. Estimar por separado la probabilidad de seguir el tejido correcto, la evidencia de un cruce en cada intervalo, la posibilidad de recuperación aún incompleta y la de imagen insuficiente. Una toma insuficiente nunca implica un relleno prolongado. Conservar las posibilidades de iluminación y movimiento simultáneos con la recuperación.
2. Comparar dos modelos con el mismo tiempo transcurrido. Uno ve el pulpejo y las referencias independientes. El otro solo ve el reloj y las variables de captura. Cuantificar cuánto cambia la distribución del T90 gracias a los píxeles y si mejora la predicción fuera de muestra. En parejas de prefijos idénticos, las predicciones causales deben coincidir hasta la primera diferencia, con todo el seguimiento calculado desde ese prefijo.
3. Elegir, si hay evidencia suficiente del evento, el centro de la ventana de ±0,5 s con más masa posterior. Separar el tiempo pronosticado de la confirmación. Si dos momentos separados son plausibles, evitar situar el final en el hueco entre ambos. Evaluar por separado la mediana, óptima para pérdida absoluta, y la ventana, dirigida a maximizar aciertos.
4. Comparar el riesgo esperado de entregar una cifra, un intervalo, una categoría de duración, abstenerse o esperar medio segundo. Incluir el costo de la espera y limitar la observación a 10 s. Para informar ≥8 s se requiere evidencia de que seguía sin cruzar a los 8 s y seguimiento fiable. Si la incertidumbre es óptica, pedir otra toma puede aportar más que seguir grabando.
5. Aprender y calibrar en manos separadas de desarrollo. Variar deliberadamente la frecuencia previa de recuperaciones lentas, falsas mesetas y fallos de seguimiento. Comprobar en manos nuevas la calibración por escenario, la puntuación de Brier, el error por recuperación, la cobertura, los grandes errores, la demora y las identidades de falsos. Mantener la prueba de deriva histórica. Dejar el examen 173 y la reserva 2.1.5 fuera del ajuste. Esta propuesta no está implementada en el lector.

## Reproducción

Desde Research/Bayes173 en el repositorio ejecutar `python3 -B comparar.py` con NumPy (prueba con 2.5.5). Lee los tres archivos Lecturas de Ciclos168/r173 y la función score de Ciclos168/auditoria/medir.py. Genera resultados.json y Decisiones.html. El HTML es autónomo. Semilla 173172.
