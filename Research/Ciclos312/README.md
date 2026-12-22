# Capilar 312–316 · Seguir el mismo tejido

**Se conserva el lector de referencia 244.** En los rellenos de 6 a menos de 8 segundos, 316 consiguió siete aciertos adicionales y ninguna falsa alarma nueva. La proporción de aciertos bajó y el error absoluto medio aumentó. El prototipo queda en investigación. No se modificó la aplicación de Mac ni la de iPhone.

[Abrir el laboratorio con cuatro tomas](Capilar316.html) · [Resultados por grupo](Resultado317.json) · [Auditoría](Auditoria317.json) · [Cómo repetirlo](Reproducir.md)

## Qué mide esta comparación

El T90 es el tiempo desde el primer movimiento sostenido de retirada del operador hasta alcanzar el 90 % del cambio de color programado en el pulpejo. El lector procesa cada película por separado y espera 9,9 s tras la retirada estimada para decidir. Puede abstenerse. A partir de 8 s muestra **≥8 s**. Se guardan las fechas internas para auditar el error y las equivocaciones alrededor de ese límite.

Se probaron 288 manos sintéticas nuevas. Cada una aporta cuatro escenas con recuperación y otras cuatro con una detención que no llega al 90 %. Las escenas combinan movimiento de cámara y cambio de luz. El movimiento comienza a los 0,10, 0,50 o 1,10 s. La referencia del simulador y los videos emparejados solo se usan para entrenar o para auditar. El examen y la confirmación aportan 192 manos. Las otras 96 prueban la frontera entre 7,5 y menos de 8,5 s.

Una **cifra válida** requiere que el cruce haya ocurrido para cuando el lector decide. Una cifra en una detención o una decisión anterior al cruce es una falsa alarma. Una estimación demasiado corta tras observar un cruce verdadero es un error de tiempo. Un **acierto** exige un error absoluto menor de 0,5 s. La cobertura divide las cifras válidas por todas las recuperaciones, incluidas las abstenciones. La precisión de la tabla mide aciertos entre cifras válidas. El error es la media de los errores absolutos de esas cifras.

## Resultado principal

Cada versión se evaluó en las mismas 768 recuperaciones y 768 detenciones. La referencia 244 y el experimento 310 se ejecutaron sobre las nuevas tomas. Comparar con los porcentajes de otra campaña mezclaría el efecto del lector con el cambio de manos.

| Lector | Cifras válidas | Cobertura | Aciertos | Precisión | Error medio | Falsas alarmas |
|---|---:|---:|---:|---:|---:|---:|
| 244 | 236 | 30,73 % | 216 | 91,53 % | 0,210 s | 0 |
| 310 | 251 | 32,68 % | 225 | 89,64 % | 0,225 s | 0 |
| 316 | 246 | 32,03 % | 223 | 90,65 % | 0,218 s | 0 |

De cada 100 recuperaciones de este ensayo, 316 entregó unas 29 cifras con error menor de medio segundo, tres con error mayor o igual y se abstuvo en 68. En 228 de 246 mediciones el intervalo incluyó el valor programado. La anchura mediana fue de 0,919 s. En 72 de 84 manos con cifra lo incluyó en todas sus mediciones.

| Muestra | Recuperaciones | Cifras 244 → 316 | Aciertos 244 → 316 | Error absoluto medio 244 → 316 |
|---|---:|---:|---:|---:|
| Examen | 384 | 110 → 115 | 99 → 101 | 0,225 → 0,234 s |
| Confirmación | 384 | 126 → 131 | 117 → 122 | 0,198 → 0,203 s |
| Cámara en movimiento, con o sin luz adicional | 384 | 125 → 130 | 114 → 117 | 0,208 → 0,221 s |
| Contraste base | 384 | 38 → 46 | 33 → 38 | 0,263 → 0,290 s |
| Operador con guante | 352 | 110 → 112 | 99 → 101 | 0,199 → 0,198 s |
| Operador sin guante | 416 | 126 → 134 | 117 → 122 | 0,221 → 0,234 s |
| T90 de 6 a <6,5 s | 192 | 70 → 70 | 67 → 67 | 0,194 → 0,193 s |
| T90 de 6,5 a <7 s | 192 | 72 → 74 | 64 → 66 | 0,234 → 0,220 s |
| T90 de 7 a <7,5 s | 192 | 55 → 58 | 53 → 55 | 0,152 → 0,168 s |
| T90 de 7,5 a <8 s | 192 | 39 → 44 | 32 → 35 | 0,279 → 0,319 s |

Los grupos se superponen. Las diferencias pequeñas por guante o tiempo no justifican elegir una versión a posteriori. En 30.000 reponderaciones por mano, el rango central del 95 % para la diferencia de cobertura frente a 244 fue de +0,46 a +2,45 puntos porcentuales. Para la precisión fue de −2,72 a +0,68 puntos y para el error medio de −0,002 a +0,019 s. Estos rangos describen la variación dentro de las simulaciones. El [protocolo previo](Protocolo.md) exigía mantener o mejorar los dos indicadores en cada serie y evitar errores grandes nuevos.

### Qué ganó y qué perdió

- **Las cifras compartidas mejoraron ligeramente.** En las 235 recuperaciones medidas por ambos, el error medio bajó de 0,211 a 0,209 s. Se ajustaron 160 tiempos, con dos aciertos ganados y uno perdido.
- **Las cifras nuevas fueron menos fiables.** Se añadieron 11 en nueve manos. Siete acertaron y las otras cuatro se adelantaron al menos medio segundo. Error medio de 0,405 s. Se retiró una cifra acertada. Una recuperación de 7,991 s se estimó en 6,971 s.
- **La selección previa limita lo que podemos concluir.** De 532 recuperaciones sin cifra en 244, solo 53 llegaron al nuevo registro. Hubo 46 registros completos, 43 geométricamente aceptables, 32 estables, 18 con acuerdo suficiente y 11 admitidos. Solo uno de los 768 controles llegó a esa misma prueba y fue rechazado. El cero observado evalúa al sistema completo. El detector de ambigüedad necesita más controles difíciles antes de confiar en él por separado.

## Qué se implementó

1. **312 · Centro anterior.** Se extraen candidatos de la silueta en reposo sin posiciones posteriores. La huella de oclusión previa a la retirada selecciona el dedo entre vecinos. [Localización](tejido312.py).
2. **313 · Centro posterior.** Se detectan de nuevo los candidatos al descubrir el dedo y al final. Se asocian por distancia, radio y dirección. [Registro](registro313.py).
3. **314 · Correspondencia.** Puntos sobre la falange, textura, bordes y pliegues permiten estimar traslación, escala y giro de forma robusta. Se observan 127 puntos del pulpejo en 13 zonas y 23 referencias. Se conserva la causa del rechazo. [Extracción](extraer314.py).
4. **315 · Ida y vuelta.** Se contrastan la retícula anterior, dos recorridos opuestos y dos desplazamientos de 1,6 píxeles de la retícula media. Las dos pasadas comparten el enlace entre extremos y pueden equivocarse juntas. [Señales](senal315.py).
5. **316 · Decisión.** Ocho [redes temporales](train312.py) de cuatro familias estiman cruce, tiempo, déficit residual, cuantiles y confianza. La [regla](regla316.py) combina desacuerdos, calidad y evidencia espacial. Los pesos, criterios y calibración se [congelaron](Sello316.json) antes de evaluar. Se conservó el veto de iluminación de 310. [Lector de una toma](lector316.py) y [justificación](Decision.md).

## Separar la posición del tiempo

**Seguir bien el movimiento puede mantener una posición errónea.** En la [muestra anatómica prevista](Anatomia317.json) hubo 57 de 72 tomas móviles comparables. La mediana del error inicial era de 1,72 píxeles con el registro anterior y de 5,56 con el nuevo, sobre 144 × 256. La deriva mediana posterior de las 13 zonas fue de solo 0,49 píxeles. El centro del simulador es una referencia de posición y no garantiza que esa zona sea la óptima para medir color.

**La huella del operador aporta información.** Después de congelar 316 se entrenó una [corrección exploratoria](Huella317.json) de la silueta con 263 manos utilizables de 288. En 95 de 96 manos de otra campaña, una toma quieta por mano, redujo el error mediano de 4,77 a 3,44 píxeles. Mejoró 71. En una [segunda prueba con movimiento](Transferencia317.json) se pudieron comparar los tres registros en 149 de 192 videos. De 74 recuperaciones el reloj interno acertó 45 con la silueta, 45 con la huella y 51 con el registro anterior. La huella redujo el error medio de la silueta de 0,574 a 0,528 s. El registro anterior obtuvo 0,434 s. Este piloto quedó fuera de 316.

**La mayor imprecisión temporal estuvo en el final.** Entre las 246 cifras principales, el error medio al localizar la retirada fue de 0,009 s y al fechar el cruce en el video fue de 0,219 s. En el tramo de 7,5 a menos de 8 s, ocho de los nueve errores de al menos medio segundo fueron adelantos. Al [estirar o acortar el tiempo de 755 perfiles](Elasticidad317.json) el reloj interno respondió en la dirección correcta en 750. Reflejó una mediana del 71,9 % del cambio esperado. Esta intervención desplaza a la vez perfusión, luz y movimiento. No permite atribuir el efecto a una causa única.

## Cuándo falta información

Una [comparación de los 1.152 pares](Identidad317.json) encontró dos películas **idénticas byte por byte**. En la mano 26606059, escena limpia, una simulación cruzó a los 8,380 s y la otra se detuvo en el 89,683 %. Los tres lectores se abstuvieron en ambas películas. Las dos permanecen en los denominadores.

Se [repitió la codificación](Compresion317.json) de esta mano partiendo de los mismos cuadros RGB. Las primeras diferencias aparecen a los 8,267 s. Antes de comprimir, 53 de 394 cuadros diferían como máximo en un nivel por canal de 8 bits. Con H.264 y CRF 14 difieren 53, con CRF 24 difieren 46 y con el CRF 27 del ensayo no difiere ninguno. Se reprodujeron los dos archivos del examen con idéntica huella SHA-256. Ningún lector que solo reciba esos bytes puede distinguir los dos desenlaces con certeza. Es una demostración en un par sintético. No permite deducir la frecuencia del problema en un teléfono ni fijar un ajuste para la cámara.

## Seguridad y límite de ocho segundos

| Conjunto | Tomas | Alarmas 244 → 310 → 316 | Aciertos 244 → 310 → 316 |
|---|---:|---:|---:|
| Series principales | 1.536 | 0 → 0 → 0 | 216 → 225 → 223 |
| Frontera de 8 s | 768 | 1 → 1 → 1 | 61 → 62 → 60 |
| Archivo de 60 series | 42.432 | 5 → 8 → 5 | 4.143 → 4.236 → 4.234 |
| Copias ópticas y mecánicas | 1.056 | 32 → 2 → 2 | 34 → 31 → 31 |

Las 45.792 filas incluyen copias y varias observaciones por mano. No hubo una falsa alarma en una toma que 244 hubiera resuelto sin alarma. La reducción de 32 a dos en las copias ya se observaba con 310. Se preservaron los aciertos históricos menores de tres segundos. Hubo dos errores históricos nuevos de un segundo o más. Los errores previos de 0,9974 y 0,9996 s aumentaron 4,5 y 6,6 milisegundos, respectivamente.

- En [la falsa alarma de frontera](Alarma317.json), mano 26606060, la recuperación se detuvo al 89,75 %. Con movimiento, 244 informó 7,94 s y 316 informó 7,92 s. Incluso imponiendo la trayectoria programada, la red asignó 0,973 al control y 0,985 a la recuperación real. Son puntuaciones internas. La confianza es excesiva en este caso. En cambio, en la antigua detención de 311 al 89,16 %, 316 se abstuvo donde 310 había informado 6,62 s.
- Entre 192 recuperaciones de al menos 8 s, 316 dio 45 cifras, 27 de ellas por debajo de 8 s, una más que 244. La [nueva equivocación](Anticipo317.json) ocurrió a los 8,123 s y se informó como 7,257 s, con intervalo de 6,713 a 7,800 s. En la [toma de 7,991 s](Incidente317.json) la red interna estimó 6,916 s aun con trayectoria programada.

## Siguiente experimento

1. Conservar la posición anterior como candidata y estimar en qué casos la huella reduce su error, evaluando siempre el T90.
2. Generar la misma mano y movimiento con varios tiempos y detenciones cercanas al 90 %. Repetir a distintas compresiones conservando el RGB anterior al codificador.
3. Entrenar para que la fecha cambie en la magnitud correcta cuando varía únicamente la recuperación. Mantener constantes la luz y la trayectoria de cámara.
4. Exigir evidencia de que se puede distinguir el cruce de una detención antes de dar un tiempo. Incluir controles difíciles aunque los descarte el filtro anterior.
5. Comparar en nuevas manos la salida de tiempo, ≥8 s y abstención. Evaluar por separado tomas reales con referencias independientes antes de considerar cualquier uso clínico.

## Procedencia

Se entrenó con 5.709 perfiles y se seleccionaron pasos con otros 1.915. Se prepararon 2.288 y 768 vistas alternativas intercambiando solo el reposo en pares compatibles. El desarrollo usó 149, 155 y 161 y la calibración usó 167. Se respetó la reserva 2.1.5. Pasaron 12 pruebas y [47 relecturas directas](Paridad317.json) desde MP4, incluidas todas las diferencias de admisión y la falsa alarma de las series nuevas. La discrepancia temporal máxima frente al procesamiento por lotes fue inferior a 0,000001 s.

Se pidió una [revisión de método](Consulta.md) a Gemini Neon 4 con esfuerzo xhigh y a Claude solicitando Opus 5.6 con esfuerzo máximo. Gemini propuso perturbar el registro y cotejar pares. La otra respuesta propuso propagar las distintas posiciones posibles hasta la decisión. El cliente de Claude devolvió el identificador solicitado con una advertencia de modelo no reconocido, por lo que su identidad efectiva queda sin confirmar.

Se usaron cuatro NVIDIA L4 de Google Cloud Run, con 17.600 pasos y 2.252.800 presentaciones de perfiles. Los videos se procesaron localmente. El [registro de nube](nube/Nube.json) estima 0,18 USD por las ejecuciones y 0,19 USD incluyendo las esperas, con un acumulado estimado de 31,46 USD sobre 100 USD. Estimación según [tarifas de Cloud Run](https://cloud.google.com/run/pricing), sujeta a la factura. Se eliminaron los dos trabajos, el depósito y la cuenta temporal. Los recuentos de servicios y permisos volvieron a sus valores iniciales.

Todos los resultados son de investigación con videos simulados. Esta ronda no prueba precisión clínica ni superioridad frente al conteo humano.
