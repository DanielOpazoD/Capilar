# Capilar 54 · Qué reloj interpreta mejor cada recuperación

**En el examen principal hubo 43 aciertos más y 17 mediciones válidas adicionales, con los mismos cinco falsos positivos que en Capilar 53.** La mejora se reprodujo con menor magnitud en otras 96 manos. El modelo sigue siendo experimental. No se integró en las aplicaciones de iPhone o macOS ni se probó esta ronda con personas.

La nueva lectura espacial combina el cambio de color en el centro y el borde del pulpejo con la señal de la falange. El algoritmo aprende cuánto peso darle frente al consenso de 53. Las pruebas posteriores sobre la [secuencia entre parches vecinos](Hallazgos.md) muestran que puede revelar desfases. También responde a cambios de iluminación. Por ahora se conserva como instrumento de análisis.

## Qué se cuenta

El T90 se mide desde el primer movimiento estimado de retirada del operador hasta el 90 % de la recuperación óptica. El lector dispone de hasta 10 s desde esa retirada para confirmar la cifra. El archivo puede durar hasta 40 s. El reposo previo solo interviene como comprobación. El simulador conoce el instante verdadero que programó. En una toma real se desconoce.

- Una **cifra válida** se comunicó después de ocurrir el cruce. Aún puede tener un error grande.
- Un **acierto** es una cifra válida con error absoluto estrictamente menor de 0,50 s.
- Un **falso positivo** es cualquier cifra en ausencia de cruce o comunicada antes del cruce.
- Una **abstención** deja el tiempo indeterminado. No equivale a afirmar que el T90 supera los 10 s.

## Examen principal

Se compararon las versiones sobre los mismos 2.880 videos de 240 manos simuladas. Hubo 1.920 recuperaciones hasta el 90 % y 960 controles. La mezcla incluye dedos vecinos, presión desplazada, guantes, movimiento de cámara, reflejos, pausas y reanudaciones.

| Medida | Capilar 53 | Capilar 54 |
|---|---:|---:|
| Videos con cifra, incluidos falsos | 458/2.880 (15,9 %) | 475/2.880 (16,5 %) |
| Cobertura válida entre los cruces | 453/1.920 (23,6 %) | 470/1.920 (24,5 %) |
| Aciertos entre todos los cruces | 294/1.920 (15,3 %) | 337/1.920 (17,6 %) |
| Aciertos entre las cifras válidas | 64,9 % | 71,7 % |
| Error absoluto medio en las válidas | 0,544 s | 0,484 s |
| Error absoluto medio en las 453 válidas comunes | 0,544 s | 0,487 s |
| Aciertos con menos de 5 s adicionales | 215 | 247 |
| Falsos positivos en controles | 5/960 | 5/960 |
| Respuestas prematuras | 0 | 0 |
| Errores de 3 s o más | 4 | 5 |

Con 5.000 remuestreos por mano, los intervalos percentiles del 95 % de la diferencia son de +9 a +26 cifras válidas, +27 a +59 aciertos y −0,085 a −0,031 s de error absoluto medio en casos comunes. Se ganaron 53 aciertos y se perdieron 10. La mediana de espera después del cruce verdadero en las válidas de 54 fue de 3,85 s. Las mayores causas registradas de abstención en videos positivos fueron fallos del registro de la imagen (401), falta de un instante de lectura disponible (304), comprobación previa insuficiente (264) y huella inestable (200).

| Tiempo programado | Cruces | Válidas 53 → 54 | Aciertos 53 → 54 | Error medio 53 → 54 |
|---|---:|---:|---:|---:|
| Menos de 2 s | 240 | 70 → 72 | 52 → 54 | 0,369 → 0,353 s |
| 2 a menos de 3 s | 248 | 81 → 83 | 60 → 67 | 0,383 → 0,343 s |
| 3 a menos de 4 s | 308 | 107 → 109 | 75 → 82 | 0,522 → 0,452 s |
| 4 a menos de 5 s | 310 | 78 → 80 | 45 → 53 | 0,550 → 0,534 s |
| 5 a menos de 6 s | 328 | 65 → 70 | 34 → 47 | 0,658 → 0,546 s |
| 6 a menos de 8 s | 368 | 51 → 55 | 28 → 34 | 0,899 → 0,763 s |
| 8 a 10 s | 118 | 1 → 1 | 0 → 0 | 1,968 → 1,640 s |

Con guantes se pasó de 162 a 183 aciertos y sin guantes de 132 a 154. Sin reflejo se pasó de 258 a 298 aciertos y con reflejo de 36 a 39, en grupos con 960 cruces cada uno. Los reflejos siguen siendo una causa importante de baja cobertura. En las reanudaciones hubo 42 aciertos de 480 cruces y el error medio fue de 0,974 s en las 86 válidas.

## Qué aportó elegir el reloj

| Cambio | Válidas | Aciertos | Error medio | Falsos |
|---|---:|---:|---:|---:|
| Capilar 53 | 453 | 294 | 0,544 s | 5 |
| Cambiar el tiempo con las mismas emisiones | 453 | 322 | 0,487 s | 5 |
| Permitir nuevas mediciones y respetar la primera emisión | 470 | 337 | 0,484 s | 5 |

En 398 válidas simultáneas con mapa se puede aislar el aporte de cada lectura. El consenso de 53 acertó 267 veces, la malla sola 291, un reparto fijo 55/45 acertó 288 y la combinación aprendida 295. Al intercambiar los pesos entre manos, la mediana fue de 283 aciertos en 1.000 permutaciones. La diferencia frente al reparto fijo fue de +7 aciertos, con intervalo de −2 a +16, y −0,014 s de error, con intervalo de −0,031 a +0,002 s. **La nueva medición espacial aporta información. La superioridad del reparto aprendido frente al fijo sigue abierta.**

Cuando el peso de la malla superó el 50 % en 116 casos, la malla sola acertó 89 veces, el consenso 63 y la mezcla aprendida 83. En 68 casos el filtro mantuvo el consenso. Este acertó en 45 y la malla en 37. La selección aún deja margen de mejora. Las 17 admisiones adicionales aportaron 15 aciertos.

## Transferencia, controles y réplica

| Banco | Videos | Cruces | Válidas 53 → 54 | Aciertos 53 → 54 | Error medio 53 → 54 | Falsos 53 → 54 |
|---|---:|---:|---:|---:|---:|---:|
| Examen principal | 2.880 | 1.920 | 453 → 470 | 294 → 337 | 0,544 → 0,484 s | 5 → 5 |
| Pausas variables y lentos | 480 | 360 | 50 → 50 | 32 → 33 | 0,457 → 0,500 s | 0 → 0 |
| Reanudación al límite | 192 | 10 | 0 → 0 | 0 → 0 | Sin cifras | 0 → 0 |
| Mesetas cercanas y actividad tardía | 1.200 | 240 | 7 → 7 | 2 → 2 | 1,090 → 1,111 s | 12 → 12 |
| Réplica principal | 1.152 | 768 | 150 → 153 | 86 → 91 | 0,628 → 0,606 s | 3 → 3 |
| Réplica de pausas variables | 576 | 432 | 62 → 63 | 27 → 35 | 0,790 → 0,727 s | 0 → 0 |

El primer ensayo de transferencia empeoró en error medio. La réplica posterior mejoró en el mismo tipo de prueba. El intervalo de la diferencia de aciertos de la réplica principal fue de −4 a +14 y el de la réplica de pausas de +2 a +14. Para pausas variables el reparto fijo superó al aprendido por un acierto en ambas muestras. No se reajustó el modelo tras el examen.

La suma descriptiva de los seis bancos incluye 6.480 tomas de 888 manos. En 3.730 cruces se pasó de 722 a 743 cifras válidas y de 441 a 498 aciertos. El error medio de las válidas pasó de 0,582 a 0,537 s. Hubo los mismos 20 falsos en 2.750 controles, sin ningún falso nuevo por identidad de video y sin emisiones prematuras. La distribución fue diseñada para buscar fallos y no estima frecuencias en personas. Se conservaron incluso las tomas idénticas del ensayo de límite. En los seis bancos, entre 8 y 10 s hubo **5 válidas y ningún acierto de 494 cruces**.

## Integridad y decisión

El [plan](Plan.md) y los [criterios de elección](Decision.md) precedieron al examen. La verificación por recorte físico detectó que una salida heredada podía sustituir una cifra emitida 0,15 s antes. En los cuatro bancos iniciales hubo siete oportunidades de solapamiento. Solo una cambió. Se conservó la cifra de 4,04 s emitida a los 9,80 s desde la retirada en vez de la de 4,45 s que aparecía a los 9,95 s. El error medio pasó de 0,485 a 0,484 s y se mantuvieron los recuentos. El [resultado original](datos/Original.json) y el [corregido](datos/Resultados.json) se conservan separados. La [réplica](datos/Replica.json) tampoco cambió sus recuentos al verificar el orden.

Las 763 emisiones y los 567 pasos de espera de los seis bancos se reprodujeron con recortes físicos. En las 118 esperas originales se congeló el video y se repitió con ruido y un reflejo móvil. Ninguna de las 236 copias terminó en cifra. Esto prueba una anomalía concreta de adquisición. En el banco de mesetas siguen 11 falsos por recuperación parcial y uno por una curva todavía activa.

Se conserva el lector 54 como candidato local de investigación por cumplir el plan en el examen principal sin introducir falsos en los demás bancos. Los gradientes adicionales quedan en observación. La [guía de ejecución](Metodo.md) explica el visor, las pruebas y la separación de datos. El siguiente contraste útil es repetir en tomas autorizadas, con referencia independiente del instante de retirada y del cruce y variación deliberada de iluminación. Ninguna de estas cifras constituye validación clínica.
