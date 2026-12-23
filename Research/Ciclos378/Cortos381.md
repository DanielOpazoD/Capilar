# Ciclo 381 · Cuando el video comienza durante la presión

El lector [cortos381.py](cortos381.py) identifica una **posible retirada del operador** aunque falte el inicio de la maniobra. Devuelve dos marcas del reloj del video, el último cuadro antes del primer movimiento sostenido y el primero que muestra ese cambio. También informa cuánto tiempo se grabó después, la estabilidad de la zona y el apoyo de las redes al final. Nunca rellena el tiempo faltante ni calcula un T90 en este modo.

## Grabación real

El registro de 3,602 s se había rechazado al interpretar el primer cambio como entrada del operador. Al evaluar directamente la evolución de la oclusión, el movimiento candidato aparece entre 1,702 y 1,735 s desde el inicio de la película. La estimación de la transición de oclusión de las redes se sitúa en 1,907 s. El criterio temporal busca el comienzo del movimiento, que puede preceder a que se vea el tejido.

Quedan 1,90 s grabados desde el comienzo candidato. Al muestrear a partir de 0,45 s después de ese punto, solo una de seis observaciones supera el mínimo de visibilidad. El centro estimado se desplaza hasta 7,7 píxeles entre observaciones en una imagen reducida de 48 × 80. El lector informa **seguimiento incierto**. Ninguna marca representa un tiempo de relleno y se desconoce la retirada verdadera por falta de anotación independiente. La hipótesis de que la película empieza durante la presión sigue abierta.

## Método

1. Solo se usan imágenes del recorte con reloj creciente. Se comprueba la continuidad de los cuadros y se respeta el límite de 40 s. La entrada prevista es vertical 9∶16.
2. Se reutilizan las tres redes causales de la ronda 67, en CPU, para identificar 13 zonas y su visibilidad a cuatro muestras por segundo. Se exige un cambio de oclusión a exposición corroborado por dos observaciones a cada lado.
3. Cerca de la transición se busca el comienzo del movimiento al ritmo original muestreado, hasta unos 33 cuadros por segundo. El cambio espacial debe superar la variación previa y avanzar hacia la imagen descubierta. Se descuenta la media por canal del campo para reducir la influencia de cambios uniformes de luz. La verificación es retrospectiva.
4. Se examinan la visibilidad y el desplazamiento de las zonas a partir de 0,45 s después del comienzo. La evidencia auxiliar de final exige tres muestras finales concordantes en todas las redes, tanto a nivel global como local, con déficit estimado inferior al 10 %. La puntuación no es una probabilidad calibrada. Sin reposo observado y sin confirmar la magnitud de blanqueamiento y la identidad del tejido, se mantiene la abstención incluso cuando existe ese apoyo.

## Prueba de segmentos cortos

Se recortaron secuencias ya decodificadas del banco anterior 372. Los tiempos verdaderos solo sirvieron para construir los recortes y puntuar los resultados. Se separaron 200 videos de 30 manos para desarrollo y 220 de otras 110 manos para comparación, con una recuperación y una detención por mano en el segundo grupo. La luz y la duración se rotaron por semilla en las manos del factorial. Esta comparación interna comparte simulador y datos anteriores de desarrollo de la familia Capilar. No es una validación clínica ni forma parte de la prueba principal 382.

Se estudiaron cinco ventanas por video. Los tiempos de los extremos se expresan respecto del comienzo simulado de retirada. El intervalo breve abarca de −1,1 a +2,4 s, el mínimo de −0,7 a +2,4 s y el extendido de −1,1 a +6 s. Los dos controles de movimiento solo incluyen cuadros anteriores, de −3,8 a −0,15 s, o posteriores, de +0,8 a +4,3 s. Se recorta al inicio real del archivo si corresponde. Los cinco recortes de una película están correlacionados. Una simulación que deja de recuperarse sí contiene retirada del operador, por lo que localizarla en esa película es correcto.

### Desarrollo

200 videos de 30 manos. Los aciertos indican una diferencia absoluta de menos de 0,10 s frente a la retirada programada. Se calcula el error absoluto medio donde el localizador propone un inicio.

| Ventana | Inicios propuestos | Aciertos | Error medio | Percentil 95 del error | Seguimiento conservado |
|---|---:|---:|---:|---:|---:|
| Breve | 198/200 | 198 | 0,007 s | 0,033 s | 185 |
| Mínima | 198/200 | 198 | 0,007 s | 0,033 s | 185 |
| Extendida | 198/200 | 198 | 0,007 s | 0,033 s | 154 |

Hubo 0/200 propuestas de retirada falsas en los segmentos previos y 0/200 en los posteriores.

Al ampliar la ventana a seis segundos, los 198 inicios localizados conservaron exactamente el mismo tiempo. Tampoco cambió el conjunto de archivos con inicio detectado.

En la ventana breve se detectó el inicio en 88/90 con guantes y en 110/110 sin guantes.

### Comparación en otras manos

220 videos de 110 manos. Los aciertos indican una diferencia absoluta de menos de 0,10 s frente a la retirada programada. Se calcula el error absoluto medio donde el localizador propone un inicio.

| Ventana | Inicios propuestos | Aciertos | Error medio | Percentil 95 del error | Seguimiento conservado |
|---|---:|---:|---:|---:|---:|
| Breve | 216/220 | 216 | 0,012 s | 0,033 s | 212 |
| Mínima | 214/220 | 214 | 0,012 s | 0,033 s | 206 |
| Extendida | 216/220 | 216 | 0,012 s | 0,033 s | 172 |

Hubo 0/220 propuestas de retirada falsas en los segmentos previos y 0/220 en los posteriores.

Al ampliar la ventana a seis segundos, los 216 inicios localizados conservaron exactamente el mismo tiempo. Tampoco cambió el conjunto de archivos con inicio detectado.

En la ventana breve se detectó el inicio en 118/118 con guantes y en 98/102 sin guantes.

### Evidencia de final en la comparación

| Ventana | T90 simulado dentro del recorte | Apoyos de color | Apoyos sin T90 alcanzado |
|---|---:|---:|---:|
| Breve | 2 | 0 | 0 |
| Mínima | 2 | 0 | 0 |
| Extendida | 7 | 0 | 0 |
| Previa a la retirada | 0 | 0 | 0 |
| Posterior a la retirada | 0 | 0 | 0 |

Para considerar un T90 alcanzado en esta prueba, el recorte debe contener tanto el comienzo de retirada como el cruce. Los apoyos de color miden concordancia entre las redes, que pueden equivocarse juntas. La comprobación auxiliar de color falló en los siete casos con T90 alcanzado de la ventana extendida. No recupera finales y no debe usarse para descartar la recuperación. Los 2.100 recortes quedaron sin cifra T90 por diseño. Así no se puede estimar la especificidad de un lector que sí emita tiempos en segmentos breves. La cobertura descrita en las tablas de inicio es exclusivamente la del localizador de retirada.

### Posición de la retirada y cadencia

En otras 440 ventanas de las mismas 110 manos de comparación, se mantuvo una duración de 3,60 s y se desplazó la retirada de forma pseudoaleatoria entre los segundos 0,50 y 2,50 del video, con semilla 381. Tras redondear al cuadro siguiente el intervalo efectivo fue de 0,50 a 2,47 s. Se analizó cada ventana con la cadencia de origen de 30 cuadros por segundo y con uno de cada dos cuadros, conservando los tiempos originales. La reducción de cuadros no simula el cambio en la exposición de una cámara real.

| Cadencia | Inicios propuestos | Aciertos <0,1 s | Error medio | Percentil 95 |
|---|---:|---:|---:|---:|
| 30 | 216/220 | 216 | 0,012 s | 0,033 s |
| 15 | 215/220 | 215 | 0,028 s | 0,067 s |

En 215 lecturas comunes, 0 cambiaron más de 0,10 s al reducir la cadencia. En este ensayo todas las ventanas contienen una retirada. Sumando ambas pruebas se analizaron 2.540 recortes de 420 películas sintéticas. [Resultados del control](Variacion381.json).

Los controles sin retirada de la prueba inicial tienen bordes temporales fijos y proceden del mismo simulador. El siguiente contraste debe incluir movimientos de cámara y maniobras sin contacto en grabaciones reales, con anotaciones independientes de retirada y de tejido visible.

## Reproducción

Desde Research/Ciclos378 con el repositorio y los MP4 sintéticos de 372 disponibles. Para reproducir además el diagnóstico de una película real local autorizada, añadir --video "$MOV" a la línea de informe. Solo se conservan agregados de esa película.

```bash
source ./entorno.sh
"$P" -Bu evaluar381.py desarrollo
"$P" -Bu evaluar381.py comparacion
"$P" -Bu evaluar381.py informe
"$P" -Bu variar381.py
"$P" -Bu pruebas381.py
```

[Resumen numérico](Resumen381.json) · [Localizador](cortos381.py) · [Evaluación](evaluar381.py) · [Pruebas](pruebas381.py)
