# Capilar 594 · Cámara del iPhone sin accesorios

Esta prueba estudia la transferencia a la cadena de captura de la app. Las imágenes son **sintéticas**. Las procesa el código Swift del capturador en macOS. No se usó un iPhone físico para generar el banco.

## Diseño previo a la evaluación

El banco contiene **360 tomas en 32 perfiles**. Cada perfil comparte geometría, textura, movimiento y forma temporal entre sus variantes. Las tomas de una familia están correlacionadas. Hay 90 tomas por combinación de movimiento bajo o alto y luz continua del teléfono encendida o apagada. La luz permanece fija durante cada medición.

| Condición | Tomas | Qué se programó |
|---|---:|---|
| Llegada | 32 | Cruce del 90 % entre 1,05 y 8 s |
| Llegada con oscilación neutra | 32 | Cambio de intensidad en toda la escena |
| Llegada con referencias alteradas | 32 | Tres de los ocho testigos también cambian |
| Detención | 32 | La trayectoria se detiene entre 88,1 y 89,99 % |
| Detención con deriva | 32 | Un cambio de iluminación prolonga la recuperación aparente |
| Sombra, cambio aditivo y giro | 96 | El tejido permanece invariable bajo tres perturbaciones distintas |
| Ráfaga | 32 | Destello de duración y posición variables sobre una reflexión decreciente |
| Reflejo coloreado | 32 | La contribución aditiva cambia con la orientación local y el tiempo |
| Copia | 8 | Una modulación externa reproduce todos los datos de la llegada, byte a byte |
| Pendiente | 32 | Cruce programado entre 8,03 y 9,704 s, fuera de la ventana de medición |

Se cuentan 96 llegadas, 232 controles sin cruce y 32 pendientes. Hay 24 llegadas en cada intervalo de 1,05 a 3 s, 3 a 6 s, 6 a 7,5 s y 7,5 a 8 s. Cada copia comparte la señal observable de una llegada. Emitir una cifra en ambas implica una atribución falsa. Conviene informar esos ocho pares por separado y mantenerlos en los denominadores.

## Qué recibe el lector

[El generador Swift](Banco594.swift) adapta [Banco580](../Ciclos576/Banco580.swift) con semillas diferentes. Compone 421 cuadros BGRA verticales de 1080 × 1920 a 30 Hz por toma. En cada una de las 13 zonas centrales y 8 periféricas calcula la normal de una superficie curva a partir de su posición. Modela un brillo móvil con el ángulo entre esa normal y una dirección especular, la rugosidad y el color de la fuente. Es una aproximación por parche. Los cambios se aplican sobre niveles digitales con cuantización y textura compartida entre variantes. El banco no reproduce todo el procesamiento óptico de un sensor físico.

El avance medio de las 13 zonas cruza el 90 % en el instante programado para cada llegada. El desfase local tiene media cero. El dedo permanece descubierto dos segundos antes de la oclusión de dos segundos. El inicio de la retirada está **anotado externamente** a 4 000 000 µs y coincide con la reaparición en estas escenas. Queda pendiente probar el error del inicio cuando la retirada deja una oclusión parcial. La referencia de T90 es la curva programada, independiente del color que logra recuperar el capturador.

[El puente local](nativo594.py) usa los registros de DirectSignal564 y los controles de integridad de [nativo580](../Ciclos576/nativo580.py). Toma 20 muestras de reposo, de −4,0 a −2,1 s, y 101 desde 0 hasta 10 s a 10 Hz. Conserva los cambios de 22 log(R/G), 22 log(B/G) y 22 log(G) relativos a la referencia de cámara, la textura de las 21 zonas y dos ángulos integrados del giroscopio en grados. No se entregan normales, polarización, iluminación de escena ni tiempo simulado al modelo. Las dos ventanas de 8 y 10 s usan el mismo prefijo. Un hueco de la cola impide la confirmación tardía y deja intactos los primeros ocho segundos. Un fallo de registro previo invalida la toma completa y conserva su fila.

## Reproducción en macOS con Apple Silicon

Desde esta carpeta, con Python 3.12 y NumPy disponibles en el entorno activo, ejecutar

```sh
export PYTHONPATH="$PWD:$PWD/../Ciclos576:$PWD/../Ciclos570:$PWD/../Ciclos564"
bash cuadros594.sh
python3 -B pruebas594n.py
```

La generación crea una carpeta nueva en `../../build/ciclos590/cuadros/camara594` y se detiene si ya existe. Se puede indicar una carpeta vacía como argumento y repetir las pruebas con `CAPILAR_CUADROS594` apuntando a ella. El archivo `senales594.npz` solo contiene los tres tensores de medición. Las anotaciones y diagnósticos quedan aparte, en `plan594.json`. La función `samples()` produce identificador, grupo, caso, verdad, color, textura y posición. Las tres variantes positivas tienen el caso común `llega`. La columna `variante` del plan permite distinguirlas.

## Auditoría de captura anterior a la inferencia

Sobre los **151 560 cuadros** del registro principal, la lectura completa fue posible en **338/360 tomas**. Las 22 abstenciones corresponden a dos perfiles con cámara móvil y sin luz continua integrada. En sus once variantes se repitió el mismo fallo durante el primer segundo, antes de comprimir. La app marcó inestabilidad en zonas centrales y dejó de exportar su referencia. Los ocho testigos conservaron la suya.

| Perfil | T90 de las llegadas | Zonas centrales inestables, índice desde 0 | Deriva máxima por zona |
|---|---:|---|---|
| 59426 | 7,899 s | 4 | 0,346085 |
| 59430 | 7,641 s | 4, 9 y 12 | 0,331004, 0,339381 y 0,341781 |

Los 22 rechazos se conservan en la comparación. Afectan a 6/96 llegadas, 14/232 controles y 2/32 pendientes. La exigencia de las 21 zonas completas limita la cobertura posible en 7,5–8 s a **18/24** en este banco. Hay ocho pares idénticos completos. Una prueba futura podría comparar el consenso de las zonas disponibles con el requisito actual, definiendo antes de la evaluación cuánta superficie y qué sectores del centro deben conservarse.

Pasaron siete pruebas de integridad del diseño, duplicados exactos, alineación de los canales, cierre temporal y rechazo de referencias, huecos o iluminación inestable. Las huellas SHA-256 de esta ejecución identifican el material sintético observado.

| Archivo | SHA-256 |
|---|---|
| camara594/pruebas.json | `6e71c6bd972df9e8f32f692d2e341789835a2ba4f9b58e3da6b478f7fd5dcb7b` |
| plan594.json | `c15fe7072e6ed04f274d773ab8cdc74bb8995785d1c8a58c8f7b696bea19bb47` |
| senales594.npz | `51c4d029a61d544bdaaf2850f22923826db25889d8b7886244c7feb897f5f1c2` |
