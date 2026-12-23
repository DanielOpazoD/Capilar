# Capilar 372–376 · Contraste, luz y tiempo

[Abrir el laboratorio](Capilar376.html) · [Reproducir](Reproducir.md) · [Plan](Plan.md) · [Decisión previa a la apertura](Decision375.md) · [Registro de la nube](nube/Nube.json)

## Cómo se midió

Cada video se leyó por separado. El origen sigue siendo el comienzo de la retirada del dedo que presiona el pulpejo. El objetivo es el primer 90 % de recuperación de color programada en la simulación. El lector considera la categoría ≥8 s suficiente cuando confirma que la recuperación llegó a ese nivel. Una detención antes del 90 % es un control y aceptar ese video constituye una falsa alarma.

La cobertura puntual es la proporción de recuperaciones con cifra calculada después del cruce programado. Un acierto puntual requiere además un error absoluto inferior a 0,5 s y acertar el lado del límite de 8 s. Una categoría sin cifra puede ser una respuesta útil. El error medio se calcula sobre las cifras emitidas y puede bajar al rechazar archivos difíciles. Se informa por separado el error en los mismos videos. La evaluación es retrospectiva y usa datos sintéticos, sin validación clínica.

## Los cinco ciclos

1. **372. Datos.** Se separaron 5.264 intentos abiertos de 840 nuevos. Para entrenar se conservaron 3.240 de 3.244 intentos simulados. Se eligió la época de cada red con 818 perfiles utilizables de los anteriores 840. Los 520 de confirmación de 370R y 660 históricos también se consideraron de desarrollo al elegir las reglas. Ningún video nuevo comparte semilla de mano, clave o huella de archivo con esos bancos.
2. **373. Iluminación.** Se calculó qué fracción de las correcciones permite a dos redes situar al tejido por debajo del 90 % a los 8 s y por encima al final. Cada corrección se mantiene constante al comparar los dos instantes. También se mide el avance mínimo de las trayectorias. El solapamiento se interpreta como evidencia auxiliar.
3. **374. Redes.** Cuatro inicializaciones por arquitectura. Una red aprende a partir de la corrección central. Otra aprende también la sensibilidad del color a cambios de luz. Ambas combinan la evolución de 13 zonas, dos referencias, el nivel de déficit, el avance final y una distribución de tiempo. Las ocho redes entrenaron durante 14.400 pasos en total con 2.304.000 presentaciones de ejemplos, muchas repetidas. [Método y pesos](nube/README.md).
4. **375. Selección.** La [auditoría](Auditoria372.md) detectó rechazos en los que el reloj de 370R y otros indicadores respaldaban el cruce. También detectó lecturas cortas incompatibles con los relojes en las tres luces. Se añadió un veto y se exigió respaldo espacial y temporal para las admisiones. Sobre los abiertos, el modelo de luz central con la verificación conjunta de 373 dio 159 aciertos lentos y la alternativa de tres luces 149. La mezcla de ambas dio 155. Se fijó el primero como 376 antes de puntuar las nuevas manos.
5. **376. Evaluación.** El conjunto principal contiene dos series de 20 manos con cuatro trayectorias bajo cuatro iluminaciones. La prueba de estrés excluye esas manos y usa otras 100, cada una con una recuperación y una detención bajo luz descendente. Se conservan todos los intentos, incluso si la compresión vuelve idénticos dos archivos. [Resultados completos](Resultados376.json) · [Cada intento](Evaluacion376.csv) · [Alertas](Alertas376.csv).

## Decisión

**Usar 376 como referencia experimental para la siguiente ronda.** Cumple el criterio fijado frente a 370R en el banco principal. La mejora es pequeña y desigual. Se conservan 334R, 364 y 370R para comparar las siguientes versiones. Esta decisión no modifica el producto.

## Prueba independiente

### Banco principal

De 640 intentos, 320 eran controles. Entre las 320 recuperaciones, 256 duraron al menos seis segundos. Se incluyen 140 de 6 a menos de 8 s y 116 prolongadas. El error medio usa únicamente las cifras disponibles. Los aciertos se cuentan respecto de todas las recuperaciones del tramo.

| Lector | Cifras ≥6 s | Aciertos puntuales ≥6 s | Error medio ≥6 s | Error de 6 a <8 s | Reconoce ≥8 s | FP en controles |
|---|---:|---:|---:|---:|---:|---:|
| 334R | 24/256 | 4 | 2,03 s | 2,05 s | 1/116 | 10/320 |
| 364 | 25/256 | 10 | 0,90 s | 0,82 s | 1/116 | 7/320 |
| 370 | 22/256 | 8 | 0,67 s | 0,57 s | 1/116 | 7/320 |
| 370R | 22/256 | 8 | 0,71 s | 0,57 s | 1/116 | 7/320 |
| Solo apertura | 22/256 | 8 | 0,71 s | 0,57 s | 1/116 | 7/320 |
| Tres luces | 22/256 | 8 | 0,71 s | 0,55 s | 2/116 | 7/320 |
| Ocho redes | 25/256 | 9 | 0,71 s | 0,58 s | 2/116 | 7/320 |
| **376** | 25/256 | 9 | 0,69 s | 0,57 s | 2/116 | 7/320 |

- **Cobertura y utilidad.** Las cifras lentas pasan del 8,6 % al 9,8 % de los intentos. Al contar también las categorías sin cifra, hay 26 respuestas de 256. Las respuestas correctas para el uso propuesto, que admite ≥8 s, pasan de 8 a 10. Los nueve aciertos puntuales de 376 corresponden a nueve manos. Entre las 25 cifras lentas, seis tienen un error de un segundo o más.
- **Magnitud de la mejora.** En las mismas 22 cifras de ambos lectores, el error medio pasa de 0,715 a 0,687 s. Son tres aciertos ganados y dos perdidos. Frente a 370R, los intervalos centrales del 95 % por remuestreo de manos van de −3 a +5 aciertos, de 0 a +6 cifras y de −0,140 a +0,049 s de error. Son compatibles con poca o ninguna mejora. 364 también obtuvo 25 cifras lentas y acertó una más, con un error medio mayor.
- **Seis a menos de ocho segundos.** Las cifras pasan de 15/140 a 18/140 y los aciertos de 7 a 8. El error cambia de 0,566 a 0,573 s. Dos nuevas lecturas de 6,23 y 6,13 s se estimaron en 7,21 y 7,19 s. La tercera, de 7,33 s, se estimó en 7,30 s. Corresponden a tres manos distintas.
- **Ocho segundos o más.** Se reconocen dos de 116. Se añade la confirmación de un caso de 9,47 s como ≥8 s. Persisten cinco subestimaciones, un caso con lado incierto y 108 abstenciones. Diez intentos de dos manos constituyen cinco pares de MP4 idénticos con desenlaces diferentes. Se conservan en el análisis y el lector se abstiene en los diez. En toda la prueba hay 835 archivos distintos.
- **Variación por serie.** En las primeras 20 manos, los aciertos lentos quedan en cuatro y el error sube de 0,766 a 0,774 s. En las otras 20, los aciertos pasan de cuatro a cinco y el error baja de 0,606 a 0,532 s. La ganancia no se reproduce con la misma intensidad en ambas.

### Estrés bajo luz descendente

Otras 100 manos aportan una recuperación lenta y una detención por mano. La mitad de las recuperaciones dura entre 6 y menos de 8 segundos.

| Lector | Cifras ≥6 s | Aciertos puntuales ≥6 s | Error medio ≥6 s | Error de 6 a <8 s | Reconoce ≥8 s | FP en controles |
|---|---:|---:|---:|---:|---:|---:|
| 334R | 24/100 | 1 | 2,23 s | 2,11 s | 0/50 | 22/100 |
| 364 | 22/100 | 6 | 0,89 s | 0,74 s | 1/50 | 14/100 |
| 370 | 19/100 | 9 | 0,55 s | 0,44 s | 1/50 | 4/100 |
| 370R | 19/100 | 9 | 0,53 s | 0,40 s | 1/50 | 4/100 |
| Solo apertura | 19/100 | 9 | 0,53 s | 0,40 s | 1/50 | 4/100 |
| Tres luces | 18/100 | 10 | 0,52 s | 0,46 s | 1/50 | 4/100 |
| Ocho redes | 18/100 | 11 | 0,52 s | 0,46 s | 1/50 | 4/100 |
| **376** | 18/100 | 11 | 0,52 s | 0,45 s | 1/50 | 4/100 |

Las 18 cifras comunes empeoran de 0,470 a 0,517 s a pesar de pasar de nueve a once aciertos. La pequeña reducción del promedio sobre las cifras disponibles se explica por la retirada de una estimación corta de un caso de 9,27 s. En 6 a menos de 8 s se mantienen 15 cifras y el error sube de 0,399 a 0,451 s. Se reconoció uno de 50 prolongados. **El aumento de aciertos con el umbral de medio segundo no equivale a una mejora uniforme de precisión.**

### Seguridad y límites del método

En las tres series no se observaron falsas alarmas, anticipaciones ni errores de categoría nuevos frente a 334R, 364 o 370R al comparar por archivo. Persisten siete falsos positivos en 320 controles principales y cuatro en los 100 de estrés. Los once corresponden a detenciones bajo luz descendente. No hay evidencia de riesgo cero. En el laboratorio, el filtro de falsas alarmas permite inspeccionar cada trayectoria.

La comprobación anterior de extremos independientes, tomada aisladamente, no admitió ninguno de los 116 prolongados principales. La condición de iluminación coherente y avance mínimo dio respaldo a 38 de 116, pero también a 29 de 140 recuperaciones de menos de 8 s y 10 de 160 detenciones. En estrés dio respaldo a 16 de 50 prolongados y 13 de 100 detenciones. La verificación completa solo abrió una nueva categoría prolongada. Las dos condiciones comparadas cambian también el margen y el avance exigido. El contraste aislado no identifica el efecto causal de una sola variable.

En las curvas lentas y detenidas del banco principal, el error absoluto medio del color pendiente al final fue de 2,78 puntos porcentuales con la mezcla anterior, 2,50 con la red central y 2,44 con las tres luces. La separación de recuperaciones lentas y detenciones por orden del déficit final tuvo áreas ROC de 0,761, 0,773 y 0,772. La arquitectura que reconstruye algo mejor el nivel final no es necesariamente la que entrega más tiempos correctos. [Desglose](Contraste376.json).

Las principales causas registradas de las 230 abstenciones lentas en la prueba principal son cruce sin confirmar (67), avance incierto (55), seguimiento o señal (41), duración incierta (38), detalle insuficiente (26) y posible detención (3). Corresponden al primer motivo registrado y pueden coexistir. La prioridad de la siguiente prueba es estimar la deriva cromática local usando zonas independientes del tejido comprimido y probarla con detenciones y recuperaciones que compartan la misma iluminación. Otra prioridad es identificar por separado la retirada en videos cortos.

### Una posible mejora que descartamos por ahora

Diez de las once falsas alarmas ocurrieron en detenciones simuladas al 88 % o más. Las once ya estaban en 370R. Tras conocer las respuestas, examinamos el efecto de descartar lecturas si las dos familias de redes tienen puntuación de evento negativa. En estas 840 observaciones se habrían descartado seis alarmas y dos cifras imprecisas, sin perder aciertos útiles. En las 5.264 anteriores se habrían descartado 19 alarmas y 32 cifras, incluidas 11 respuestas útiles. Por esa pérdida y por haberse formulado después de abrir las pruebas se dejó fuera de 376. [Exploración posterior](Exploracion376.json).

## Aplicación y transferencia

Un análisis local de la grabación real disponible reprodujo el rechazo a cuatro escalas. Se observan 109 cuadros hasta 3,602 s. La retirada no quedó localizada y la ventana de investigación de 9,90 s posteriores no cabe en el archivo. El lector 376 informa ambas causas cuando la duración estimada es insuficiente. El primer cambio detectado podría corresponder a distintas fases del contacto. No asignamos un T90 al video. [Diagnóstico de la grabación](Transferencia.md).

El filtro heredado de 360 para abrir nuevas lecturas exige entre 96 y 384 píxeles por eje y al menos 10 cuadros por segundo. No se demostró transferencia a video HD, a una grabación corta ni a la cámara directa del iPhone. El simulador, sus condiciones de luz y la dependencia de las versiones anteriores limitan la generalización. No se utilizó la reserva 2.1.5 ni se modificó la aplicación de iPhone.

## Cómputo y resguardo

Tres agentes apoyaron el banco independiente, la revisión de las decisiones anteriores y el modelo de iluminación con el diagnóstico de transferencia. Se usaron cuatro tareas con una NVIDIA L4 cada una en dos regiones. Los entrenamientos efectivos se solaparon como máximo de dos en dos. La estimación de cómputo fue de 0,13 USD por duración de ejecución, o aproximadamente 0,14 USD si se incluye la espera del cliente. Es una estimación a [tarifas de Cloud Run](https://cloud.google.com/run/pricing). La factura real, el consumo de créditos, los impuestos y costes auxiliares no se verificaron. La nube recibió código y tensores simulados. Se eliminaron los dos trabajos, el bucket y la cuenta de servicio temporal. El conjunto de servicios habilitados y las vinculaciones de cuentas de servicio quedó igual al inventario inicial.

Se completaron 22 pruebas automatizadas. Las [28 relecturas directas](Paridad376.json) coincidieron con las decisiones por lotes, con diferencia numérica máxima inferior a 0,000001 s. Se comprobaron el laboratorio sin conexión a dos anchos, las huellas de entrada y pesos y la regeneración de los resúmenes desde los CSV.
