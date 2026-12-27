# Capilar 430 · Disponibilidad visual en torno a ocho segundos

Se pregunta si una grabación de una recuperación que alcanza el 90 % conserva diferencias respecto a un control idéntico salvo por una detención temprana. Esta auditoría compara píxeles emparejados y deja cerradas las predicciones. La inferencia con una toma aislada no dispone de su pareja.

## Diseño

El examen usa las manos 31003001 a 31003024 y la réplica las manos 31004101 a 31004124. Las doce manos de la prueba de velocidad 424 empezaban en 31004001, por lo que se reservó una numeración distinta. Los perfiles de entrenamiento, las manos de velocidad y las dos series nuevas se auditan por separado. Todos los ejemplos proceden del mismo simulador sintético. No hay grabaciones humanas ni datos clínicos.

El T90 es el primer cuadro que alcanza el umbral desde el comienzo de la retirada. Se simulan 10 segundos completos posteriores a la retirada a 30 Hz. El análisis retrospectivo utiliza como máximo 9,90 s. En 430 se incluyen **todos los cuadros del 234 al 246** como tiempos de cruce de distintas manos. Entre 7,80 y 8,20 s hay 13 manos con 104 recuperaciones, frente a ocho manos con 64 recuperaciones en 424. Se conservan los totales de las cuatro bandas y los tiempos de 2 a menos de 7 s. La comparación de modelos debe hacerse en las mismas tomas de 430, pues cambian tanto las manos como la distribución temporal respecto a 424.

Cada mano aporta dos familias de curva, Hill y doble, con una llegada y una detención de cada familia y una escena sin evento. Las detenciones ocurren al 88 %, 89 %, 89,5 % o 89,9 %. Cada tope aparece en tres manos por banda y en 96 controles en total. Una detención y un control sin evento carecen de T90. En las tablas se agrupan por el T90 de la llegada correspondiente. El guante pertenece al operador y es una característica de la simulación de cada mano.

Cada escena se graba con luz estable y en descenso. Una de ambas luces se asocia a movimiento añadido. La asignación se equilibra entre manos, pero dentro de una mano los dos efectos siguen parcialmente confundidos. Las dos codificaciones H.264, CRF 18 y 28, reciben la misma entrada RGB para cada escena, luz y movimiento. Esto permite estudiar cada par de compresión directamente. Los 20 videos por mano son variantes dependientes. Las comparaciones de incertidumbre deben agruparlos por mano, con estratos por serie y banda.

## Comparación de imágenes

Se verifican las huellas de los MP4, el formato YUV 4:2:0, el número de cuadros y los tiempos de presentación individuales. El número de cuadro de la primera diferencia se expresa respecto al inicio de la retirada. Las comparaciones acumuladas incluyen el cuadro del corte. Una diferencia en un único píxel en cualquier parte de la imagen basta para que los flujos sean distintos. No indica que la diferencia pertenezca al pulpejo ni que baste para medir un cruce con un video aislado.

La auditoría adicional mide la diferencia durante 15 cuadros, desde el cuadro del T90 hasta el anterior a T90 + 0,5 s. Por cada pareja, en `afterT90` se conserva la cantidad de cuadros con alguna diferencia, la diferencia absoluta media en luma Y y en crominancia U/V, la fracción de muestras distintas por plano y la diferencia máxima en unidades de código de ocho bits. La comparación agregada empareja ambas compresiones por mano, familia, luz y movimiento. Las proporciones describen la imagen completa. Una media mayor también puede indicar distorsión del códec. No representa flujo sanguíneo ni absorción. La diferencia acumulada hasta T90 + 0,5 s y la diferencia dentro de estos 15 cuadros corresponden a preguntas distintas.

## Control de identidad

| Serie | T90 simulado | Manos | Con guante | Llegan al 90 % | Detenidas | Sin evento |
|---|---|---:|---:|---:|---:|---:|
| Examen | 2 a <6 s | 6 | 2 | 48 | 48 | 24 |
| Examen | 6 a <7 s | 6 | 5 | 48 | 48 | 24 |
| Examen | 7 a <8 s | 6 | 2 | 48 | 48 | 24 |
| Examen | 8 a 8,5 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 2 a <6 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 6 a <7 s | 6 | 2 | 48 | 48 | 24 |
| Réplica | 7 a <8 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 8 a 8,5 s | 6 | 5 | 48 | 48 | 24 |
| **Total** | **2 a 8,5 s** | **48** | **25** | **384** | **384** | **192** |

La [auditoría del banco](Banco430b.json) comprobó los 240 originales y las 480 entradas RGB al codificador. No se comparte semilla, clave o archivo MP4 con los 13.544 registros de 370 a 424 ni con los 144 del desafío 406. Las pruebas compararon también los RGB originales y los flujos ajustados de exámenes 412, 418 y 424, de los bancos de entrenamiento 409 y 415 y de los lotes de velocidad 412, 418 y 424. La inspección adicional de las doce manos de velocidad 430 no encontró solapamiento con el banco principal. La huella de sus 288 registros fue `4c2db385e285fb603c9e966b4ae92806799593955667ebb975833a012f24274d`.

Hay 960 grabaciones y 959 MP4 distintos. En la mano 31004113, la recuperación a 5,867 s y el control detenido al 89 % dan exactamente el mismo archivo en CRF 28, con curva Hill, luz estable y movimiento. Las entradas RGB tienen huellas diferentes. La compresión perdió aquí toda la evidencia que permitía separar ambos desenlaces. Se mantienen ambos registros. Sus claves son `81263b80d8a9f4c268e5491f` y `16cbff8622d83ca334efb88f`.

## Disponibilidad al cruzar

[Comparaciones de píxeles por pareja](Pixeles430b.json). Cada fila por banda y calidad contiene 48 parejas. La última columna se refiere al tiempo desde la retirada, no al tiempo transcurrido desde el cruce.

| T90 de la llegada | CRF | Iguales hasta T90 | T90 + 0,5 s | T90 + 1 s | Hasta 9,9 s |
|---|---:|---:|---:|---:|---:|
| 2 a <6 s | 18 | 1 | 0 | 0 | 0 |
| 2 a <6 s | 28 | 19 | 6 | 4 | 1 |
| 6 a <7 s | 18 | 0 | 0 | 0 | 0 |
| 6 a <7 s | 28 | 13 | 4 | 2 | 0 |
| 7 a <8 s | 18 | 4 | 0 | 0 | 0 |
| 7 a <8 s | 28 | 13 | 1 | 0 | 0 |
| 8 a 8,5 s | 18 | 4 | 0 | 0 | 0 |
| 8 a 8,5 s | 28 | 13 | 3 | 1 | 0 |
| Todas | 18 | 9 | 0 | 0 | 0 |
| Todas | 28 | 58 | 14 | 7 | 1 |

De las 384 parejas, 67 permanecen idénticas en el instante del cruce. Proceden de veinte manos. El tope del 89,9 % concentra 48 de esas 67. A medio segundo quedan 14 parejas de ocho manos. En ese momento se distribuyen entre los cuatro topes y todas corresponden a CRF 28. Una ventaja del diseño con detenciones al 88 % es detectar que la pérdida de evidencia visual no se restringe al control más próximo al 90 %.

## Señal distribuida y picos al comprimir

Los valores siguientes son medianas de las 192 parejas de cada compresión para el periodo de 15 cuadros que empieza al cruzar el umbral. Las últimas dos columnas comparan los mismos escenarios al aumentar la compresión. Los empates no aparecen en ellas.

| Magnitud | CRF 18 | CRF 28 | Disminuye | Aumenta |
|---|---:|---:|---:|---:|
| Diferencia absoluta media en luma | 0,458 | 0,094 | 145 | 47 |
| Diferencia absoluta media en crominancia | 0,263 | 0,057 | 134 | 58 |
| Proporción de muestras distintas de luma | 33,04 % | 5,97 % | 168 | 24 |
| Proporción de muestras distintas de crominancia | 21,85 % | 3,77 % | 151 | 41 |
| Diferencia máxima en una muestra | 8 | 13 | 36 | 147 |

La compresión alta redujo la extensión de las diferencias en la mayoría de las parejas, aunque elevó el pico en 147 de 192. Un pico intenso aislado puede coexistir con evidencia distribuida escasa. Esto justifica evaluar por separado el soporte espacial de los cambios y su intensidad en las siguientes pruebas.

Durante esos 15 cuadros no apareció diferencia alguna en 16 de las 192 parejas con CRF 28, frente a ninguna con CRF 18. La cifra acumulada de 14 se explica por dos casos adicionales con ventanas distintas. Una pareja ya había diferido antes del cruce y después volvió a coincidir, y en otra apareció la primera diferencia justo al llegar al medio segundo, fuera del periodo de 15 cuadros.

La comprobación completa de los 960 flujos, incluidos los 192 sin evento, encontró 959 secuencias YUV distintas. La única coincidencia YUV fue la misma pareja ya idéntica en MP4. La huella del conjunto ordenado de claves y huellas YUV es `3567477ac5b1f4c393ac67b723f931cf4ef9d6b093e3680622072c6504fcdd78`.

## Reproducción

Desde `Research/Ciclos426`, con los históricos, las bibliotecas de investigación y el lote de velocidad 430 ya generado, ejecutar en este orden.

```bash
source ./entorno.sh
bash simular430.sh render
"$P" -Bu pruebas430b.py --audit
"$P" -Bu pruebas430b.py --speed
uv run --with av==19.1.0 --with numpy python -Bu pixeles430b.py
uv run --with av==19.1.0 --with numpy python -Bu pruebas430b.py --full-yuv
"$P" -B -m unittest pruebas430b
bash simular430.sh parity
CAP_CPU=6 CAP_COLOR=2 bash simular430.sh capture
bash simular430.sh profiles
"$P" -Bu pruebas430b.py --profiles
```

En la ejecución local se solaparon la generación y la captura. Parte de las lecturas se adelantó en carpetas auxiliares y se incorporó por clave. Se compararon los bytes de los archivos auxiliares y finales en 641 capturas de referencia y 555 de color. Una misma captura pudo procesarse en dos trabajadores. Se verificó para las 960 tomas la correspondencia con la huella de su MP4 y para cuatro tomas la paridad de la ruta directa y la que reutiliza huellas de históricos. El comando de captura en serie reproduce el mismo procedimiento sin adelantos.

La comprobación de perfiles confirmó 480 entradas válidas en cada serie, 960 en total. Se comprobaron las dimensiones de 38 ventanas y 13 puntos del tejido para los dos canales regionales y los tres escenarios de luz, así como la identidad de las filas de entrada. La disponibilidad de un perfil no demuestra que se pueda medir el T90.
