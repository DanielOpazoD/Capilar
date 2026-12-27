# Capilar 484 · Qué información queda cerca de los ocho segundos

[Diseño y referencias](Auditoria484.json) · [Parejas codificadas](Colisiones484.json) · [Coincidencia espacial](HuellaBanco484.json) · [Generador](banco484.py)

La prueba estudia si la imagen permite distinguir un T90 entre 7,5 y 8,5 segundos de una recuperación que se detiene poco antes del 90 %. Compara la misma escena con desenlaces distintos. Toda referencia procede del simulador y la unidad de independencia es la mano. Las cifras de esta página describen la dificultad de las imágenes. El rendimiento del lector se informa por separado.

## Qué cuenta el banco

| Partición | Semillas | Manos | <7,5 s | 7,5 a <8 s | 8 a 8,5 s | >8,5 s | Archivos |
|---|---|---:|---:|---:|---:|---:|---:|
| Desarrollo | 31036001–31036016 | 16 | 2 | 6 | 6 | 2 | 144 |
| Examen | 31037001–31037032 | 32 | 4 | 12 | 12 | 4 | 288 |
| Réplica | 31038001–31038032 | 32 | 4 | 12 | 12 | 4 | 288 |

Se observa desde el comienzo de la retirada hasta los 10 segundos inclusive, en 301 muestras a 30 cuadros por segundo. El T90 es el tiempo hasta el primer cuadro en el que la recuperación ponderada de 13 zonas alcanza el 90 %. Los dos extremos de la banda de interés entran en la evaluación. Entre examen y réplica hay una mano justo a 7,5 s, una a 8 s y dos a 8,5 s. Seis estratos consecutivos cubren los cuadros 225–229, 230–234, 235–239, 240–244, 245–249 y 250–255. Otros dos, 60–224 y 256–285, permiten detectar retrocesos fuera de la banda. Cada estrato tiene ocho manos de prueba. El menor T90 de prueba fue 2,733 s y el mayor 9,500 s.

Cada escena tiene tres desenlaces. Uno alcanza el 90 %, otro conserva la misma trayectoria hasta detenerse en 89 o 89,5 % y el tercero carece de blanqueamiento del objetivo. La fracción de recuperación en el tercero queda indefinida. Se comprueba que la curva detenida coincide con la original truncada con tolerancia de 10⁻⁹. Tres codificaciones de cada desenlace producen nueve archivos por mano. El examen y la réplica suman 576 archivos, de los que 144 tienen T90 dentro de la banda, 48 fuera y 384 son controles. La ampliación de confirmación se mantiene aparte.

La asignación por bloques de ocho manos equilibra la forma de recuperación (Hill o biexponencial), la iluminación (estable o en descenso), el contraste (1,1 o 2,65) y el movimiento de cámara (arm90 de 0 o 2). La traslación adicional y el cambio de color del dedo vecino se activan en seis manos por bloque. Ambos dependen de las columnas de asignación, por lo que sus efectos pueden estar correlacionados con otros factores. El vecino también puede cambiar en los controles. No hay reflejos especulares intensos en este banco.

| Dificultad | Todas las manos de prueba | Entre 7,5 y 8,5 s |
|---|---:|---:|
| Guante del operador | 32/64 | 23/48 |
| Cambio de color del vecino | 48/64 | 35/48 |
| Traslación adicional | 48/64 | 34/48 |
| Guante y vecino | 25/64 | 16/48 |
| Guante, vecino y traslación | 21/64 | 12/48 |
| Tres dedos en la escena | 21/64 | 12/48 |

En la banda, las posiciones 0, 1 y 2 del dedo objetivo aparecen en 26, 18 y 4 manos. La última posición tiene pocos ejemplos para estimar por sí sola una tasa de aciertos.

## Sensibilidad al criterio de final

Se guardan los cruces de 60 a 95 % en pasos de 0,5 puntos porcentuales. La siguiente comparación usa las 48 manos de la banda y sus respectivas detenciones. La diferencia media se calcula solo para las curvas que cruzan cada nivel en la ventana.

| Nivel | Cruces en las 48 activas | Cruces ≥8 s | Diferencia media con T90 | Detenciones que cruzan ese nivel |
|---|---:|---:|---:|---:|
| 85 % | 48 | 0 | −1,661 s | 48 |
| 88,5 % | 48 | 0 | −0,584 s | 48 |
| 89 % | 48 | 5 | −0,394 s | 48 |
| 89,5 % | 48 | 14 | −0,192 s | 26 |
| 90 % | 48 | 24 | 0 s | 0 |
| 90,5 % | 48 | 35 | +0,245 s | 0 |
| 91 % | 48 | 45 | +0,487 s | 0 |
| 92,5 % | 46 | 46 | +1,309 s | 0 |
| 95 % | 0 | 0 | Sin cruce | 0 |

Con 88,5 % las 24 manos de la mitad superior pasarían a la categoría anterior a 8 s. Las 48 detenciones llegarían a ese nivel, lo que cambiaría la pregunta y las etiquetas de referencia. Exigir una confirmación al 95 % antes de los 10 s impediría confirmar las 48 activas. Para buscar evidencia posterior al T90 sin redefinirlo, el 90,5 y el 91 % son hipótesis comprobables en todas las curvas de esta banda. Su observabilidad en las imágenes requiere una comprobación adicional.

## Qué borra la compresión

Los tres codificadores reciben los mismos cuadros RGB. Se comprobó la identidad de los 93.771 cuadros RGB obtenidos al decodificar las 192 secuencias sin pérdida de examen y réplica. Las otras dos copias usan H.264 YUV 4:2:0 a CRF 18 y 28. La diferencia incluye submuestreo y transformación de color. En cada una de las 192 parejas de recuperación activa y detenida se registra el primer cuadro con algún píxel BGR distinto. El campo firstFrame cuenta desde la retirada y vale null si la pareja es idéntica hasta el final. El campo tissueFirst señala cuándo diverge la recuperación programada.

| Formato y grupo | Parejas | Idénticas hasta T90 | Hasta T90 + 0,5 s | Hasta el final |
|---|---:|---:|---:|---:|
| RGB sin pérdida, todo el examen y réplica | 64 | 0 | 0 | 0 |
| CRF 18, todo el examen y réplica | 64 | 0 | 0 | 0 |
| CRF 28, todo el examen y réplica | 64 | 20 | 9 | 3 |
| CRF 28, solo 7,5 a 8,5 s | 48 | 15 | 8 | 3 |
| CRF 28, solo 7,5 a <8 s | 24 | 6 | 3 | 1 |
| CRF 28, solo 8 a 8,5 s | 24 | 9 | 5 | 2 |

En ninguna pareja los píxeles divergieron antes de la diferencia programada. En CRF 28, siete de las quince parejas de banda indistinguibles al T90 mostraron una diferencia en el medio segundo posterior. Una más lo hizo antes de transcurrir otro medio segundo. Las tres parejas indistinguibles al final también eran idénticas byte a byte.

| Mano | T90 de la activa | Tope del control |
|---|---:|---:|
| 31038010 | 7,567 s | 89 % |
| 31038014 | 8,200 s | 89,5 % |
| 31038026 | 8,100 s | 89,5 % |

Un lector determinista que solo reciba los bytes del MP4 dará el mismo resultado a ambos miembros de cada pareja idéntica. Si se exigen cero positivos en esos controles, el techo de cobertura entre las activas de la banda es 45/48 con CRF 28 y 141/144 mezclando formatos. El denominador conserva todas las parejas. Distinguir los archivos por alguna diferencia de píxeles tampoco garantiza que se pueda medir el T90.

Se repite una asociación observada en el [banco anterior](../Ciclos474/Banco478.md). En la banda con CRF 28, las parejas idénticas al T90 fueron 14/24 con arm90 de 0 y 1/24 con arm90 de 2. Todas las parejas aún indistinguibles medio segundo después pertenecían al primer grupo. La cuantización de áreas en movimiento es una posible explicación. Para aislar este efecto habría que repetir cada escena variando solo el movimiento. La asociación observada no justifica mover el teléfono al grabar.

## ¿Se conserva la localización del cambio?

La prueba sustainedFrame busca el tercer cuadro consecutivo con al menos 25 píxeles en los que el canal verde difiere en dos o más niveles de ocho bits entre los desenlaces. Admite píxeles distintos en cuadros sucesivos y en cualquier parte de la imagen. Es una prueba descriptiva de amplitud con umbrales exploratorios. Las siguientes cifras cuentan cuántas parejas de la banda satisfacen el criterio hasta cada momento inclusive.

| Formato | Al T90 | +0,5 s | +1 s | Final a 10 s |
|---|---:|---:|---:|---:|
| RGB sin pérdida | 0/48 | 6/48 | 13/48 | 29/48 |
| CRF 18 | 46/48 | 48/48 | 48/48 | 48/48 |
| CRF 28 | 29/48 | 37/48 | 39/48 | 43/48 |

Una diferencia de dos niveles puede aparecer antes con la codificación con pérdida. Esto hace insuficiente el tamaño del cambio por sí solo como prueba de que se recuperó el tejido.

El [análisis espacial](huellaBanco484.py) compara ambas versiones de la escena en el cuadro del T90 programado, medio segundo después y un segundo después. En cada instante toma las coordenadas donde la pareja RGB difiere en el canal verde. En esas mismas coordenadas cuenta cuántos cambios entre los desenlaces codificados tienen el mismo signo que en RGB, cuántos se invierten y cuántos se borran. El acuerdo neto es la diferencia entre aciertos de signo e inversiones, dividida por el número de píxeles RGB distintos. Vale 1 si conserva todos los signos y −1 si los invierte todos. Los cambios que aparecen fuera de esas coordenadas se cuentan aparte. La mediana se calcula por mano para evitar que una imagen de mayor resolución pese más.

| Formato y momento | Mediana del acuerdo neto | Manos con más aciertos que inversiones | Con más inversiones que aciertos | Sin cambios en esas coordenadas |
|---|---:|---:|---:|---:|
| CRF 18 al T90 | 5,3 % | 32/48 | 13/48 | 2/48 |
| CRF 18 a +0,5 s | 17,6 % | 43/48 | 5/48 | 0/48 |
| CRF 18 a +1 s | 26,1 % | 46/48 | 2/48 | 0/48 |
| CRF 28 al T90 | 1,7 % | 25/48 | 6/48 | 16/48 |
| CRF 28 a +0,5 s | 9,0 % | 33/48 | 6/48 | 8/48 |
| CRF 28 a +1 s | 17,0 % | 39/48 | 1/48 | 7/48 |

Las cuentas pueden dejar fuera empates con cambios de ambos signos. Al T90 las parejas RGB difieren en una mediana de 203 píxeles verdes. Un segundo después difieren en 748,5 píxeles. El acuerdo neto aumenta respecto del instante original en 41/48 manos a CRF 18 y en 33/48 a CRF 28. El signo de la diferencia inicial puede incluso estar invertido pese a que el cambio parezca intenso. Esto motiva evaluar la confirmación retrospectiva del T90 usando el segundo posterior, conservando el tiempo del cruce original.

Estos porcentajes miden coincidencia de signos en coordenadas de la misma escena. No representan precisión del lector, probabilidad de recuperación ni fracción anatómica del pulpejo. El análisis requiere conocer ambos desenlaces y el instante de referencia. El lector de una película individual carece de ese acceso. La variación del número de coordenadas refleja el cambio de intensidad y la cuantización de RGB, además de la extensión de la zona afectada.

## Trazabilidad

Se verificó que las semillas de las manos nuevas, identificadores de video y huellas de entradas no coincidan con los bancos de 460, 466, 472 y 478, incluidas las ampliaciones. También se contrastaron los metadatos de 454, la evaluación de 448 y los registros de evaluación y confirmación históricos disponibles. Los controles mantienen las mismas posiciones del objetivo y del vecino. Las etiquetas de cruce, las trayectorias de tejido y las parejas se reservan para evaluación.

La extracción óptica inicial produjo perfiles válidos para las 288 tomas de examen y las 288 de réplica. Esto identifica entradas disponibles para el lector y deja abierta la decisión de si se puede informar un tiempo. En desarrollo hubo 142 de 144 perfiles válidos. La mano 31036001 perdió el seguimiento en la codificación CRF 18 tanto en la recuperación activa como en su detención.

La ampliación independiente con semillas 31039001–31039032 añade 32 manos, 72 activas de banda, 24 activas fuera de ella y 192 controles. En esta ampliación hay una pareja idéntica a CRF 28, la mano 31039012 con una recuperación de 8,700 s y una detención al 89,5 %. Está fuera de la banda y de los cálculos principales de esta página.

Para reproducir la prueba desde Research/Ciclos480 se necesitan los entornos históricos, sus modelos y metadatos y la instalación local de FFmpeg.

```bash
source ./entorno.sh
CAP_RENDER=9 bash simular484.sh render
CAP_CPU=9 CAP_COLOR=2 bash simular484.sh capture
bash simular484.sh profiles
"$P" -B auditar484.py
"$P" -B colisiones484.py
"$P" -B huellaBanco484.py
"$P" -B -m unittest pruebasBanco484
```

La ejecución inicial solapó etapas por partición y anticipó las fotos de réplica con la misma función. La prueba de disyunción de la ampliación se activa cuando están sus 32 metadatos. Para generarlos se puede ejecutar `bash simularExtra484.sh render`. La caché se guarda en build/ciclos480/banco y conviene usar una nueva si se modifica el generador. Las versiones del códec pueden cambiar las huellas y el número de coincidencias. Estos experimentos proceden de simulaciones y requieren contraste con videos reales.
