# Capilar 224 · ¿Vuelve el lector al mismo tejido después del giro?

**Decisión del experimento. Mantener el registro en investigación.** Con textura conservada, el modelo de superficie ubica mejor las anclas que trasladar el conjunto o aplicar una transformación afín. El beneficio se pierde tras una recodificación intensa y el destello reduce la continuidad. El lector no cumple los [criterios prefijados](Protocolo.md). La decisión de T90 sigue intacta.

El ensayo mide una tarea acotada. Se entregan 13 anclas iniciales correctas y se comprueba dónde las sitúa el lector después de transformar la imagen. Todas las manos y las poses son sintéticas. La prueba mide error de localización de material en píxeles, sin convertirlo en error temporal. Quedan fuera la selección autónoma del dedo, la detección de retirada y los falsos positivos de T90.

## Resultado principal

En giro con deformación y deriva de cámara, 511 de 512 posiciones temporales recibieron estimación sin recodificación adicional. El error medio fue **0,283 px** frente a 1,035 px con traslación y 0,380 px con transformación afín. Se comparan las tres geometrías sobre idénticos puntos admitidos. Diferencias emparejadas del modelo elástico, con intervalo percentil del 95 % por 10.000 remuestreos de manos completas dentro de cada campaña.

| Codificación | Elástico menos traslación, px | Elástico menos afín, px |
|---|---:|---:|
| Base | −0,752 [−0,831 a −0,677] | −0,097 [−0,106 a −0,088] |
| H.264 adicional | −0,028 [−0,100 a +0,051] | −0,002 [−0,024 a +0,019] |

**El deterioro persiste incluso al comparar las mismas imágenes aceptadas.** En las 321 poses con deriva aceptadas en ambas versiones, el error pasó de 0,293 a 1,390 px y los errores de al menos 1 px de 2 a 231. Con solo luz móvil sobre tejido quieto, el error alcanzó 1 px en 52 de 178 pares recodificados y en ninguno de esos pares base. Este análisis descriptivo posterior al cierre ayuda a separar el efecto de la recodificación del cambio de muestra por abstención.

## Detalle por condición

Cada fila representa 64 manos por ocho poses, con la misma imagen de partida en condiciones distintas. La base ya procede de un MP4 sintético. La segunda versión añade H.264 CRF 30, submuestreo 4:2:0 sobre un recorte pequeño y una imagen clave al inicio de cada condición. Es una prueba de estrés. Falta medir su semejanza con cámaras reales.

* **Cobertura** es el porcentaje de 512 poses con localización. **<1 px** cuenta las poses con error medio inferior a un píxel sobre las 512 previstas, incluidas las abstenciones en el denominador. **≥1** cuenta los errores entre las aceptadas. **8/8** cuenta manos seguidas sin interrupción entre 64.
* **T, A, C, E** muestran el error medio de traslación, afín, curvatura y superficie elástica. **P95** resume la cola del error medio elástico por pose. **Centro** y **Peor** promedian el error central y el máximo por pose del elástico. **Paso 8** promedia el error elástico entre las admisiones del último paso, cuando la geometría vuelve al origen salvo en deriva. Todas estas medidas están en píxeles y se calculan entre las admisiones. **Croma** cuenta admisiones tras fallar el canal principal.

### Base

| Condición | Admitidas | Cobertura | <1 px | ≥1 | 8/8 | Croma | T | A | C | E | P95 | Centro | Peor | Paso 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Traslación | 512 | 100,0 % | 512 | 0 | 64 | 0 | 0,026 | 0,031 | 0,035 | 0,038 | 0,092 | 0,039 | 0,060 | 0,000 |
| Giro | 509 | 99,4 % | 509 | 0 | 62 | 3 | 0,994 | 0,420 | 0,228 | 0,231 | 0,500 | 0,203 | 0,449 | 0,000 |
| Deformación | 511 | 99,8 % | 508 | 3 | 63 | 2 | 1,028 | 0,376 | 0,324 | 0,279 | 0,542 | 0,129 | 0,537 | 0,000 |
| Deriva | 511 | 99,8 % | 509 | 2 | 63 | 3 | 1,035 | 0,380 | 0,328 | 0,283 | 0,547 | 0,139 | 0,542 | 0,042 |
| Destello | 410 | 80,1 % | 385 | 25 | 18 | 135 | 1,054 | 0,517 | 0,456 | 0,443 | 1,089 | 0,325 | 0,839 | 0,035 |
| Foco y sombra | 442 | 86,3 % | 413 | 29 | 35 | 187 | 1,095 | 0,550 | 0,488 | 0,479 | 1,050 | 0,349 | 0,917 | 0,143 |
| Solo luz | 483 | 94,3 % | 483 | 0 | 42 | 175 | 0,032 | 0,067 | 0,085 | 0,095 | 0,247 | 0,104 | 0,165 | 0,035 |

### Con recodificación

| Condición | Admitidas | Cobertura | <1 px | ≥1 | 8/8 | Croma | T | A | C | E | P95 | Centro | Peor | Paso 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Traslación | 501 | 97,9 % | 432 | 69 | 58 | 0 | 0,506 | 0,601 | 0,621 | 0,636 | 1,538 | 0,607 | 1,029 | 0,781 |
| Giro | 424 | 82,8 % | 170 | 254 | 33 | 14 | 1,443 | 1,286 | 1,235 | 1,239 | 2,337 | 1,208 | 1,986 | 0,931 |
| Deformación | 292 | 57,0 % | 80 | 212 | 12 | 14 | 1,465 | 1,441 | 1,449 | 1,453 | 2,759 | 1,377 | 2,354 | 1,021 |
| Deriva | 321 | 62,7 % | 90 | 231 | 19 | 27 | 1,417 | 1,392 | 1,387 | 1,390 | 2,490 | 1,287 | 2,288 | 1,079 |
| Destello | 67 | 13,1 % | 21 | 46 | 0 | 7 | 1,351 | 1,563 | 1,569 | 1,583 | 3,050 | 1,418 | 2,494 | 0,850 |
| Foco y sombra | 13 | 2,5 % | 2 | 11 | 0 | 6 | 1,938 | 2,159 | 2,149 | 2,146 | 3,805 | 1,990 | 3,238 | 1,435 |
| Solo luz | 179 | 35,0 % | 127 | 52 | 2 | 63 | 0,309 | 0,718 | 0,744 | 0,762 | 1,697 | 0,732 | 1,308 | 0,972 |

### Controles negativos

| Condición | Base, falsas localizaciones | Recodificada, falsas localizaciones |
|---|---:|---:|
| Oclusión opaca completa | 0/512 | 0/512 |
| Superficie lisa | 0/512 | 0/512 |
| Rampa de iluminación y ruido independiente | 0/512 | 0/512 |

En el piloto de 12 manos, la recodificación del ruido generó correspondencias espurias en **96/96** poses. Exigir suficiente energía de textura inicial redujo esa cifra a **0/96** sobre las mismas entradas. Se fijaron los programas y los criterios en [Sello.json](Sello.json) antes de evaluar la serie de 64 manos. Los 3.072 controles negativos son observaciones repetidas de esas manos y de patrones sintéticos, con dependencia entre fotogramas.

## Cómo funciona

1. [El generador](escenas224.py) proyecta una textura sobre una superficie convexa de curvatura variable. Cambia la distancia focal, aplica una rotación mediante un vector de Rodrigues, traslada la cámara y añade una deformación local asimétrica. Invierte la proyección para renderizar y comprueba que el error inverso máximo en las anclas sea inferior a 0,20 px. Conserva la posición material conocida para puntuar. Las imágenes parten de recortes de 96 × 96 del plano canónico de 144 × 256.
2. [El lector](superficie224.py) recibe solo la imagen inicial, las anclas y el fotograma actual. Registra directamente al inicio. Busca correspondencias bidireccionales con Lucas–Kanade piramidal, compara parches, exige soporte central y distribución espacial y descarta movimientos incoherentes. Prueba primero una combinación de rojo y azul filtrada a escala local y después su diferencia. Evita depender directamente del verde.
3. Compara traslación, afín, afín con profundidad cuadrática y una extensión con relajación radial. La aproximación 2,5D modela el desplazamiento local que induciría el relieve al girar. Una sola vista carece de escala de profundidad absoluta. El ajuste regularizado reduce el peso de correspondencias discordantes. Todos los modelos comparten admisiones filtradas por la coherencia del ajuste elástico. La comparación aísla el cambio de geometría bajo esa selección y no compara cuatro sistemas de admisión independientes.
4. [El evaluador](evaluar224.py) coteja las posiciones devueltas con la verdad del generador. El [registro por pose](Prueba.json) conserva rechazos, rutas, errores y huellas de las entradas. [Resultados.json](Resultados.json) incluye el piloto, los dos brazos de evaluación, los errores por ruta y el análisis de pares recodificados.

## Qué conviene probar después

La continuidad limita el uso en secuencias. Con destello base, 410 de 512 poses admitidas representan solo 18 de 64 manos con los ocho pasos completos. Con recodificación y destello ninguna mano se siguió de principio a fin. En 261 de 512 poses faltaron puntos y en otras 117 los parches discreparon. La ruta de croma rescató 135 poses en destello base, con 13 errores de al menos 1 px. En deriva recodificada las 27 recuperadas por esa ruta tuvieron al menos 1 px de error.

La siguiente prueba debería extraer textura a resolución nativa antes de reducir la imagen, estimar si un parche cambia junto con sus vecinos al moverse y exigir confirmación en varias escalas cuando solo queda croma. Comparar en manos nuevas contra superficie rígida y deformable. Mantener aparte oclusión parcial, intercambio con un dedo vecino, textura repetitiva y duplicación de fotogramas. El generador actual deforma todo el recorte y no desafía al lector con un segundo objeto móvil independiente. Antes de integrar falta contrastar trayectorias sobre videos reales anotados y comprobar el efecto sobre el T90.

## Reproducción

Desde esta carpeta, con Python 3.12 y NumPy, se puede repetir la auditoría numérica completa sin disponer de los MP4. Las pruebas mecánicas también requieren OpenCV y FFmpeg con libx264.

```sh
python3 -B auditar224.py
python3 -B pruebas224.py -v
```

La ejecución original usó Python 3.12.16, NumPy 2.5.5, OpenCV 5.1.0 y FFmpeg 9.1. La auditoría comprueba huellas de programas, disyunción entre piloto y evaluación, denominadores y concordancia con el resumen guardado. El mensaje «Cumple criterios False» indica que el candidato quedó descartado.

Para regenerar a partir de imágenes se necesitan los bancos de desarrollo de las campañas 149, 161 y 167. En una copia separada con la misma estructura, conservar los programas, el protocolo, el sello y el piloto. Empezar sin el archivo de prueba en esa copia y ejecutar `python3 -B evaluar224.py prueba`. El evaluador impide sobrescribir la prueba cerrada. Los resultados dependen del decodificador y deben comprobarse las huellas antes de comparar. La reserva 2.1.5 permanece fuera de este experimento.
