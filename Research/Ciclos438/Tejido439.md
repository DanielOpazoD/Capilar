# Capilar 439–440 · Qué cambia en la huella cuando se comprime el video

**Resultado.** En las 384 escenas históricas el índice local de rojo sobre verde fue superior en la llegada al 90 % que en la detención previa antes de codificar el video. Con CRF 28, esa relación se conservó en 255 escenas de 384. Al mirar un segundo más tarde se conservó en 321. El contraste está disponible más a menudo en la ventana tardía. La prueba usa el instante verdadero del cruce y una máscara del simulador. Por eso aún hay que comprobar si un lector autónomo puede aprovechar esa diferencia.

| Señal en la huella | Llegada superior | Signo invertido | Empate | Llegada superior en lentos de 6 a <8 s |
|---|---:|---:|---:|---:|
| RGB inicial, desde T90 | 384 | 0 | 0 | 192/192 |
| CRF 18, desde T90 | 329 | 55 | 0 | 162/192 |
| CRF 28, desde T90 | 255 | 103 | 26 | 110/192 |
| RGB inicial, desde T90 + 1 s | 384 | 0 | 0 | 192/192 |
| CRF 18, desde T90 + 1 s | 373 | 11 | 0 | 185/192 |
| CRF 28, desde T90 + 1 s | 321 | 51 | 12 | 156/192 |

En la primera ventana, CRF 28 perdió 19,3 puntos porcentuales de ordenaciones correctas respecto a CRF 18. Intervalo de remuestreo del 95 % de −25,0 a −13,5 puntos. La mejora al desplazar la ventana un segundo fue de 11,5 puntos en CRF 18 (7,6 a 15,4) y 17,2 en CRF 28 (12,0 a 22,4). La segunda ventana incluye más separación física entre las trayectorias. No implica que se deba sumar un segundo al T90.

## Qué aporta el intercambio

La huella ocupa el 4,7 % de los píxeles muestreados y contiene el 89,7 % de la diferencia absoluta RGB entre la llegada y su pareja detenida en la primera ventana previa a la codificación. Después contiene el 8,4 % con CRF 18 y el 10,0 % con CRF 28. La diferencia absoluta por muestra del centro también crece, de 0,267 niveles a 1,188 y 1,099. Un aumento de diferencia absoluta puede coexistir con una pérdida de orientación cromática. El resto del dedo, el vecino y el fondo cambiaron aun cuando ambos clips provenían de una misma intervención de iluminación y movimiento.

Al comparar cada huella con el resto de su dedo, el total de pares ordenados correctamente cambia de 329 a 331 en CRF 18 y de 255 a 245 en CRF 28. La referencia externa invirtió un signo local inicialmente correcto en 11 y 19 escenas respectivamente. En cuatro de los 26 empates locales iniciales con CRF 28 había diferencias de píxeles exclusivamente fuera de la huella. Detectar movimiento de color en alguna parte de la imagen puede inducir a error.

## Las cinco falsas alarmas previas

La tabla muestra la diferencia local entre las dos películas en la escala de color descrita más abajo. Un valor positivo significa que la llegada supera a la detención. Los valores positivos se conservaron en los cinco controles que recibieron una respuesta falsa. Esto descarta la ausencia total de señal local como explicación única. Para el lector real sigue faltando la película alternativa con la que aquí se compara.

| Banco | Mano | CRF | T90 de la llegada | Desde T90 | Desde T90 + 1 s |
|---|---:|---:|---:|---:|---:|
| 436 | 31008005 | 28 | 2,933 s | 0,272 | 0,097 |
| 436 | 31008010 | 28 | 6,233 s | 0,245 | 0,461 |
| 436R | 31010004 | 18 | 8,500 s | 0,278 | 1,203 |
| 436R | 31010012 | 18 | 8,233 s | 0,050 | 0,251 |
| 436R | 31010012 | 28 | 8,233 s | 0,005 | 0,155 |

**Riesgo de pérdida en una toma.** La predicción cruzada logró AUC de 0,621 y Brier de 0,1763 frente a 0,1823 con la frecuencia constante. Sobreestimó el riesgo en CRF 18 (21,2 % previsto y 14,3 % observado) y lo subestimó en CRF 28 (25,6 % frente a 33,6 %). La discriminación es modesta. No se recomienda retirar una cifra por esta señal. Queda por estudiar si ayuda a decidir cuándo esperar y comprobar la evolución de la misma zona antes de aceptar un resultado.

## Qué se intervino

Se reutilizaron exclusivamente los bancos históricos 436 y 436R. Son 96 manos, con dos cinéticas y dos combinaciones de luz y movimiento por mano. Hay 384 escenas de comparación. Cada escena tiene una llegada al 90 % y una detención anterior, con versiones CRF 18 y 28 de cada desenlace. Se decodificaron los 1.536 MP4. Los controles sin evento no tienen gemelo de detención, por lo que quedan fuera de este contraste. Las observaciones dentro de cada mano están relacionadas.

**Referencia original.** El generador volvió a producir el RGB que recibió el codificador. Se comprobó el SHA-256 de la secuencia base y el de todos los cuadros RGB enviados a H.264 con los valores guardados durante la generación histórica. También se verificó el SHA-256 de cada MP4. El RGB original ya trae la iluminación, el ruido y el movimiento simulados. La comparación posterior incluye la conversión de color, el submuestreo, la codificación y la decodificación a RGB. No se puede adjudicar todo el efecto exclusivamente a la cuantización. En el CSV el código 0 designa esta entrada original.

**Geometría.** La máscara del simulador se transporta con los mapas de deformación y proyección del tejido, las transformaciones de cámara y el desplazamiento añadido. El centro corresponde a peso de huella ≥0,5, el anillo a peso ≥0,1 y <0,5. La unión de ambos define la huella. Se distinguen el resto del mismo dedo, otras superficies de la mano y el fondo. Es una máscara privilegiada del generador. No pretende demostrar que el lector localice ese mismo tejido en un iPhone real. El borde puede mezclar estructuras por desenfoque e interpolación.

**Dos ventanas.** Se examinan los cuadros 0 a 14 desde el T90 de la llegada y los cuadros 30 a 44 desde esa misma referencia, siempre a 30 Hz. La segunda ventana termina antes de 10 s aun para la recuperación más lenta. Se usa el mismo tiempo en su pareja detenida. Es una investigación retrospectiva que conoce la referencia. No puede determinar por sí misma cuándo detener el reloj sin ese conocimiento.

**Intercambio.** En cada cuadro se calcula el índice de color 100 × ln[(R+1)/(G+1)]. La lectura óptica simple es su media en la huella menos su media en el resto del mismo dedo. Se parte de la imagen del control y se sustituye solo la huella por la de la llegada. Después se repite sustituyendo solo el exterior. Como la transformación es puntual, intercambiar los índices equivale a intercambiar los píxeles antes de calcular el índice, después de decodificar. No se vuelve a comprimir la composición. Las dos contribuciones se suman exactamente para este índice, y se verifica esa identidad en cada comparación. El fondo y los demás dedos no entran en este índice. Se cuantifica su cambio por separado a través de la suma de diferencias absolutas RGB.

**Interpretación.** Un signo positivo significa que el índice en la llegada supera al de la detención. La tolerancia numérica de empate es 10⁻⁸. Un signo correcto puede corresponder a una diferencia tan pequeña que resulte inútil para una lectura individual. Ninguna tasa de ordenación de pares equivale a exactitud del T90, sensibilidad o especificidad. Las proporciones de diferencia RGB ponderan cada muestra de píxel, mientras que los recuentos de signos dan el mismo peso a cada escena. Los intervalos percentiles del 95 % se obtienen por 10.000 remuestreos de manos completas estratificados por banco y banda temporal. Las comparaciones de las dos ventanas y los tres formatos mantienen los mismos pares.

## Señal individual de 440

Se ensayó una regresión logística regularizada de 23 variables. Recibe los perfiles de una sola toma, con amplitud, ruido, soporte y estabilidad espacial y temporal de las 13 zonas en dos direcciones cromáticas. No recibe T90, identidad, cinética, CRF, máscara privilegiada ni el video gemelo. El objetivo de entrenamiento se construye con los pares y pregunta si una huella con signo positivo en RGB pierde ese signo en la primera ventana al decodificar. Si el RGB original ya carece del signo esperado, esa escena se excluye de esta pregunta. Ambos desenlaces reciben la misma etiqueta de pérdida.

Se predice cada banco completo con el ajuste y la normalización aprendidos en el otro. Cada modelo se compara con la frecuencia de pérdida del banco usado para su entrenamiento. Los pesos exportados para futuras investigaciones se ajustaron después sobre ambos bancos. La salida queda fuera del decisor y de la evaluación de manos nuevas. No se estableció ningún umbral de veto. Generalizar a casos sin evento, otros simuladores o una grabación real sigue pendiente.

## Reproducción

El paquete con NumPy permite recalcular el resumen de las intervenciones y ejecutar las pruebas.

```bash
python3 -B compresion440.py
python3 -B -m unittest pruebasTejido439
```

La regeneración completa requiere el repositorio histórico, el entorno de simulación y los videos y perfiles preservados de 436 y 436R. Las matrices RGB temporales se guardan en la carpeta de trabajo, fuera del paquete.

```bash
cd Research/Ciclos438
source ./entorno.sh
bash regenerar439.sh --workers 3
"$P" -B intercambio439.py --workers 2
"$P" -B compresion440.py
"$P" -B riesgo440.py
"$P" -B -m unittest pruebasTejido439
```

[Medidas de cada intercambio](Intercambios439.csv) · [Resumen y remuestreos](Compresion440.json) · [Riesgo en el otro banco](Riesgo440.json)
