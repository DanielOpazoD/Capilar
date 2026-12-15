# Plan de recuperación de cifras del pulpejo · ronda 17

Versión de partida 2.1.15 en `9bfc2d7`. Se congelan las reglas antes de consultar resultados de prueba. Las películas y las mediciones de la versión anterior pueden generarse en paralelo. Solo se consultan las etiquetas y resultados conjuntos de las pruebas tras fijar el selector. Las simulaciones no representan una validación clínica.

## Desarrollo y cierre

Las rondas 13 a 16 y el piloto de 800 vídeos de esta ronda son desarrollo. Las referencias se generan con las escenas antes de ejecutar la app. Se reserva cada semilla completa, incluidas todas sus variantes. Los vídeos reales, las respuestas humanas y la reserva 2.1.5 quedan fuera. No se ajusta con pruebas nuevas.

Se entrenan modelos de acierto y magnitud de error sobre 1.511 lecturas de 1.348 semillas de los archivos históricos 13 a 15, refuerzo y calibración 16. Se pondera por el inverso de la multiplicidad de cada semilla. La clasificación de reflejo de 2.1.15 queda fija. Las pruebas antiguas de 2.1.15 se usan para diagnóstico y selección, sin incorporarlas al entrenamiento de árboles. Los cortes se eligen en desarrollo. El selector de `selector.py` queda fijado con SHA-256 `fd5d5bef56df590826e0101b41a1fb45e02d554a12d2e76290c14c867a0b641e` para los pesos y cortes.

## Dos comprobaciones distintas

Se conserva cada cifra ya emitida y cada rechazo. Las dos vías adicionales solo actúan en una lectura con intervalo, meseta estable, reposo e identidad comprobados, color sin alerta, señal repetible, controles temporales, espaciales y de iluminación favorables, y un único motivo pendiente. El cruce original, la retirada, el intervalo y la trayectoria no se cambian. La puntuación de los árboles no es una probabilidad calibrada.

* Si solo discrepa el ajuste respecto del cruce, se exige puntuación mínima 0,75.
* Si solo se repite el color entre cuadros, se exige 0,85, verde concordante, muestras renovadas a ambos lados y pausa dentro del margen. El corte superior busca limitar el efecto de la compresión.

## Comprobación independiente

Prueba, réplica y cierre suman 1.440 recuperaciones generales de 0,5 a 10 s, 720 controles y 240 vídeos cortados. Cada serie incluye 48 recuperaciones por tramo de duración, igual número con y sin guantes, y con uno o varios dedos. La serie de 5 a 10 s comprende 240 recuperaciones, 120 controles y 40 cortes. Se informará por separado y también en el total para describir la composición.

El ensayo de encuadre compara tres recortes de 120 escenas nuevas de un pulpejo sin guante. Para cada escena se comprueban los fotogramas compartidos antes de medir. Solo 64 maniobras rápidas llegan a su T90 en las tres tomas. Además hay 32 recuperaciones más lentas y 24 controles. Son pares descriptivos, excluidos del mínimo de cifras. Cualquier fallo nuevo, incluido un punto sobre un corte o control, veta la vía implicada.

## Decisión

1. Comparar a precisión interna y a centésimas. Un acierto exige que ambas difieran de la referencia a lo sumo en el mayor de 0,15 s o el 5 % de dicha referencia. Se mide desde el primer cuadro de retirada hasta el cruce continuo programado. Un falso positivo es cualquier lectura sobre un control. Vigilar también toda conversión de un intervalo falso en cifra y cualquier cifra en un vídeo cortado.
2. Cada vía se evalúa separadamente. Se descarta completa si añade una cifra fuera de margen, una cifra en un control o un corte, o si tiene menos de tres altas repartidas en al menos dos series independientes. Ambas pasan a la evaluación conjunta si cumplen. Si solo una cumple se evalúa esa única vía. Ninguna excepción por caso.
3. Para incorporar el resultado exigir al menos diez altas correctas en total y tres en las generales, en al menos dos series generales. Se exige precisión en margen sin descenso en cada serie, mismo error en las cifras previas y error medio absoluto visible sin aumento en las generales reunidas y en el total. Informar también error de las altas por separado e intervalos binomiales exactos. Sin retirar puntos previos ni añadir falsos positivos de ningún tipo. Si falta evidencia, el selector se queda fuera de la app.
4. Se comprobará paridad numérica Python y Swift, igualdad de los resultados previos salvo la presentación autorizada y reproducción directa en vídeo de todas las propuestas, los controles con lectura y una muestra de rechazos y cifras originales. No se presentarán los subgrupos pequeños como evidencia de generalización.
