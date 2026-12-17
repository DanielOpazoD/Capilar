# Capilar 55 · Gradientes del pulpejo y T90

**En 5.216 videos simulados se obtuvieron 18 mediciones válidas y 22 aciertos más, con los mismos 12 falsos positivos.** El error absoluto medio de las cifras válidas pasó de 0,484 a 0,469 s. El lector confirmó el 20,65 % de las recuperaciones programadas. Aún se abstiene con frecuencia y los reflejos pueden alterar considerablemente el tiempo.

La [prueba de inversión del reflejo](Gradientes.md) muestra por qué un patrón que se desplaza entre zonas no identifica por sí solo la recuperación. En 34 de 36 manos comparables, la secuencia aparente cambió de dirección con el reflejo aunque la onda del tejido mantuvo el mismo sentido.

Esta entrega es un laboratorio local de investigación. La evaluación usa simulaciones. No se modificaron las aplicaciones de iPhone o macOS ni se midió superioridad sobre observadores humanos.

## Cómo leer las cifras

El T90 óptico se cuenta desde el primer movimiento estimado de retirada del dedo del operador hasta el 90 % de recuperación del pulpejo. Hay hasta diez segundos desde la retirada para confirmar una cifra. El color previo sirve de comprobación. Se mantiene el tejido estimado y se conserva la primera emisión.

Una cifra es **válida** si se emitió después de un cruce verdadero en el simulador. Puede ser inexacta. Un **acierto** exige además un error absoluto estrictamente menor que 0,50 s. Un **falso positivo** es una cifra cuando no hubo cruce o cuando aún no había ocurrido. Una abstención deja el T90 indeterminado.

| Cinco exámenes, 712 manos | Capilar 54 | Capilar 55 |
|---|---:|---:|
| Videos con cifra, incluidos falsos | 619/5.216 (11,87 %) | 637/5.216 (12,21 %) |
| Cobertura válida sobre 3.026 cruces | 607 (20,06 %) | 625 (20,65 %) |
| Aciertos sobre 3.026 cruces | 403 (13,32 %) | 425 (14,04 %) |
| Aciertos entre cifras válidas | 66,39 % | 68,00 % |
| Error absoluto medio en válidas | 0,484 s | 0,469 s |
| Error medio en las 607 válidas comunes | 0,484 s | 0,474 s |
| Aciertos con menos de 5 s adicionales | 306 | 323 |
| Falsos en 2.190 controles | 9 (0,41 %) | 9 (0,41 %) |
| Cifras prematuras | 3 | 3 |
| Abstenciones | 4.597 | 4.579 |
| Errores de 3 s o más | 3 | 3 |

En 17 de las 18 mediciones adicionales el error fue menor de 0,50 s. Se ganaron 30 aciertos y se perdieron ocho. Las nueve falsas alarmas en controles fueron recuperaciones parciales. En tres casos con pausa se emitió entre 0,20 y 1,80 s antes del cruce real. Dos todavía no se habían reanudado y el tercero había comenzado a recuperarse de nuevo. Solo tres de los doce falsos tenían un reflejo programado. Ningún video que antes estuviera libre de falso positivo pasó a tenerlo. Esta coincidencia no garantiza que la tasa sea igual con otras cámaras o pacientes.

Los intervalos del 95 % al remuestrear manos completas 5.000 veces fueron de +9 a +28 válidas, +10 a +35 aciertos y de −0,0168 a −0,0024 s de diferencia de error medio en las válidas comunes. El conjunto agrupa dificultades diseñadas y no estima la frecuencia de casos clínicos. La mediana de tiempo desde el cruce simulado hasta la emisión de 55 fue de 3,64 s.

## Resultados por prueba

| Banco | Videos | Cruces | Válidas 54 → 55 | Aciertos 54 → 55 | Error medio 54 → 55 | Falsos 54 → 55 |
|---|---:|---:|---:|---:|---:|---:|
| Principal | 2.880 | 1.920 | 402 → 417 | 261 → 276 | 0,510 → 0,493 s | 8 → 8 |
| Pausas y lentos | 480 | 360 | 50 → 52 | 23 → 29 | 0,698 → 0,644 s | 0 → 0 |
| Reanudación al límite | 192 | 10 | 0 → 0 | 0 → 0 | Sin cifras válidas | 0 → 0 |
| Mesetas y actividad tardía | 800 | 160 | 2 → 2 | 2 → 2 | 0,257 → 0,255 s | 4 → 4 |
| Ondas y controles ópticos | 864 | 576 | 153 → 154 | 117 → 118 | 0,348 → 0,345 s | 0 → 0 |

El [plan](Plan.md) exigía mejorar las válidas, los aciertos y el error global y común del banco principal, sin ningún falso nuevo en los cinco bancos. En el principal, 55 acertó 14 de las 15 cifras adicionales. Al mantener exactamente las 402 válidas de 54 y cambiar solo el reloj, el error bajó de 0,510 a 0,500 s y se ganó un acierto neto. Se verificaron con cortes físicos las 637 emisiones, 514 pasos de espera y una oportunidad anterior a un resultado heredado. En 151 esperas se sustituyó el futuro por un cuadro congelado y luego por el cuadro con ruido y un destello móvil. Ningún lector comunicó una cifra en estas 302 pruebas adicionales.

## Duración, guantes y brillo en el examen principal

| Recuperación programada | Cruces | Válidas 54 → 55 | Aciertos 54 → 55 | Error medio 54 → 55 |
|---|---:|---:|---:|---:|
| Menos de 2 s | 240 | 67 → 67 | 57 → 57 | 0,363 → 0,364 s |
| 2 a menos de 3 s | 266 | 81 → 82 | 58 → 59 | 0,390 → 0,387 s |
| 3 a menos de 4 s | 288 | 83 → 85 | 53 → 53 | 0,456 → 0,446 s |
| 4 a menos de 5 s | 302 | 68 → 70 | 46 → 49 | 0,520 → 0,519 s |
| 5 a menos de 6 s | 330 | 53 → 55 | 27 → 28 | 0,624 → 0,602 s |
| 6 a menos de 8 s | 404 | 49 → 57 | 20 → 30 | 0,851 → 0,729 s |
| 8 a 10 s | 90 | 1 → 1 | 0 → 0 | 1,193 → 0,641 s |
| Operador con guante | 936 | 161 → 168 | 100 → 108 | 0,483 → 0,473 s |
| Operador sin guante | 984 | 241 → 249 | 161 → 168 | 0,528 → 0,507 s |
| Con reflejo | 960 | 75 → 77 | 34 → 37 | 0,764 → 0,749 s |
| Sin reflejo | 960 | 327 → 340 | 227 → 239 | 0,452 → 0,435 s |

Los grupos de guante y de iluminación se superponen con los de duración. Entre los cinco exámenes, solo cinco de 298 cruces de 8 a 10 s recibieron cifra y ninguno fue un acierto. El límite de diez segundos deja poco margen para confirmar un final tardío. Las principales causas registradas de abstención en videos con cruce fueron registro de imagen insuficiente (702), ausencia de un instante de análisis adecuado (494), comprobación anterior insuficiente (494) e inestabilidad de la región (346).

## ¿Fue la geometría lo que mejoró la lectura?

La comparación prevista conserva todos los permisos de emisión de 54. La corrección temporal sola obtuvo 410 aciertos y un error medio de 0,4734 s. La misma corrección con geometría obtuvo 408 y 0,4741 s. El intervalo del 95 % para la diferencia del error fue de −0,0019 a +0,0036 s. **No se demostró una ventaja de añadir la geometría nueva.** Ambas versiones conservan el seguimiento anatómico previo.

Después del examen se probó la misma ampliación de cobertura con las redes temporales. Dio 632 válidas, 432 aciertos y 0,470 s de error medio, con los mismos 12 falsos. Esto motivó una [réplica separada](Replica.md) de 1.152 videos de 96 manos nuevas con 768 cruces. No se reajustaron los pesos.

| Lector en la réplica | Válidas | Aciertos | Error medio | Falsos |
|---|---:|---:|---:|---:|
| Capilar 54 | 191 | 127 | 0,541 s | 0 |
| Capilar 55 sellado | 196 | 131 | 0,522 s | 0 |
| Variante temporal ampliada | 200 | 136 | 0,516 s | 0 |

En la réplica, el intervalo del cambio de aciertos de 55 respecto de 54 fue de −4 a +12 y el del cambio de error medio común de −0,031 a +0,005 s. La nueva muestra es compatible tanto con una mejora como con ausencia de mejora. El lector local conserva el candidato definido en [Decision.md](Decision.md). La variante temporal se puede ejecutar con `--temporal`. Es la opción más prometedora para investigar con videos reales.

## Archivos

- El [método y las instrucciones](Metodo.md) describen el lector local y el visor incluido en el paquete.
- La [investigación de gradientes](Gradientes.md) detalla los controles y las limitaciones de la luz.
- La [revisión técnica](Revision.md) recoge las propuestas de Fable 5.2 y Gemini Neon y las decisiones que se tomaron.
- [Resultados principales](datos/Resultados.json), [réplica](datos/Replica.json) y [controles adicionales](datos/Controles.json). El paquete local incorpora los CSV de rendimiento y por video.
