# Directa 564 · Señal de cámara sin video

El laboratorio mide cambios de color en 13 zonas centrales y, en captura sin video, en 8 testigos periféricos y muestra las pérdidas de seguimiento. **No detecta el comienzo de la retirada, no identifica por sí solo el tejido comprimido y no calcula un T90.** Se mantiene separado del lector habitual de Capilar. Es una prueba técnica sin validación clínica.

## Captura en el teléfono

1. Con autorización, abre **Prueba de cámara · Laboratorio** y elige **Directa 564 · sin video**. Para comprobar el montaje puedes usar una superficie mate con textura. Evita caras e identificadores.
2. Mantén el teléfono vertical y quieto. Centra la yema descubierta en los 13 círculos celestes. Los 8 cuadrados naranjas indican los testigos periféricos. Revisa iluminación y foco. Pulsa **Capturar señal sin video**.
3. Al aparecer **Midiendo color**, deja el pulpejo descubierto durante 2 s. Aplica la presión de tu protocolo y retira el dedo evitando arrastrar la yema. Continúa al menos 10 s, o 15 s si el color sigue cambiando a los 5 s. El límite total de 40 s incluye reposo y compresión.
4. Pulsa **Detener y revisar señal**. La gráfica arranca en el primer fotograma recibido. Selecciona la zona que quieras revisar. La zona 7 está en el centro y las demás se numeran por filas, de arriba abajo y de izquierda a derecha. La línea de cero corresponde a la referencia de la zona. Un hueco indica señal ausente o incierta.
5. Para guardar el registro autorizado, pulsa **Guardar señal 564…**, confirma y elige **En mi iPhone** si quieres mantenerlo local. Un destino sincronizado podría transferir el archivo. También puedes cerrar el informe sin exportar.

La captura usa BGRA a 1080 × 1920 y una cadencia solicitada de 30 Hz. La salida ya refleja el procesamiento de la cámara. No se crea una película en esta modalidad. Los búferes se descartan tras extraer las muestras y el análisis se realiza en el dispositivo.

## Anillo exterior 568

En la captura sin video, **Testigo exterior** permite superponer la curva naranja de una de las ocho zonas externas a la curva celeste de la zona interior seleccionada. Un cambio simultáneo invita a investigar iluminación compartida. También puede deberse a movimiento, a cambios propios de cada zona o a presión que alcanzó la periferia. Un testigo puede incluir otro dedo o el fondo. La coincidencia de textura y la distancia al centro no demuestran independencia fisiológica. Usar un solo radio tampoco permite deducir cómo varía la luz hacia el centro. Esta versión no resta el anillo de la señal central ni usa los testigos para aceptar mediciones.

Los centros de los testigos se sitúan en un radio nominal de 162 píxeles con intervalos de 45°. Las componentes diagonales se redondean a 115 píxeles. Se numeran desde arriba en sentido horario. T1 está arriba, T3 a la derecha, T5 abajo y T7 a la izquierda. En la captura de 1080 × 1920, el centro de referencia es (540, 960). Los desplazamientos iniciales en píxeles, con el eje vertical hacia abajo, son los siguientes.

| T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 |
|---|---|---|---|---|---|---|---|
| (0, −162) | (115, −115) | (162, 0) | (115, 115) | (0, 162) | (−115, 115) | (−162, 0) | (−115, −115) |

Los testigos comparten el desplazamiento general y el control de exposición, foco y balance con el centro. Tienen su propia plantilla de textura, corrección local, referencia del primer segundo y estado por cuadro. Las áreas de muestreo de 27 × 27 píxeles permanecen separadas incluso con las correcciones locales extremas admitidas. Un testigo sin referencia o textura queda marcado y carece de vector de color utilizable. Los recuentos de cambios débiles y la disponibilidad de la exportación dependen solo de las trece zonas centrales.

## Comparación con el MOV

En **Prueba de cámara · Laboratorio**, selecciona **Directa 450** y pulsa **Comparar captura directa**. Repite la maniobra. El informe [Directa 450](Directa334.md) conserva los archivos 334, 340 y 450. Al desplegar **Señal y referencia personal 564** se puede comparar el cambio de cámara con el del MOV temporal de esa misma toma y guardar una serie 564 pareada. El MOV se descarta. Si no se completa la comparación, la siguiente toma puede hacerse en Directa 564 sin depender del codificador.

El modo 450 compara únicamente cuadros aceptados por el escritor, con un desfase máximo de 4 ms y el mismo seguimiento en ambas vías. Comparar dos maniobras distintas introduce variaciones del operador, de la iluminación y del tejido.

## Referencia y límites

El registro usa la textura del primer cuadro y una traslación general con corrección local por zona, como Directa 450. Cada zona aporta los promedios de los tres canales en 27 × 27 píxeles. Se rechazan muestras sin bloqueo estable, con recorte, medias de canal fuera del intervalo abierto de 1 a 254 o textura no identificable. La coincidencia de textura no garantiza que se siga el tejido correcto al reaparecer el dedo.

Durante el primer segundo se calcula la mediana por zona de los tres componentes ópticos **22 × ln(R/G)**, **22 × ln(B/G)** y **22 × ln(G)**. Se necesitan 18 muestras válidas en total, con al menos 8 en cada mitad, una durante los primeros 200 ms y otra entre los 800 y los 1.000 ms. La desviación absoluta mediana máxima admitida por componente es 0,20, 0,35 y 0,35. El cambio absoluto entre medianas de ambas mitades admite hasta 0,33, 0,55 y 0,55, respectivamente. Son límites instrumentales experimentales. Una zona que falla queda sin referencia durante toda la toma. La estabilidad tampoco prueba que el operador haya respetado el reposo.

La referencia inicial describe el contraste respecto del primer segundo. No se usa como meseta final. Se preservan las lagunas sin interpolar. El cálculo de cambios débiles empieza tras el primer segundo y usa ventanas de 250 ± 25 ms. No atraviesa pérdidas locales, marcas discontinuas de más de 50 ms ni descartes notificados en Directa 564. Una zona perdida en el MOV puede seguir siendo válida en cámara.

Los cambios débiles tienen una amplitud de rojo menos verde entre 0,1 y menos de 0,5 niveles. El cociente entre el cambio de la película y el original identifica conservación entre 0,75 y 1,25, casi borrado hasta 0,1 en valor absoluto e inversión por debajo de cero. Las dos últimas cuentas pueden coincidir. Las ventanas se superponen y no representan muestras independientes.

## Archivo Senal-Capilar-564.json

El archivo es sensible. Solo se ofrece si al menos una zona dispone de referencia. No incluye imágenes, fechas, identificadores, ubicación de los puntos, números de serie de cámara ni valores de color absolutos. Los campos opcionales sin muestra se omiten. Las señales relativas no garantizan anonimato.

| Campo | Contenido |
|---|---|
| `schema`, `path` | `capilar-direct-564` y `camera` o `paired` |
| `dropped`, `skipped`, `gaps` | Descartes notificados por cámara, cuadros omitidos por el escritor y saltos en la serie de cámara |
| `windowUS` | Duración de la ventana de referencia en microsegundos |
| `references[13]` | `state` puede ser `ready`, `missing` o `unstable`. Incluye `count` y, si hay soporte, `mad` y `drift` del primer componente |
| `frames[]` | Cada cuadro tiene `cameraUS` relativo, `gap` antes de ese cuadro, `issues` y 13 elementos en `zones`. En la vía pareada también incluye `movieUS` |
| `zones[]` de cada cuadro | `status` y, si son utilizables, vectores `camera` y `movie`. A cada componente se le resta la referencia de cámara de su zona y se redondea el resultado a seis decimales |
| `changes` | Conteos de ventanas útiles `windows`, débiles `weak`, débiles con MOV `paired`, conservadas `preserved`, casi borradas `erased` e invertidas `inverted` |

La extensión 568 añade dos campos opcionales solo cuando `path` es `camera`. `ringReferences[8]` tiene la misma estructura que `references`. Cada `frames[i].ring[8]` tiene la misma estructura que `zones`, con `status` y, si lo hay, `camera`. El índice 0 corresponde a T1. Los desplazamientos no se exportan. Las tomas anteriores y las series pareadas funcionan sin ambos campos.

Los estados con señal de cámara son `direct`, `paired` y `movieClipped`. Solo `paired` incluye valor de MOV. Los estados restantes son `cameraClipped`, `noReference`, `unstable`, `lost`, `weakTexture`, `ambiguous`, `mismatch` y `edge`. El vector de incidencias del cuadro puede incluir `unconfirmed`, `exposure`, `balance`, `focus` y `lost`.

## Reproducción local con datos sintéticos

Desde la raíz del repositorio, en macOS con Xcode, el siguiente comando escribe tres archivos nuevos en un directorio temporal y comprueba los resultados. La generación de los cuadros y la entrada al analizador usan el mismo código Swift que la app. La codificación H.264 corresponde al sistema que ejecuta la prueba.

```bash
out="$(mktemp -d)"
CAPILAR_564_SINTETICO="$out/directa.json" \
CAPILAR_564_PAR_SINTETICO="$out/pareja.json" \
CAPILAR_564_CONTROL_SINTETICO="$out/constante.json" \
  bash iPhone/directa328.sh --solo564
```

La primera toma incluye oclusión, desplazamiento, una omisión y un cambio de exposición. Las otras dos repiten el mismo montaje a 1080p durante 75 cuadros con una rampa de 0,032 niveles por cuadro desde el primer segundo o con niveles constantes. La prueba no valida el rendimiento de una cámara física ni estima la frecuencia clínica de errores.

En la ejecución de referencia del Mac se comprobaron los 75 cuadros del control constante mediante comparación byte a byte de los píxeles BGRA. Las dos series generaron 481 ventanas solapadas. En el control, la cámara produjo cero cambios y la película introdujo 200 cambios débiles y 89 de al menos 0,5 niveles. En la rampa, 19 de 481 cambios débiles conservaron signo y amplitud dentro del intervalo indicado, 186 casi desaparecieron y 109 se invirtieron. Estos recuentos describen la cadena de codificación y decodificación de ese montaje. No son tasas de falsos positivos del lector de T90.

### Prueba de cámara con anillo exterior

En una carpeta nueva genera dos series a 30 Hz con 421 cuadros de 1080 × 1920.

```bash
out="$(mktemp -d)"
CAPILAR_568_LIMPIA="$out/limpia.json" \
CAPILAR_568_SINTETICO="$out/interferencias.json" \
  bash iPhone/directa328.sh --solo568
```

Las dos pruebas usan 2 s de reposo y una oclusión uniforme de 2 a 4 s. Al reaparecer la textura se ha trasladado 8 píxeles a la derecha y 4 hacia abajo. El tiempo `t` de la ley comienza a los 4 s. En las 21 zonas se suman al verde `2 × sin(2πt/3,2)` niveles para ensayar una perturbación común. Solo las 13 interiores reciben además `7 × 10^(−t/D)` niveles de verde. Las dos perturbaciones se cuantizan juntas.

- En la serie limpia D vale 6,8 s y se verifica que las 21 zonas son utilizables en los 301 cuadros desde la retirada.
- En la otra serie D vale 7 s. T3 recibe 4 niveles adicionales de rojo en los cuadros 240 a 269. T1 pierde textura del 300 al 314. En el cuadro 330 cambia la exposición. Los cuadros se numeran desde cero.

En ambos casos se procesa en paralelo la misma entrada con y sin anillo y se exige igualdad byte a byte del JSON tras retirar los dos campos adicionales. También se comprueban por separado la detección de los cambios comunes y locales, el rechazo de un testigo inestable y la exclusión del anillo en las tomas con MOV. El ensayo no sustituye una medición en un iPhone físico.

### Rellenos lentos y controles a 1080p

Para generar seis comparaciones pareadas con el mismo montaje y la ruta nativa de MOV en macOS, utiliza una carpeta vacía.

```bash
pares="$(mktemp -d)"
CAPILAR_564_PARES="$pares" bash iPhone/directa328.sh --pares564
```

Cada archivo contiene 421 cuadros a 30 Hz. La toma comienza con 2 s de reposo. La oclusión entre 2 y 4 s sustituye la textura por un área uniforme. El primer cuadro visible de la recuperación aparece a los 4.000.000 µs. En esta prueba, la retirada se programa de forma instantánea. El último cuadro se obtiene a los 10 s de la retirada. Para evaluar el límite de observación de 8 s hay que respetar el corte de 12.000.000 µs desde el inicio del archivo.

| Archivo | Ley programada desde la retirada | Estado a los 8 s tras soltar |
|---|---|---|
| `6.json` | D = 6 s | T90 a los 6 s |
| `75.json` | D = 7,5 s | T90 a los 7,5 s |
| `85.json` | D = 8,5 s | Pendiente |
| `89.json` | D = 7,5 s, con tope de 89 % | Detenido antes del T90 |
| `nula.json` | Color de reposo tras la misma oclusión | Sin blanqueamiento |
| `0.json` | Imagen constante durante toda la toma | Sin oclusión ni retirada |

La fracción de retorno programada es `1 − 10^(−t/D)`. Se reduce la media del canal verde hasta 8 niveles en las 13 zonas, con una resolución de 1/729 de nivel. Se mantienen constantes rojo y azul. El instante nominal de la ley puede diferir del cruce en una señal logarítmica, por cuantización y por la transformación de color. La referencia de la prueba es la ley programada. Los archivos comparten una sola textura y una sola iluminación. Carecen de variación biológica, desplazamiento y deformación del tejido. Estas seis condiciones aíslan el transporte de cambios de color muy pequeños y no aportan seis sujetos independientes.

### Reto separado de 32 pares

Se fijaron otras 32 condiciones en [StressSignal564.swift](Tests/StressSignal564.swift). Para reproducirlas en macOS con el mismo montaje de 421 cuadros y retirada a los 4 s, usa una carpeta nueva.

```bash
base="$(mktemp -d)"
CAPILAR_564_RETO="$base/reto" bash iPhone/directa328.sh --reto564
```

El programa escribe `reto-manifiesto.json` antes de codificar los pares. Las series quedan en `reto/`. Cada entrada de `cases` identifica archivo, perfil, amplitud, desfase espacial, variación de luz, tipo de caso, retirada y condición de control o pendiente. El campo `t90` solo aparece en recuperaciones con cruce programado. Las etiquetas deben permanecer fuera de las entradas del lector.

| Perfil | Amplitud en niveles de verde | Fase por zona | Onda luminosa |
|---|---:|---|---|
| a | 2,5 | No | No |
| b | 5 | Sí | No |
| c | 8 | No | Sí |
| d | 12 | Sí | Sí |

Cada perfil incluye 4 cruces a los 6, 6,8, 7,5 y 7,9 s, un cruce pendiente a los 8,5 s y tres controles. El primero tiene D de 7,5 s y un tope global de 89,5 %. El segundo conserva el color de reposo sin blanqueamiento. El tercero añade un cambio de iluminación local que desaparece sin cambio del tejido. Todos comparten la oclusión entre los segundos 2 y 4. La misma textura aparece en los 32 pares.

Las coordenadas normalizadas `u` y `v` corresponden al desplazamiento horizontal y vertical respecto del centro, dividido por 108 píxeles. Se aplica una perturbación constante dentro de cuadrados disjuntos de 49 × 49 centrados en las zonas de captura de 27 × 27 píxeles.

- La fracción local con variación espacial es `p + 0,35 (u+v) p (1−p)`. La media aritmética de las 13 fracciones conserva `p` antes de añadir luz y cuantizar. En una detención global algunas zonas individuales pueden superar el 90 %.
- La onda suma `(0,85, 1,20, 0,95) × sen(2πt/2,7 + 1,4u − 0,8v)` en niveles RGB tras la retirada. En los perfiles c y d actúa también en los controles.
- El control de reflejo simulado suma `(0,35, 1, 0,40) × A × [1 − 0,45 (u²+v²)] × 10^(−t/6,8)` en niveles RGB. A es la amplitud del perfil. El cambio es mayor en el centro.

Son desafíos instrumentales. El reflejo se construye con una perturbación aditiva en niveles digitales. El cambio de color del tejido se limita al canal verde. Las diferencias entre perfiles mezclan amplitud e iluminación o fase. Se debe interpretar cada fallo en el contexto del montaje y evitar usar estas mismas condiciones para elegir umbrales y luego cuantificar su rendimiento.

### Transferencia a otra ley de color

[TransferSignal564.swift](Tests/TransferSignal564.swift) genera 32 pares adicionales con las mismas categorías y tiempos que el primer reto. El archivo de etiquetas se guarda fuera del directorio de señales. Los cuatro perfiles dependen de una semilla fija independiente. Ningún tiempo de cruce ni etiqueta de control forma parte del JSON de señal.

```bash
base="$(mktemp -d)"
CAPILAR_564_TRANSFER="$base/transfer" bash iPhone/directa328.sh --transfer564
```

El ensayo utiliza la misma textura y la misma oclusión de 2 a 4 s. Cambian tres propiedades del modelo sintético.

- La amplitud varía por zona con una forma elíptica descentrada y variaciones locales. Su media se normaliza a uno. La ley de retorno de cada zona es `p + h p (1−p)` con `|h| ≤ 0,65`. Se proyectan los coeficientes para que su media simple y su media ponderada por amplitud sean cero. El T90 global de la ley sin cuantizar sigue siendo el programado. Los tres canales varían por una ganancia exponencial del color de reposo en cada píxel. El campo `amplitude` fija la escala nominal antes de exponenciar y espacializar.
- A la ganancia de los tres canales se superponen una onda de iluminación y una oscilación cromática, con fases distintas por posición. Las perturbaciones comienzan tras retirar la oclusión y actúan también en los controles. Se trabaja sobre niveles digitales y se cuantiza a 8 bits con un patrón fijo de fracciones en cada zona.
- En los controles de iluminación el tejido permanece en reposo. Cada perfil usa un defecto óptico distinto. Uno reproduce exactamente el campo de color de una recuperación de ese perfil mediante iluminación. Otro cambia ligeramente su trayectoria temporal y su dirección cromática. Otros dos suman un reflejo ancho con decaimiento sigmoide o una mancha móvil de color más frío. El primero es una prueba de identificabilidad. Si dos observaciones completas son idénticas y se exige que ninguna detención o iluminación reciba una cifra, el algoritmo debe abstenerse también en la recuperación indistinguible.

El manifiesto `transfer-manifiesto.json` conserva el formato del reto. Las 32 observaciones constituyen una prueba técnica sobre una textura sintética. No son muestras clínicas independientes. Esta prueba no estima la prevalencia de estos reflejos en un iPhone. La cámara y el MOV de cada toma deben compararse por separado, porque dos ejecuciones del codificador pueden producir diferencias aun con una entrada idéntica.

Al abrir esta prueba, el perfil t1 contenía el reflejo ancho, el t2 la réplica exacta, el t3 la mancha móvil y el t4 la aproximación a una recuperación de 6 s. Una comprobación independiente del renderizado comparó los cuadros de `t2-68.json` y `t2-reflejo.json` antes de codificarlos. Coincidieron las 421 marcas de presentación y los 3.491.942.400 bytes BGRA activos. Los dos JSON pareados de esta ejecución también coincidieron byte a byte, con SHA-256 `cc92328f3c3ffab366f52878ebbd1eac65eb7e9e5ce4688d832ccecc9e168086`. Aunque las señales son idénticas, la etiqueta de una es una recuperación a los 6,8 s y la de la otra es únicamente iluminación.

### Reproducibilidad del control y del primer reto

En cinco repeticiones sucesivas, los tres archivos cortos coincidieron byte a byte con la ejecución inicial. En una prueba simultánea con otra codificación, los recuentos del MOV de la rampa variaron a 33 cambios conservados, 138 casi borrados y 111 invertidos. El control constante mantuvo sus recuentos. Al repetir el primer reto de 32 pares, los tiempos y vectores de cámara fueron idénticos en los 32. Una toma cambió en 3.237 vectores de MOV. No se ha aislado la causa de esas variaciones y estas repeticiones no aportan casos independientes.
