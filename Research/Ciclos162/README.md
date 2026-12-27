# Capilar 162–166 · Qué conserva la imagen del pulpejo

[Abrir el laboratorio](Panel.html) · [Tablas por banco](Tablas.md) · [Método](Metodo.md) · [Auditoría](Reproducir.md) · [Captura del iPhone](captura/README.md)

**Decisión. Se mantiene el lector habitual.** Capilar 166 logró dos aciertos más en el reto lento. En el examen completo empató en aciertos con 160, entregó una cifra válida menos y subió el error medio. Repitió el mismo falso positivo que 160. El 154 evitó ese error. Se incumplió la [regla de promoción](Protocolo.md) fijada [antes del examen](r167/Sello.json). Este trabajo es de investigación y carece de validación clínica.

## Cuánto acertó

El examen 167 reúne 1.920 escenarios de 240 manos simuladas nuevas. Hay 864 recuperaciones y 1.056 controles. Se mantuvieron 19 fallos de seguimiento y una pareja de MP4 idénticos con desenlaces distintos. Hay 1.919 archivos distintos. El T90 se cuenta desde la retirada y el corte sigue en 90 %. El lector observa hasta 9,9 s desde la retirada estimada. El estudio evalúa una reconstrucción retrospectiva.

| Lector | Cifras válidas de 864 | Aciertos con error <0,50 s | Aciertos entre cifras | Error absoluto medio | Error ≥1 s | Falsos en 1.056 controles |
|---|---:|---:|---:|---:|---:|---:|
| 85 | 164 · 19,0 % | 144 | 87,8 % | 0,289 s | 5 | 1 |
| 136 | 195 · 22,6 % | 170 | 87,2 % | 0,272 s | 6 | 1 |
| 154 | 151 · 17,5 % | 132 | 87,4 % | 0,246 s | 5 | 0 |
| 160 | 153 · 17,7 % | 132 | 86,3 % | 0,249 s | 5 | 1 |
| 166 | 152 · 17,6 % | 132 | 86,8 % | 0,253 s | 5 | 1 |

De todas las recuperaciones, el 166 midió correctamente 132/864, el **15,3 %**. El 86,8 % describe solo las 152 cifras válidas. Hubo además una cifra en un control. El error medio excluye abstenciones y controles. Ningún anuncio del 166 precedió al cruce real en las recuperaciones. La fecha estimada sí puede adelantarse. Los [intervalos del 95 % por mano](r167/Errores.json) para el cambio respecto del 160 abarcan desde −1,27 hasta +0,79 puntos porcentuales de cobertura y desde −0,008 hasta +0,016 s de error medio. No permiten establecer superioridad.

| Prueba | Recuperaciones | Cifras 160 → 166 | Aciertos 160 → 166 | Error medio 160 → 166 | Falsos 160 → 166 |
|---|---:|---:|---:|---:|---:|
| Principal | 384 | 96 → 94 | 80 → 79 | 0,256 → 0,257 s | 0 → 0 |
| Deriva de luz | 96 | 9 → 8 | 8 → 7 | 0,276 → 0,289 s | 0 → 0 |
| Reto entre 6 y menos de 8 s | 384 | 48 → 50 | 44 → 46 | 0,232 → 0,238 s | 1 → 1 |

Los dos aciertos extra del reto lento corresponden a dos manos. En las otras 94 no cambió el número de aciertos. La [prueba de signos](r167/Cambios.json) da p = 0,50. En 75 de las 96 manos el 166 no acertó en ninguna de las cuatro condiciones y en cuatro acertó en todas. Con foco y movimiento simultáneos acertó solo en 5/96. [Estabilidad por mano](r167/Estabilidad.json).

## Qué aportó cada cambio

**162 · Captura anterior a H.264.** En una [comparación emparejada](r162/Pares.json) aparte de 96 recuperaciones lentas y sus 96 controles, el 166 pasó de 11 cifras con H.264 a 20 con RGB sin pérdidas. Los aciertos pasaron de 11 a 16, el error medio de 0,171 a 0,241 s y hubo cero falsos observados en ambas rutas. La cobertura aumentó 9,4 puntos porcentuales, con intervalo del 95 % de +4,2 a +15,6. La ganancia en aciertos sobre las 96 recuperaciones fue de 5,2 puntos, con intervalo de 0 a +10,4. Las tomas proceden del reto y no amplían el examen. La [auditoría del codificador](r162/Codificacion.json) corrige la etiqueta heredada crf27. Estos 192 MP4 mezclaban CRF de 17 a 27 y solo 28 tenían CRF 27. La serie 156 también mezclaba ajustes.

En Mac se probaron cinco capturas sintéticas con 2.894 cuadros, sin pérdida de cuadros ni desfase en esas pruebas. La [lectura 166](r162/Captura166.json) de la secuencia conocida de 6,381 s dio 5,560 s directa y 5,643 s tras H.264. Ambas incumplen el objetivo de medio segundo. La versión de iOS compiló sin firma. El teléfono emparejado estaba indisponible. Falta probar la cámara física. Este modo experimental exporta la toma al lector local y no sustituye al motor de la app.

**163 · Bordes y textura.** El filtro rechazó [dos ejemplos públicos de antebrazo](r163/Publicos.json). En el examen objetó 80 de 1.901 seguimientos. Impidió medir cinco recuperaciones que el 160 acertaba y ningún control que habría recibido cifra. Requiere evaluación con anotaciones anatómicas reales antes de convertirlo en una exclusión obligatoria.

**164 · Restauración adaptativa.** En 190 observaciones con seguimiento común el error de color de H.264 frente al original pasó de 0,0979 a 0,0798 con el ajuste adaptativo. La corrección fija 157 logró 0,0731. Aplicada a RGB ya limpio, la adaptativa lo alteró menos que la fija, 0,0036 frente a 0,0236. Estas son unidades de densidad óptica. Con procedencia conocida conviene conservar el original para contrastar ambas estrategias.

**165 · Confirmación posterior.** En las mismas 152 admisiones, utilizar observaciones posteriores de 0,5 y 1 s elevó los aciertos del reloj neuronal simple de 98 a 107. El reloj 154 dio 131. La selección histórica eligió la corrección sin restauración 164 y obtuvo 132. En las 148 mediciones comunes al 160 y 166, hubo 127 y 129 aciertos respectivamente. El error medio cambió de 0,2532 a 0,2537 s. [Efectos por etapa](r167/Etapas.json).

**166 · Deriva local y admisión.** En el examen el 166 conservó 41 cifras válidas que dependían de la regla del 160 y también su falso positivo. De las 41, 30 fueron aciertos. Excluirlas todas habría dejado 102 aciertos. Es una [comprobación posterior](r167/Herencia.json), sin cambiar el lector. La [deriva óptica del 161](r166/Regresion.json) aún engaña al motor. Las [perturbaciones de luz](r167/Intervenciones.json) cambiaron mucho la cobertura sin introducir nuevos falsos frente al 160. La reserva 2.1.5 quedó al margen.

## Dos fallos distintos que orientan el siguiente experimento

En la [mano 8000074](r167/Incidente.json) la retirada quedó bien localizada. Con movimiento de cámara, el video que cruzó a 6,021 s y el control detenido recibieron fechas de 3,854 y 3,799 s. La primera diferencia entre las imágenes apareció a 5,933 s. A los 9,9 s ya había evidencia posterior que el lector no aprovechó. En la [mano 8000076](reto/Colisiones.md) H.264 borró toda diferencia. El lector se abstuvo en los dos desenlaces incluso en los originales donde había diferencias de un nivel de color.

La [revisión inicial](r162/Neon.md) y la [revisión de resultados de Gemini Neon](r162/NeonFinal.md) motivan una prueba factorial en nuevas manos y dispositivos. Mantendría el 154 como referencia de seguridad, el 136 como referencia de cobertura y compararía la regla nueva sola y con herencia, con el mismo color antes y después de comprimir. Separaría las sesiones por persona y dispositivo. Haría falta una referencia independiente del cruce, controles sin cruce y registro de las pérdidas de seguimiento. Dos manos favorables son evidencia insuficiente para concluir que hay una mejora reproducible o que el efecto sea nulo.

## Reproducibilidad y recursos

La [relectura](r167/Relectura.json) de 339 MP4 desde los píxeles reprodujo todas las decisiones, con diferencia máxima inferior a una millonésima de segundo. Las seis L4 de Google Cloud entrenaron doce redes en 54.000 pasos. Se [reprodujeron las pérdidas en CPU](nube/VerificacionCPU.json) y se [verificó la limpieza](Nube.json). Estimación de US$0,73 contando las esperas y US$21,21 acumulados de US$100. La factura efectiva puede diferir. Solo se usaron datos sintéticos en la nube.
