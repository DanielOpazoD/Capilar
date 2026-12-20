# Reto independiente de óptica y movimiento

Prueba de estrés de la serie 90–94. Se mantiene separada de los bancos de desarrollo, selección y confirmación. Las 48 manos sintéticas tienen semillas de 4 100 001 a 4 100 048. El banco contiene 384 MP4 verticales, a 30 imágenes por segundo, con el mismo preámbulo dentro de cada mano y diez segundos tras comenzar la retirada. Cada mano forma una unidad de comparación. Sus ocho películas comparten escena, huella de compresión, temporalidad inicial, operador, textura, ruido y cámara. El algoritmo de captura solo recibe el MP4.

## Diseño

| Posición `index82` | Fenómeno | Intervención `arm90` |
|---|---|---|
| 0, 1 | Cruce, detención | limpio |
| 2, 3 | Cruce, detención | luz |
| 4, 5 | Cruce, detención | movimiento |
| 6, 7 | Cruce, detención | ambos |

En cada pareja, la película par alcanza el 90 % y la impar se detiene antes. El T90 y la distribución espacial latente de las zonas son idénticos en las cuatro películas positivas de una mano. Las cuatro detenciones reutilizan una única trayectoria alternativa, suave o abrupta. Se conservan las reglas físicas de `peliculas82.py`, `banco72.py` y sus dependencias. La duración del contacto y el estado del operador no dependen de la clase. Cada MP4 tiene una clave opaca con un espacio de nombres exclusivo. `paired82` identifica la película del otro desenlace bajo las mismas perturbaciones y `clean82` la del mismo desenlace en la condición limpia.

Se distribuyen 12 manos en cada banda de T90, de 1,30 a menos de 4 s, de 4 a menos de 6 s, de 6 a menos de 8 s y de 8 a 9,50 s, incluyendo los dos extremos del rango total. Hay dos familias de cámara y dos niveles de contraste, con tres manos por combinación de banda, cámara y nivel. Dentro del nivel aumentado, los tres multiplicadores tisulares están asociados a los tercios crecientes de cada banda. Se deben interpretar comparaciones emparejadas, evitando atribuir las diferencias entre esos tercios a una sola causa.

## Intervención física programada

Se anulan el movimiento global preexistente, el giro del tejido inducido por el simulador anterior, el barrido especular anterior, las sombras móviles adicionales, el parpadeo de luz, los cambios de balance y la exposición automática. Quedan la acción del operador, la oclusión, la deformación tisular de contacto y su relajación, la textura, el pulso, la respuesta tonal y el ruido habituales del simulador. La condición limpia representa la ausencia de las dos perturbaciones experimentales.

- **Luz móvil.** Foco elíptico cálido en RGB lineal sobre la capa del pulpejo después de deformarlo y antes de superponer al operador, filtrar, mover la cámara y aplicar la respuesta del sensor. El centro recorre dos oscilaciones oblicuas de frecuencias diferentes. La potencia oscila y aumenta progresivamente desde un inicio elegido entre 0,50 y 0,93 s tras la retirada. El periodo principal se elige entre 1,65 y 4,65 s.
- **Movimiento de cámara.** Transformación afín de la imagen completa. Combina traslación, rotación y cambio de escala con una entrada gradual desde 0,04 a 0,35 s. Las amplitudes nominales varían entre 2,4 y 5,2 píxeles por 90 píxeles de ancho, 2,5 y 6,5 grados y 1,5 y 4,3 % de escala. El periodo principal varía entre 1,8 y 4,8 s.
- **Ambos.** La misma trayectoria de cámara actúa sobre la escena ya iluminada. `schedule(seed)` solo recibe la semilla de la mano y no tiene acceso al desenlace ni al tiempo objetivo. La potencia programada y los desplazamientos se mantienen iguales entre clases. Las diferencias de tono, compresión y saturación pueden modificar su apariencia tras la codificación.

## Auditoría sin evaluar predicciones

La auditoría reconstruye los campos latentes de 13 zonas a 30 Hz. Comprueba que el cruce positivo cae dentro de un fotograma del objetivo, que el déficit de todo control permanece por encima de 0,10 y que modificar la luz o la cámara deja idénticos los campos de cada clase. Verifica las huellas de los MP4, el número de cuadros, su formato y la correspondencia entre carpetas, índices y archivos de captura. En los NPZ solo consulta los nombres de las entradas y el digest del vídeo. Las predicciones y los perfiles quedan sin interpretar.

Se decodifica cada MP4 completo y se hacen 192 contrastes por eje. La perfusión compara 0–1, 2–3, 4–5 y 6–7. La luz compara 0–2, 1–3, 4–6 y 5–7. La cámara compara 0–4, 1–5, 2–6 y 3–7. Se exige igualdad exacta de las imágenes hasta el primer instante en que cada diferencia está permitida. Para la luz y el movimiento se exige además que las imágenes lleguen a cambiar. Las comparaciones de perfusión que permanezcan indistinguibles tras la codificación se informan aparte.

Se toman diez fotogramas de mayor intensidad del foco y diez de mayor desplazamiento del centro, elegidos por las trayectorias programadas. Se mide el cambio medio de brillo en la región prevista del foco y el cociente entre el error de imagen tras aplicar la transformación conocida y el error sin alinear. Un cociente inferior a uno indica que la geometría aplicada explica parte del cambio de imagen. Estos controles comprueban el simulador. No evalúan el desempeño ni la seguridad de un lector.

## Reproducción

Desde `Research/Ciclos90/reto`, en la instalación local con las dependencias científicas de Capilar, los pesos históricos y FFmpeg disponible en PATH.

```sh
. ./entorno.sh
P=../../../build/r63/verificar/.venv/bin/python
"$P" -B estres90.py --workers 4
"$P" -B estres90.py --workers 4 --audit
```

La primera orden de Python crea el banco y lo audita. La segunda solo repite la auditoría. No se debe usar la optimización `-O`. Los archivos se escriben en `build/ciclos90/estres`. Cada mano queda en `reto/<seed>.json`, los MP4 en `reto/clips`, las capturas en `raw/<key>.npz`, el índice reunido en `reto.json` y las comprobaciones físicas en `intervencion.json`. El archivo `ready.json` se publica al final. El grupo para lectura posterior es `{"reto": range(4100001, 4100049)}` con la raíz de este reto. Hasta congelar el lector final se omite la evaluación.

Los umbrales de aceptación del lector se fijan por separado. Estos vídeos proceden de la misma familia de simuladores físicos históricos y no aportan validación clínica externa.

## Auditoría de la intervención en el reto sellado

El manifiesto contiene 48 manos, 24 con guante. Se verificaron 384 códigos y contenidos distintos. En los 192 contrastes de cada eje no apareció ninguna diferencia en los prefijos protegidos. Todas las detenciones llegaron a diferir de su recuperación emparejada en los MP4.

| Condición de comparación | Aumento medio de intensidad en el foco (0–255) | Cociente mediano de error después de alinear |
|---|---:|---:|
| Cruce, sin la otra intervención | 37,89 | 0,206 |
| Detención, sin la otra intervención | 37,51 | 0,205 |
| Cruce, con la otra intervención | 37,26 | 0,202 |
| Detención, con la otra intervención | 36,86 | 0,202 |

La segunda columna compara con y sin luz manteniendo fija la cámara de cada pareja. La tercera compara con y sin movimiento manteniendo fija la luz de cada pareja. El cambio en el foco fue positivo en los 192 contrastes y la alineación geométrica redujo el error en los 192 contrastes correspondientes. El análisis se hizo directamente en los vídeos sin consultar las respuestas del lector.

## Banco adicional para entrenamiento

`simetrico90.py` produce 96 manos adicionales de las semillas 4 200 001 a 4 200 096, con ocho películas por mano y 768 vídeos en total. Requiere el sello del reto original y verifica su integridad antes y después de ejecutar. Las capturas de entrenamiento se escriben exclusivamente en `build/ciclos90/simetrico`. No se usan los perfiles ni las emisiones del reto. Se comprueba que no coincidan claves, contenidos de MP4 ni semillas entre ambos conjuntos.

```sh
. ./entorno.sh
P=../../../build/r63/verificar/.venv/bin/python
"$P" -B simetrico90.py --workers 3
```

La distribución está deliberadamente emparejada con la prueba de estrés. Se duplican las 16 celdas de diseño desde tres a seis manos cada una, con un orden distinto y semillas exclusivas. Se mantienen las mismas cuatro bandas, las reglas de detención, la dependencia entre tercio y contraste dentro del grupo aumentado, la geometría, las distribuciones de luz y movimiento y la codificación. Los programas que aprovechen este entrenamiento afrontarán manos inéditas del mismo simulador. El reto ya no constituirá una familia de intervenciones desconocida para ellos. No cabe interpretar una mejora aquí como transferencia a ópticas nuevas o vídeos clínicos.

Cada `bloques/<seed>.npz` contiene ocho claves y sus curvas. El archivo global `referencia.npz` las ordena por mano y posición. La referencia se genera desde las 13 zonas simuladas, sin estimar el déficit a partir de sus colores. Se usan 38 ventanas cada 0,25 s entre 0,50 y 9,75 s, con interpolación lineal de la curva simulada a 30 Hz.

| Campo | Uso |
|---|---|
| `keys` | Claves de los 768 MP4 en el mismo orden que `reto.json`. |
| `d` | Matriz float32 de 768 × 38 compatible con el objetivo de `latente83.py`. Se alinea al origen del perfil de captura y se deja en cero si falta el perfil. Hay que excluir esas filas del aprendizaje supervisado sobre perfiles. |
| `canonical` | Matriz float32 de 768 × 38 en el reloj verdadero de la simulación para todas las películas, incluidas las que carecen de perfil. La curva es idéntica en cada cuarteto de una misma clase y mano. |

Los metadatos de la simulación, las referencias y los identificadores son exclusivamente para supervisión y evaluación. Para separar entrenamiento y ajuste hay que agrupar los ocho vídeos de cada semilla, evitando que una misma mano aparezca en ambos lados. La comprobación física es la misma que en el reto y el informe de `intervencion.json` mantiene las medidas por mano. La disponibilidad final se indica con `ready.json`.

### Distribuciones observadas

Se puede repetir esta comparación sin cargar modelos ni respuestas mediante `python3 -B distribucion90.py`. El programa comprueba el sello del índice de cada banco y compara una observación por mano.

| Variable por mano | Reto (48) | Desarrollo (96) |
|---|---:|---:|
| T90 medio simulado en el cruce | 5,830 s | 5,831 s |
| Duración media del movimiento de retirada | 0,352 s | 0,350 s |
| Guante | 24/48 | 44/96 |
| Tres dedos visibles en la escena simulada | 16/48 | 31/96 |
| Forma temporal simple, doble y con pausa | 19, 16, 13 | 33, 40, 23 |
| Parada suave | 23/48 | 45/96 |
| Periodo medio del foco | 3,115 s | 3,011 s |
| Potencia nominal media del foco | 0,221 | 0,238 |
| Periodo medio del movimiento de cámara | 3,191 s | 3,265 s |
| Amplitud nominal media de escala | 2,70 % | 2,92 % |

Las bandas temporales, las familias de cámara y los grupos de contraste están equilibrados por diseño. Hay diferencias de muestreo. Por ejemplo, la exposición de factor 1,48 aparece en diez manos de desarrollo y en ninguna del reto. La potencia del foco y la amplitud de escala son algo mayores en desarrollo. La intervención de luz fue visible en los 384 contrastes de desarrollo, y la realineación mejoró los 384 contrastes de cámara. No hubo diferencias anticipadas en ningún prefijo protegido.

### Caso sin información discriminativa

En el banco de desarrollo, una pareja entre 384 resultó indistinguible tras la compresión. Es la condición limpia de la mano 4 200 053, posiciones 0 y 1. En la primera escena el T90 simulado es de 8,821 s y en la segunda el déficit se detiene en 0,11507. La primera diferencia latente se programa en el fotograma 350 contando desde cero. Los 411 fotogramas de ambas películas se decodifican idénticos en BGR. Una segunda verificación independiente con FFmpeg produjo la misma huella SHA-256 sobre el vídeo YUV420p descomprimido.

```sh
for key in 4a8ab425dc08cd4ce3e5a803 8da30b9913206587fffdec41
do
  ffmpeg -nostdin -v error -threads 1 \
    -i "../../../build/ciclos90/simetrico/reto/clips/$key.mp4" \
    -map 0:v:0 -an -pix_fmt yuv420p -f hash -hash sha256 -
done
```

La huella común es `844f8c9bd9dc9b38dbb2c4d4fb7d1b3d8f04b2a6101927bda8fd487bb91f2760`. Las dos huellas de los contenedores MP4 difieren. La auditoría retiene ambas películas y sus referencias originales. Para un lector que solo recibe fotogramas son datos compatibles con dos desenlaces. Conviene conservar esta ambigüedad al entrenar la incertidumbre y evitar exigir una discriminación perfecta en la pérdida de clasificación.
