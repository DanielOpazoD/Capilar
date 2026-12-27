# Capilar 420–424 · Cuándo confiar en el reloj del pulpejo

**Se conserva 376 como base experimental.** Frente a 418, el candidato 424 ganó seis aciertos netos en 192 recuperaciones lentas y mantuvo las mismas diez falsas alarmas. Frente a 376, el error absoluto medio aumentó y aparecieron tres falsas alarmas en archivos antes libres de ellas. No cumple el [criterio de reemplazo](Plan.md). La aplicación de iPhone queda sin cambios. Todos los resultados proceden de simulaciones. Falta validación con grabaciones reales y referencias independientes.

[Abrir laboratorio interactivo](Capilar424.html) · [Resultados](Resultados424.json) · [Tabla por video](Evaluacion424.csv) · [Reproducir](Reproducir.md)

## Cuántos videos logra interpretar

El tiempo se cuenta desde el primer movimiento de retirada hasta recuperar el 90 % del contraste del pulpejo. El algoritmo revisa de forma retrospectiva hasta 9,90 s desde la retirada. Por debajo de ocho segundos se exige una cifra con error absoluto estrictamente menor de 0,5 s. Desde ocho segundos se exige reconocer que fue prolongado después del cruce. Una abstención no cuenta como acierto. El error medio se calcula solo en las cifras emitidas.

| Lector | Cifras entre 6 y <8 s de 192 | Aciertos entre 6 y <8 s | Error medio en las cifras | Útiles de 384 recuperaciones | Alarmas de 576 controles |
|---|---:|---:|---:|---:|---:|
|376|52|29|0,453 s|54|22|
|400|54|34|0,465 s|58|11|
|406|51|30|0,501 s|53|11|
|412|49|28|0,508 s|50|11|
|418|52|29|0,509 s|54|10|
|**424**|**55**|**35**|**0,478 s**|**58**|**10**|

La cobertura lenta subió de 27,1 % a 28,6 % frente a 418. Los aciertos entre las cifras pasaron de 55,8 % a 63,6 %. Si se cuentan también las abstenciones, se acertó en el 18,2 % de los videos lentos. En los 52 videos lentos medidos por ambos lectores se corrigieron cuatro errores y se perdió un acierto. El error medio bajó de 0,509 a 0,485 s. Las tres cifras adicionales fueron aciertos en tres manos diferentes.

| T90 simulado | Casos | Cifras 418 → 424 | Útiles 418 → 424 | Error medio 418 → 424 |
|---|---:|---:|---:|---:|
|2 a <6 s|96|39 → 36|24 → 22|0,578 → 0,557 s|
|6 a <7 s|96|35 → 37|24 → 28|0,428 → 0,388 s|
|7 a <8 s|96|17 → 18|5 → 7|0,676 → 0,664 s|
|8 a 8,5 s|96|6 → 6 por debajo del corte|1 → 1 prolongado|Categoría|

La principal limitación está cerca de ocho segundos. En el último grupo, 89 videos quedaron sin respuesta, seis recibieron una cifra equivocada por debajo del corte y uno se identificó correctamente como prolongado. En 7 a <8 s, 54 de las 78 abstenciones se debieron a posible detención. El seguimiento produjo perfiles en los 960 videos. Conseguir un perfil no garantiza haber identificado el final.

**Estabilidad.** En el examen, los aciertos lentos pasaron de 17 a 20 y en la réplica de 12 a 15. El total de respuestas útiles pasó de 26 a 31 en el examen y de 28 a 27 en la réplica. Con 10.000 remuestreos por mano, estratificados por banda y serie, los intervalos descriptivos del 95 % para las diferencias frente a 418 fueron de +2 a +10 aciertos lentos, de 0 a +6 cifras y de −0,061 a +0,004 s de error medio. La ventaja en error puede desaparecer. Las variantes de una mano no son sujetos independientes.

## Falsas alarmas y diferencias entre lectores

Las diez alarmas aparecieron en nueve manos. Tres detenciones al 89 %, cuatro al 89,5 % y tres al 89,9 % fueron interpretadas como cruces. Ninguna alarma entre los 192 controles sin evento ni confirmaciones prematuras. En los 384 controles con recuperación incompleta la tasa fue 2,6 %. En el total de controles fue 1,7 %.

Las diez ya existían en 418 y siguieron presentes incluso con baja dispersión entre redes. El observador 423 puntuó cuatro por debajo de 0,5. Al retirarlo, el número de alarmas se mantuvo y se recuperaron dos aciertos rápidos. Al retirar la corrección temporal del ancla, los aciertos lentos bajaron de 35 a 32. Entre las variantes, la penalización del orden temporal sin el observador de zonas obtuvo 36 aciertos lentos. Es un resultado exploratorio. Se conservó el conjunto elegido antes de conocer el examen.

**Cómo puede acertar el orden y fallar el umbral.** El conjunto dio una puntuación de recuperación mayor al video que sí cruzó en ocho de las diez parejas con falsa alarma. Aun así, en ocho parejas entregó cifras para ambos desenlaces. En las tres alarmas nuevas frente a 376, los videos correspondientes que sí cruzaron tenían un T90 de 7,50 a 7,67 s y tampoco se midieron con suficiente precisión. Esta comparación posterior usa parejas que no estarían disponibles al analizar una toma individual. [Errores emparejados](Errores424.csv).

Frente a 376 desaparecieron quince alarmas y aparecieron tres. También hubo dos nuevas confusiones por debajo del corte. En las 44 cifras lentas comunes el error subió de 0,468 a 0,473 s. El balance global de alarmas puede ocultar errores nuevos. [Detalle por archivo](Alertas424.csv).

## Qué cambió en cada ciclo

**420 · Darle una hora al reloj relativo.** Entrenamos una salida en segundos respecto a un origen de 7 s y una combinación de siete estimaciones. La supervisión absoluta cambió el comportamiento relativo. En 96 tríos independientes, el reloj diferencial anterior separaba en promedio 1,78 s dos recuperaciones que diferían en 2 s. El nuevo reloj anclado separó 1,13 s. La mediana ordinaria pasó de 0,71 a 0,85 s. Un desplazamiento relativo carece de origen propio, por lo que no se compara su error absoluto con el de un reloj completo.

| Lectura interna, sin abstenciones | Media si T90 = 6,5 s | Si T90 = 7,5 s | Si T90 = 8,5 s | Error absoluto medio | Diferencia entre formas con igual T90 |
|---|---:|---:|---:|---:|---:|
| Mediana 418 | 7,21 | 7,67 | 7,92 | 0,561 | 0,288 |
| Mediana 424 | 7,19 | 7,74 | 8,03 | 0,584 | 0,353 |
| Reloj anclado 424 | 6,95 | 7,60 | 8,08 | 0,616 | 0,535 |

El ancla redujo el sesgo medio en los tres tiempos, pero el error individual aumentó. Al cambiar la forma de la curva sin cambiar el T90, la lectura se desplazó en promedio 0,247 s más que la mediana 418, con intervalo de remuestreo por mano de +0,160 a +0,326 s. El simulador permite aislar ese efecto en 144 parejas. [Diagnóstico completo](Velocidad424.json).

**421 · Localizar una inversión.** En el falso positivo histórico al 88 %, diez de las trece zonas favorecían el orden correcto. Una lectura lineal de la entrada completa ya reproducía la inversión. Intercambiar en la pareja las señales desde el segundo seis cambió el signo del margen al intervenir juntos el reloj previo y los gradientes. Intervenir cada grupo por separado dejó el signo equivocado. Es una prueba del comportamiento del modelo sobre esa pareja, insuficiente para localizar una única capa responsable. [Sondas e intervenciones](Capas421.md).

**422 · Preservar los gradientes.** Se cruzaron dos cambios, enseñar el orden temporal del déficit después de la divergencia y entrenar un observador compartido en trece puntos. Cuatro semillas por combinación. Las zonas comparten etiqueta y están correlacionadas. [Entrenamiento y limitaciones](nube/README.md).

**423 · Comprobar el acuerdo.** Un estimador óptico separado de las redes contrasta la recuperación con una detención. Se perturbó además el reloj de entrada en ±0,5 s. Los votos provienen del mismo video y pueden compartir un error. [Estimador óptico](Compartido423.md) y [regla congelada](Decision424.md).

**424 · Manos nuevas.** Dos series de 24 manos, con 20 variantes por mano y el mismo simulador. En otros 12 sujetos simulados se hicieron las 288 pruebas de velocidad. Cada decisión usa un único video. En 75 de las 384 parejas de recuperación y detención los píxeles seguían idénticos al cruce. En seis seguían así medio segundo después y una pareja permaneció visualmente idéntica hasta el final. Sus dos registros se mantuvieron en los denominadores. [Diseño](Diseno424b.md) y [comparación de píxeles](Pixeles424b.json).

## Siguiente experimento propuesto

1. **426.** Conservar el reloj relativo 418 sin modificar sus pesos y entrenar por separado el desplazamiento absoluto. Exigir que se conserve la sensibilidad a la velocidad al cambiar de forma.
2. **427.** Entrenar con controles emparejados al 89–89,9 % y medir por separado el orden correcto y el error de aceptar ambos videos. Calibrar la evidencia de cruce en una sola toma con manos ajenas al entrenamiento.
3. **428.** Medir cuánto se conserva al comprimir el mismo video. De 192 recuperaciones por nivel de compresión se obtuvieron 45 respuestas útiles en CRF 18 y 13 en CRF 28. Solo ocho escenas fueron útiles en ambas versiones. Ensayar consistencia cuando la diferencia entre desenlaces siga visible.
4. **429.** Desacoplar el veto del observador 423 de la estimación temporal y comprobar en desarrollo cuándo descarta respuestas rápidas correctas. Comparar con el brazo de orden temporal solo.
5. **430.** Repetir en manos inéditas enriquecidas en torno a ocho segundos. Comparar con 376, 418 y 424 por archivo. Mantener separados los videos reales, que requieren una referencia independiente.

## Recursos y trazabilidad

Cuatro NVIDIA L4 de Google Cloud entrenaron 16 redes con 38.400 actualizaciones y 6.144.000 presentaciones de ejemplos sobre 8.474 perfiles sintéticos de entrenamiento. Se usaron 660 perfiles de verificación y 420 de calibración. El coste estimado con espera es de USD 0,45 en esta ronda y USD 35,70 acumulados, sujeto a facturación. Se borraron las dos tareas, el depósito y la cuenta temporal. Las listas revisadas de servicios y permisos volvieron al estado inicial. [Registro de cómputo](nube/Nube.json).

Se congelaron la política y los pesos antes de probar las 60 manos nuevas. El [sello](Sello424.json) permite comprobarlos. La reserva 2.1.5 permaneció apartada. El ZIP incluye la auditoría reproducible y los pesos de esta ronda. Para reanalizar MP4 se requiere el árbol histórico del proyecto.

Pasaron las 48 pruebas automáticas. Se repitió la lectura desde los píxeles en 183 archivos seleccionados, incluidas las respuestas de 424, y se verificó la concordancia con el análisis por lotes. El laboratorio se probó en cuatro anchos de pantalla. [Relecturas](Paridad424.json).
