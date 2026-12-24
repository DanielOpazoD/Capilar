# Capilar 466 · Controles difíciles de recuperación y localización

En esta prueba una misma mano generada aparece con recuperación completa, con recuperación interrumpida cerca del 90 % y sin blanqueamiento. La pregunta es si el lector puede seguir la zona comprimida cuando un dedo vecino cambia de color o el archivo pierde contraste. La estructura de las comparaciones conserva el [diseño de 460](../Ciclos456/Banco460.md). Hay nuevas semillas de mano, asignación de condiciones, tiempos y distribución de detenciones. Se evalúa la generalización dentro del mismo simulador. La representatividad de un iPhone físico y la validez en pacientes quedan pendientes.

## Diseño antes de la lectura

| Partición | Semillas | Manos | T90 <6 s | 6 a <7 s | 7 a <8 s | 8 a 8,5 s | Controles | Archivos |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Desarrollo | 31023001–31023008 | 8 | 1 | 2 | 3 | 2 | 16 | 72 |
| Examen | 31024001–31024024 | 24 | 3 | 6 | 9 | 6 | 48 | 216 |
| Réplica | 31025001–31025024 | 24 | 3 | 6 | 9 | 6 | 48 | 216 |

Los tiempos y controles se cuentan una vez por escena. Cada escena produce tres archivos. Solo examen y réplica contribuyen a la evaluación final, con 432 archivos de 48 manos. Entre ellos hay 108 recuperaciones de menos de 8 s, de las cuales 90 duran de 6 a menos de 8 s. Hay además 36 prolongadas y 288 controles. Las tres copias de cada episodio y los otros episodios de la misma mano viajan juntos en cualquier remuestreo. Aunque todas las películas tengan huellas distintas, la unidad independiente de la simulación sigue siendo la mano.

Se asignan seis factores binarios equilibrados por parejas dentro de bloques de ocho manos. Varían la cinética de Hill o biexponencial, el contraste del tejido, el descenso de iluminación, el desplazamiento de cámara, el parámetro de movimiento del brazo y un distractor en otro dedo. Los factores no abarcan todas las interacciones posibles. Las seis columnas ortogonales no son un factorial completo de 64 combinaciones. Se mantienen la forma, la trayectoria, la iluminación, el objetivo y el vecino de cada mano al cambiar entre las tres escenas.

En 24 de las 48 manos el cambio del vecino es intencional y se conserva incluso cuando el dedo comprimido carece de blanqueamiento. Este grupo prueba si la recuperación aparente en otra posición basta para confundir al lector. La aleatorización del guante y el número de dedos proviene del simulador. De las 48 manos, 21 llevan guante, 15 tienen tres dedos y 13 combinan guante y distractor. El objetivo tiene índice interno 0 en 18 manos, 1 en 25 y 2 en cinco. Estos índices son conocidos solo durante la generación y la evaluación. Son demasiado pocos casos del tercer dedo para establecer un rendimiento preciso por posición.

## Qué cuenta como recuperación

El origen es el inicio de la retirada del operador. Se registran 301 valores a 30 Hz, desde ese momento hasta los diez segundos posteriores. La referencia de cada nivel entre 60 y 95 % es el primer cuadro en que la media ponderada de las 13 zonas simuladas alcanza el corte. La escena sin blanqueamiento no tiene denominador de recuperación. En la escena interrumpida la serie sigue la misma evolución media de la completa hasta su detención, comprobada con tolerancia de 10⁻⁹. En cada bloque hay una detención al 85 %, una al 88 %, tres al 89 % y tres al 89,5 %.

En las 48 manos de examen y réplica se observa el siguiente efecto de cambiar el corte, contado una sola vez por episodio.

| Corte | Escenas completas con cruce en 10 s | Detenidas con cruce | Diferencia media frente a T90 en escenas completas con ambos cruces |
|---|---:|---:|---:|
| 85 % | 48/48 | 48/48 | −1,447 s |
| 88,5 % | 48/48 | 36/48 | −0,506 s |
| 90 % | 48/48 | 0/48 | 0 s |
| 95 % | 20/48 | 0/48 | +2,305 s |

La detención al 89–89,5 % representa el 75 % de los controles detenidos, frente al 50 % en 460. Esta concentración de casos difíciles condiciona la tasa de falsos positivos e impide comparar rondas sin reevaluar los lectores sobre los mismos archivos. Un cambio del criterio al 88,5 % convertiría en cruces 36 controles de 48 por definición. El T95 queda censurado en 28 de las 48 recuperaciones completas. La última diferencia media de la tabla solo describe las 20 que alcanzaron el 95 % a tiempo.

## Auditoría de las codificaciones

Cada terna parte de una misma secuencia RGB de ocho bits, verificada mediante una huella común antes de codificar. Se usan H.264 RGB sin pérdida, H.264 YUV 4:2:0 con CRF 18 y H.264 YUV 4:2:0 con CRF 28. La comparación entre CRF 18 y 28 mantiene la misma conversión cromática. La comparación frente a RGB incluye el efecto de la conversión y el submuestreo. OpenCV recuperó exactamente los 81.930 cuadros de las 168 películas RGB. Se verificaron 504 SHA-256 de archivo distintos, 432 en examen y réplica. Las semillas, claves, parejas y huellas de película, de entrada RGB y de imagen previa a los cambios de cámara son disjuntas respecto de las cuatro particiones de 460, incluida su ampliación de 16 manos.

[Colisiones466.json](Colisiones466.json) registra la primera diferencia de píxeles entre cada escena completa y su control detenido. Se usa el primer cuadro distinto de cualquier canal BGR de OpenCV, desde el inicio del archivo hasta medio segundo después del T90 de la escena completa, ambos inclusive. Los datos de los lectores no intervienen. El campo `firstFrame` se expresa en cuadros respecto a la retirada programada. Un valor negativo indica una diferencia previa. Un nulo significa que al llegar a T90 + 15 cuadros aún no se había observado ninguna diferencia. La identidad de los archivos completos se decide por separado con `sameFile`.

| Formato | Parejas | Iguales hasta T90 | Iguales hasta T90 + 0,5 s | MP4 idénticos |
|---|---:|---:|---:|---:|
| RGB conservado | 48 | 0 | 0 | 0 |
| CRF 18 | 48 | 0 | 0 | 0 |
| CRF 28 | 48 | 6 | 3 | 0 |
| CRF 28, subconjunto de 6 a menos de 8 s | 30 | 4 | 2 | 0 |

Las seis parejas idénticas hasta T90 contienen detenciones del 89 o 89,5 %. De las tres parejas idénticas hasta medio segundo después, dos son de examen y una de réplica. Ninguna de las 144 comparaciones encontró diferencias previas a la retirada. Un solo píxel distinto en cualquier parte del video puede reflejar el comportamiento del códec. Esta prueba solo establece en qué intervalos fue imposible distinguir dos videos a partir de sus píxeles decodificados. Las diferencias posteriores no prueban por sí solas una recuperación del tejido.

En CRF 28 la primera diferencia de píxeles apareció con una mediana de cuatro cuadros de retraso respecto de la misma pareja en RGB, unos 0,13 s. En al menos siete de 48 parejas se retrasó medio segundo o más. Para estos cálculos se restan los valores de `firstFrame` de ambos formatos. Si el valor de CRF 28 es nulo se usa como cota inferior el cuadro de T90 + 16. Esta es una medida de pérdida de evidencia al codificar, distinta del error temporal de cualquier lector.

En la captura previa de características hubo 6 archivos de réplica que no produjeron matriz de observación. Las 216 tomas de réplica se mantienen en el denominador. En desarrollo y examen se produjo una matriz por archivo.

## Reproducción

Ejecutar estos comandos desde Research/Ciclos462 en el repositorio completo con FFmpeg, los entornos de simulación e inferencia previos y las cuatro series de metadatos históricos de 460. Se necesitan las aserciones activas. No hay llamadas a servicios de pago.

```bash
source ./entorno.sh
CAP_RENDER=10 bash simular466.sh render
CAP_CPU=8 CAP_COLOR=2 bash simular466.sh capture
"$P" -Bu colisiones466.py
bash simular466.sh profiles
"$P" -B -m unittest pruebasBanco466
```

Los subcomandos de simular466.sh aceptan uno o varios de los argumentos `desarrollo`, `examen` o `replica`. En esta ejecución se inició cada fase conforme quedaban completas las anteriores para su partición, con extracción anticipada de fotos de réplica mediante la misma rutina y verificación SHA de cada MP4. Las cachés locales se guardan en `build/ciclos462/banco`. Para reanudar tras un cambio de generador, se requiere una carpeta de trabajo nueva. Las huellas pueden depender de las versiones del codificador y decodificador.

Los registros de `meta` contienen la verdad del simulador. `banco466.inputs(tag)` y `banco466.profiles(tag)` recuperan los tensores por archivo. `banco466.read(tag)` adjunta los desenlaces para la evaluación posterior al sellado. Las etiquetas, la identidad del dedo real, los datos latentes y el video emparejado deben permanecer fuera de la inferencia de una toma.
