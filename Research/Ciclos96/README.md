# Capilar 96–100 · El color del pulpejo bajo luz constante

**Se mantiene Capilar 85 como referencia de investigación.** El 99 recuperó seis cifras válidas y cinco aciertos en la confirmación. También confundió una variación de luz con un cruce del 90 % y empeoró el error en los rellenos de seis segundos o más. Incumplió el [protocolo fijado antes de evaluar](Protocolo.md). No se modificaron las apps de iPhone ni de macOS.

[Abrir el laboratorio con el fallo y su control](Panel.html) · [Método y reproducción](Metodo.md) · [Tiempos de siete lectores en los mismos videos](r101/Comun.csv) · [Auditoría por mano](r101/Pares.json)

## Qué se consiguió

La red aprendió a estimar el cambio RGB del tejido respecto al reposo en 13 zonas y 38 ventanas. La referencia es lo que el simulador produciría con luz fija, sin brillo especular y sin movimiento. El modelo observa un solo video. Los gemelos de referencia se usan para entrenar y evaluar.

En 960 videos de confirmación, el error absoluto medio del cambio de color bajó de **9,73 niveles con corrección periférica a 1,51 con el 99**. El 96 fue aún mejor en este objetivo y no añadió una sola cifra en su examen. Acertar el color medio y fechar un cruce son dos tareas diferentes.

| Error medio por canal en niveles RGB | Todo | Déficit mayor del 10 % | Cerca del cruce, déficit del 7 al 13 % |
|---|---:|---:|---:|
| Cambio observado | 11,81 | 11,06 | 14,03 |
| Referencia periférica | 9,73 | 9,02 | 11,55 |
| Suponer siempre el color de reposo | 5,22 | 7,43 | 2,51 |
| Red 96 | 1,29 | 1,50 | 0,93 |
| Red 99 | 1,51 | 1,72 | 1,25 |

La referencia plana es importante. Cuando el déficit es del 10 % o menor, ignorar el video da un error de solo 0,38 niveles en esa parte de la curva. El rendimiento durante la recuperación evita atribuir esa ventaja a la red. [Resultados de color por condición y por modelo](r101/Color.json).

## Cinco decisiones consecutivas

Cada ciclo examinó 48 manos nuevas, 192 cruces y 288 controles. Las flechas comparan dos lectores en el mismo lote. Los lotes cambian entre filas. Se consultó a Gemini Neon con esfuerzo xhigh en cada ronda. Las hipótesis, respuestas, políticas, pesos y resultados se conservan por ciclo.

| Ciclo y objetivo | Referencia | Cifras válidas | Aciertos | Error medio en s | Falsos | Decisión de desarrollo |
|---|---:|---:|---:|---:|---:|---|
| [96 · Color difuso](r96/Hipotesis.md) | 85 | 57 → 57 | 51 → 51 | 0,316 → 0,316 | 0 → 0 | Sin ganancia. Aislar cada instante |
| [97 · Reconstrucción sin memoria](r97/Hipotesis.md) | 85 | 54 → 56 | 46 → 48 | 0,275 → 0,267 | 0 → 0 | Avanza. Ambos aciertos eran de una mano |
| [98 · Canales lineales y logarítmicos](r98/Hipotesis.md) | 97 | 61 → 63 | 50 → 50 | 0,292 → 0,316 | 0 → 0 | Descartado. Dos errores de unos 1,05 s |
| [99 · Riesgo del reloj](r99/Hipotesis.md) | 97 | 50 → 53 | 41 → 44 | 0,310 → 0,301 | 2 → 2 | Avanza. Mismos falsos, sin ganancia desde 6 s |
| [100 · Recuperación frente a detención](r100/Hipotesis.md) | 99 | 59 → 59 | 54 → 54 | 0,231 → 0,231 | 0 → 0 | Sin mejora estricta |

El [cierre de selección](r101/Cierre.json) fijó el 99 antes de abrir las dos pruebas finales. El número 101 identifica el examen, no otro ciclo de desarrollo. La comparación posterior de todos los lectores no se usó para seleccionar un reemplazo.

## Confirmación en 96 manos nuevas

Cada uno de los 384 videos positivos llegó al T90 simulado. Los otros 576 eran controles. El reloj comienza con la retirada del operador. Una cifra anterior al cruce o emitida en un control es falsa. Un acierto exige una cifra válida con error absoluto menor de 0,50 s. Una cifra válida puede ser imprecisa. Las abstenciones reducen la cobertura.

| Indicador | 85 | 99 |
|---|---:|---:|
| Cifras válidas / positivos | 105 / 384 | 111 / 384 |
| Cobertura | 27,34 % | 28,91 % |
| Aciertos / positivos | 83 / 384 | 88 / 384 |
| Aciertos / cifras válidas | 79,05 % | 79,28 % |
| Error absoluto medio | 0,299 s | 0,298 s |
| Falsos en controles | 0 / 576 | 1 / 576 |
| Avisos prematuros en positivos | 0 | 0 |
| Pares correctos con y sin rebote | 35 / 192 | 36 / 192 |
| Cifras válidas desde 6 s | 12 / 128 | 14 / 128 |
| Aciertos desde 6 s | 9 / 12 | 10 / 14 |
| Error medio desde 6 s | 0,322 s | 0,343 s |

Las seis cifras adicionales proceden de cinco manos. Los cinco nuevos aciertos proceden de cuatro. En 10.000 remuestreos por mano, el intervalo descriptivo del 95 % para la diferencia de cobertura fue de +0,26 a +3,13 puntos porcentuales. Para la precisión fue de −1,80 a +1,99 puntos y para el error medio de −0,014 a +0,008 s. No hay evidencia clara de mayor precisión. El error medio solo cuenta las cifras válidas y su composición cambia.

## El falso que impidió el cambio

En la mano simulada 4305038 el tejido se detuvo en el **89,14 %** en dos versiones. El video de control y su gemelo comparten los primeros 644 fotogramas. En el gemelo cambia la iluminación a los 9,10 s. La decisión llega a los 9,90 s y sitúa retrospectivamente el supuesto cruce en **8,71 s**, antes del cambio de luz. La retirada se identificó correctamente. El problema fue cómo se interpretó el final.

| Señal en el lector 97, heredada por el 99 | Control | Con cambio de luz |
|---|---:|---:|
| Recuperación real en las últimas tres ventanas | 89,14 % | 89,14 % |
| Recuperación media estimada por la red | 89,61 % | 91,20 % |
| Error de color al final en niveles RGB | 0,57 | 3,16 |
| Puntuación de admisión, corte en 6,55 | −4,34 | 6,95 |
| Resultado | Sin cifra | 8,71 s |

La variante con recuperación real y rebote de esa mano recibió 8,74 s para un T90 de 9,30 s. El reloj asignó tiempos casi idénticos a dos estados incompatibles. El 99 preserva las admisiones del 97 y por diseño no puede retirar la falsa.

En las 96 parejas de detenciones lentas, el déficit medio estimado al final quedó por debajo del 10 % en 34 originales y 42 variantes con cambio cromático. Ocho cruzaron ese umbral interno solo al cambiar la luz. Tres pasaron a ser elegibles y una superó el corte de admisión. Es una comprobación posterior al cierre, sin reajuste. [Diagnóstico reproducible](falso96.py) · [Valores y variantes](r101/Falso.json) · [Video alterado](r101/muestra3-9.mp4) · [Control](r101/muestra3-3.mp4).

## Prueba de luz y movimiento

Otras 96 manos se repitieron bajo cuatro condiciones. Cada condición contiene 96 positivos y 96 controles. Las 768 tomas conservan las dependencias por mano.

| Condición | Cifras 85 → 99 | Aciertos 85 → 99 | Falsos 85 → 99 |
|---|---:|---:|---:|
| Sin perturbación añadida | 32 → 32 | 30 → 30 | 0 → 0 |
| Luz móvil | 10 → 13 | 9 → 12 | 0 → 0 |
| Movimiento | 33 → 33 | 29 → 29 | 0 → 0 |
| Luz y movimiento | 9 → 15 | 7 → 12 | 0 → 0 |
| Total | 84 → 93 | 75 → 83 | 0 → 0 |

Con luz móvil, sola o combinada, la cobertura pasó de 19/192 a 28/192. Las manos con aciertos en las cuatro condiciones pasaron de 5 a 8. Ambos lectores acertaron al menos una vez en 35 de las 96 manos. El error medio global subió de 0,255 a 0,261 s. Este reto mostró mayor estabilidad en algunas manos y no compensó el falso del examen principal. [Resultados](r101/Reto.json) · [Lecturas](r101/Reto.csv).

## Reproducibilidad y límites

- 4.128 videos nuevos de 432 manos sintéticas entre desarrollo y exámenes. Sin imágenes de pacientes, video personal ni reserva 2.1.5. No hay validación clínica.
- En la [relectura de 132 MP4](r101/RelecturaEstable.json) se conservaron todas las decisiones de emisión. La diferencia máxima de tiempo fue 0,0154 s redondeada hacia arriba. Se incluyeron todas las emisiones de los tres lectores principales y una muestra de abstenciones.
- 60 redes en Google Cloud, hasta seis GPU L4 simultáneas y 180.000 pasos en total. Las 17,28 millones de presentaciones incluyen repeticiones. [Registro de cómputo y limpieza](Nube.json). Estimación con esperas de USD 1,69 en estos cinco ciclos y USD 12,33 desde el 77. Excluye almacenamiento, transferencias e impuestos. El consumo facturado y el saldo de créditos requieren conciliación con la factura.
- El paquete incluye 60 ejemplos y los resultados completos. Para verificar las métricas sin las dependencias del entrenamiento, ejecutar `python3 -B verificar.py` en su carpeta. El [método](Metodo.md) describe cómo ejecutar el lector con el repositorio completo y exportar el color.

## Qué debe resolver la próxima prueba

Probar si una cifra sigue siendo defendible al ocultar o cambiar únicamente la iluminación posterior al supuesto cruce. Repetirlo tanto en recuperaciones reales del simulador como en detenciones. Medir cuánto cambia la fecha con ventanas sucesivas, cuántos aciertos se pierden y qué falsos aparecen. Permitir que el nuevo lector se abstenga ante evidencia contradictoria de un lector anterior. Congelar la regla antes de evaluarla en otras manos. Estos datos ya se usaron para el diagnóstico.
