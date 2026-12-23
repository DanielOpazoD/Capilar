# Capilar 400 · Examen de los rellenos lentos

## Qué se mantuvo independiente

Se generaron dos series con 24 manos simuladas en cada una. Las semillas van de 30601001 a 30601024 y de 30602001 a 30602024. Se comprobaron semillas, identificadores y huellas SHA-256 frente a las 8.744 observaciones anteriores, desde 370 hasta 394. Ninguna coincidió. El simulador y los lectores anteriores se reutilizan. La prueba mide transferencia a manos nuevas del mismo generador. No estima rendimiento clínico.

Cada mano tiene una duración de recuperación distinta, un grado de detención y una intensidad de contraste. Las dos cinéticas se ensayan con la misma duración y en el mismo tejido. Por cada escena se producen cinco trayectorias.

- Recuperación Hill y recuperación de dos velocidades.
- Las dos detenciones correspondientes, con el mismo comienzo de la curva hasta el tope programado.
- Un control sin evento.

El reloj empieza en la retirada programada. La curva se comprueba antes de pintar los cuadros. El primer déficit de 0,10 o inferior debe ocurrir exactamente en el cuadro programado. Las detenciones mantienen déficits terminales de 0,12, 0,11, 0,105 o 0,101. Al conservar la resolución de 30 cuadros por segundo, hay ejemplos a 7,967, 8,000 y 8,067 s. El tiempo de la mano se usa como referencia en ambas recuperaciones, nunca como etiqueta de duración en los controles. Se conservan 10 s de escena desde la retirada.

| Serie y T90 | Manos | Con guante | Recuperaciones | Detenciones | Sin evento |
|---|---:|---:|---:|---:|---:|
| Examen, 6 a menos de 8 s | 12 | 6 | 96 | 96 | 48 |
| Examen, 8 a 9,4 s | 12 | 6 | 96 | 96 | 48 |
| Réplica, 6 a menos de 8 s | 12 | 6 | 96 | 96 | 48 |
| Réplica, 8 a 9,4 s | 12 | 6 | 96 | 96 | 48 |
| Total | 48 | 24 | 384 | 384 | 192 |

En cada una de las cuatro filas de datos hay tres manos por grado de detención y seis manos por intensidad de contraste. Los tiempos, el tipo de mano y el contraste están asignados entre manos, de modo que varias grabaciones de una sola mano no aportan el mismo nivel de evidencia que sujetos diferentes.

## Cómo se distribuyeron las intervenciones

Se usó un diseño factorial fraccionado. Cada mano aporta cuatro de las ocho combinaciones de iluminación estable o descendente, movimiento propio o desplazamiento añadido, y compresión H.264 a CRF 18 o 28. Cada factor aparece dos veces en cada nivel y cada pareja de factores recorre sus cuatro combinaciones. Se alterna la mitad usada entre manos. En cada serie y a cada lado de 8 s cada combinación de tres factores aparece en seis manos. Las cuatro condiciones de una misma mano conservan las cinco trayectorias, para un total de 20 MP4 por mano y 960 intentos.

Por diseño, si se comparan dos escenas de la misma mano en las que cambia la compresión, también cambia la luz o el desplazamiento. Por ello no se debe atribuir la diferencia dentro de una sola mano exclusivamente al códec. Las comparaciones entre cinéticas o entre recuperación y detención sí se hacen con las demás condiciones fijas. Para contrastar cambios aislados del códec sobre una misma entrada RGB se dispone de las ocho condiciones completas del [banco 390](../Ciclos390/Diseno390.md).

## Verificación de información recuperable

Se calcularon las huellas de los flujos RGB antes y después de las intervenciones ópticas y del archivo final. Las 240 trayectorias originaron 960 entradas diferentes al codificador. Quedaron 954 MP4 distintos. En seis pares, la recuperación y su detención generaron archivos idénticos. Cuatro corresponden a una mano con T90 de 9,33 s y detención al 89,9 %, y dos a otra con T90 de 7,43 s y detención al 88 %. Se retienen las dos filas de cada par. Cualquier lector determinista que reciba solamente uno de esos archivos tiene que dar la misma respuesta en ambos. [Auditoría de huellas](Banco400b.json).

Se compararon directamente los planos Y, U y V de los 384 pares de recuperación y detención sin convertir a RGB. Se comprobó que el número de cuadros y sus marcas temporales fueran coherentes y que los archivos tuvieran las huellas esperadas. En [Pixeles400b.json](Pixeles400b.json), sameThrough8 y sameThroughWindow comparan todos los cuadros desde el inicio de la película hasta incluir 8,00 y 9,90 s tras la retirada programada. sameThroughT90Half incluye el cuadro a 0,50 s del cruce. sameUntilHalf conserva la convención de los primeros 15 cuadros desde el cruce empleada en 390. Los prefijos se extraen de la película ya codificada. Pueden incluir información de cuadros posteriores por el códec, por lo que no son una simulación de una cámara en directo.

La igualdad de todas las muestras impide distinguir esos dos estímulos concretos mediante ese prefijo de imagen. Una diferencia no demuestra que se pueda identificar el T90 en una película aislada. En particular, a 8 s muchas recuperaciones programadas para después todavía no se han separado de sus detenciones.

### Pares con imágenes idénticas desde el inicio hasta cada límite, inclusive

| T90 | CRF | Pares | 8,00 s | T90 + 0,50 s | 9,90 s | Película completa |
|---|---:|---:|---:|---:|---:|---:|
| 6 a menos de 8 s | 18 | 96 | 0 | 0 | 0 | 0 |
| 6 a menos de 8 s | 28 | 96 | 10 | 9 | 2 | 2 |
| 8 a 9,4 s | 18 | 96 | 67 | 0 | 0 | 0 |
| 8 a 9,4 s | 28 | 96 | 72 | 10 | 5 | 5 |
| Total | Ambos | 384 | 149 | 19 | 7 | 7 |

Los 384 pares tienen imágenes idénticas antes de la retirada. Además de los seis pares idénticos en bytes se encontró uno con archivos distintos que producen los mismos píxeles en todos los cuadros. Corresponde a una recuperación doble de 8,37 s y detención al 89,9 %. Los siete pares proceden de tres manos, todos a CRF 28. Para no emitir ningún falso positivo en estas detenciones, un lector que use solo los píxeles decodificados tendría que renunciar al menos a esas siete recuperaciones.

### Límite por pares y momento de aparición de una diferencia

La primera diferencia de píxel ocurre hasta el cuadro del cruce inclusive en 305 pares, en los 0,50 s posteriores en 60, más tarde en 12 y nunca en siete. El máximo compatible con cero falsas alarmas en las detenciones se acota contando solo las recuperaciones que ya cruzaron y cuyos píxeles difieren de su control hasta el plazo. A los 8 s hay 200 cruces, de los cuales solo 190 cumplen ambas condiciones. A los 9,90 s cumplen 377 de 384. Esta cota supone que se podría aprovechar cualquier diferencia, por pequeña que fuera. Por eso puede ser mucho mayor que el rendimiento de un lector frente a una película aislada.

El archivo `Pares400.json` agrupa las respuestas finales por momento de la primera diferencia. El lector conserva su ventana completa. Los resultados agrupados no describen lo que habría respondido al truncar el video. Se considera correcta una cifra con error absoluto inferior a 0,5 s y categoría acertada en el tramo de 6 a menos de 8 s, o la categoría prolongada correcta desde 8 s. Se contabilizan como erróneas las demás respuestas, incluidas las anticipadas y las de categoría ambigua. Las abstenciones, falsas alarmas en detenciones y falsas alarmas en controles sin evento se informan por separado.

## Reproducción en el repositorio

Desde Research/Ciclos396, con los entornos históricos de 390 y el árbol de trabajo de build disponible, ejecutar en una copia nueva. Los videos y las representaciones intermedias quedan en build/ciclos396/banco. No se requiere ningún archivo real. Se usa la caché de [cuadros390](../Ciclos390/cuadros390.py) limitada estrictamente al video en curso.

```bash
source ./entorno.sh
"$P" -Bu pruebas400b.py
bash simular400.sh render
"$P" -Bu pruebas400b.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pixeles400b.py
"$P" -Bu prueba_pares400b.py
CAP_CPU=8 CAP_COLOR=2 bash simular400.sh capture
bash simular400.sh profiles
```

La captura puede iniciarse en paralelo al renderizado porque cada convocatoria espera a que se publique el manifiesto de la mano. La lectura de referencia trabaja en procesos separados de la extracción de color con Metal. El número de procesos de cada grupo admite reducción con CAP_CPU y CAP_COLOR si hay presión de memoria. Los controles sobre diseño y archivos no leen predicciones. La evaluación del lector nuevo es un paso independiente.

La prueba de `prueba_pares400b.py` usa respuestas ficticias. Tras el sello y la ejecución de `evaluar400.py`, correr `"$P" -Bu pares400.py` para vincular las decisiones con los pares físicos y comprobar las salidas de 376, 394 y 400 en las siete parejas indistinguibles.
