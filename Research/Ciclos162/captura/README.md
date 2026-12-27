# Capilar 162 · Captura pareada del pulpejo

**Pulpejo 162** conserva el color antes y después de guardar la misma toma en H.264. Permite comprobar si cambiar de imagen modifica el seguimiento, la confirmación o el tiempo estimado. El teléfono calcula diferencias técnicas entre cuadros. El T90 lo calcula por separado el lector local de investigación. La lectura habitual de Capilar no se reemplaza.

## Qué se comprobó en Mac

Se simularon cinco grabaciones con 2894 cuadros en total. Cada una pasó por el [capturador Swift](../../../iPhone/App/PairedCapture.swift), un codificador H.264 de Apple y el [importador Python](importar162.py). Los tiempos coincidieron en ambas ramas, sin cuadros omitidos. Se verificó píxel a píxel la conversión al RGB de 8 bits que admite el lector.

| Simulación | Cuadros | Diferencia media RGB en niveles de 8 bits | Lector 160 directo | Lector 160 tras H.264 |
| --- | ---: | ---: | --- | --- |
| Ejemplo | 527 | 0,597 | Sin corroboración | Sin corroboración |
| Destello | 421 | 0,637 | Sin seguimiento suficiente | Sin seguimiento suficiente |
| Lento | 938 | 0,605 | Sin corroboración | Sin corroboración |
| 7300019 completa | 504 | 0,826 | 5,483 s | 5,558 s |
| 7300019 detenida | 504 | 0,826 | Sin cruce confirmado | Sin cruce confirmado |

**La compresión no explica por sí sola el error del ejemplo completo.** El simulador marcaba 6,381 s. El MOV añadió 0,075 s respecto de la rama directa. Ambas subestimaron el tiempo en más de 0,8 s. El ejemplo y su control comparten mano. Se eligió la primera positiva de las [lecturas RGB de Capilar 150](../../Ciclos150/r150/Lecturasrgb0.json) para comprobar el funcionamiento completo de los dos relojes. La selección fue deliberada y no estima cobertura poblacional, precisión clínica ni tasa de falsos positivos.

Los otros tres [videos de prueba](../../../iPhone/Tests/RGB.md) también son sintéticos. Se remuestrearon a 30 Hz y 1080 × 1920 para alimentar la interfaz de cámara. Ya habían pasado por una codificación anterior. La pareja histórica parte de un video RGB de 144 × 256 que pasó por 162 × 288 y luego 1080 × 1920. El reescalado no crea detalle real. Aquí «directo» significa antes de la nueva codificación ensayada.

## En el iPhone

1. Abrir **Prueba de cámara · Laboratorio**. Seleccionar **Pulpejo 162**. Solo usar tomas autorizadas, sin caras, nombres, pantallas ni otros identificadores. El propio pulpejo puede contener información identificable.
2. Con el teléfono vertical, centrar la yema, dejar visible el pliegue y pulsar **Fijar luz y grabar par**. Dejar 1–2 s descubiertos, hacer la maniobra prevista y grabar al menos 10 s después de retirar el dedo. El máximo total es de 40 s.
3. Pulsar **Detener y comparar**. Si falta un par de imágenes escritas, la orientación no es vertical, los tiempos no coinciden o falla la escritura, no se ofrece el archivo. Los descartes previos a la escritura, las omisiones del codificador y los saltos de más de 50 ms se comunican por separado. Se conservan los huecos reales sin rellenarlos.
4. Cerrar para descartar o elegir **Guardar copia del par…**. El aviso previo a Archivos recuerda que la copia contiene el video completo y carece de cifrado propio. Elegir **En mi iPhone** si debe mantenerse local. Un destino sincronizado puede subirla a otro servicio. Una copia ya guardada queda bajo control del usuario.

La aplicación no usa micrófono ni guarda en Fotos. El archivo puede alcanzar 666 MB. Conviene disponer de 1,5 GB libres para el MOV temporal y la copia. La carpeta y el archivo temporal solicitan protección de datos en iOS. [La toma](../../../iPhone/App/PhoneAnalysis.swift) se libera al cerrar, después de que termine el trabajo en curso. El siguiente arranque limpia los restos tras una interrupción. El modo no inicia una grabación por sí mismo ni transmite datos.

## Leer una pareja en Mac

Las rutas siguientes parten del repositorio. Usar los lectores con su entorno y sus pesos locales. Se requieren Python con NumPy y OpenCV, FFmpeg y FFprobe. Solo procesar archivos propios de procedencia autorizada.

```bash
P="$PWD/build/r63/verificar/.venv/bin/python"
cd Research/Ciclos162
source ./entorno.sh
"$P" -B captura/importar162.py /ruta/Capilar-162.cap162
"$P" -B captura/importar162.py /ruta/Capilar-162.cap162 --lector 160
"$P" -B captura/importar162.py /ruta/Capilar-162.cap162 --lector 166
```

La primera orden de Python valida el archivo, reconstruye las dos secuencias y devuelve un resumen sin conservar los videos extraídos. Las otras órdenes añaden inferencia local. El lector 166 requiere que estén instalados sus pesos, reglas y sello. Si faltan no se sustituye por otro lector. Para conservar las dos secuencias RGB y el MOV original, añadir `--guardar /ruta/CarpetaNueva`. El destino debe ser nuevo. Los nombres son `Directo.mov`, `Decodificado.mov` y `Original.mov`.

El lector 166 procesa la rama directa sin restauración de color. En la rama MOV calcula también una segunda lectura con el mismo reloj sin restauración. Así se distingue el efecto de cambiar la imagen del de cambiar el reloj. Se omite la resta si falta una cifra o si alguna lectura pertenece al intervalo 8–10 s. El resultado del lector queda sujeto a su propia regla de promoción.

## Diseño e integridad

[Recording.swift](../../../iPhone/App/Recording.swift) pide cuadros verticales de la cámara gran angular trasera. Solo se admite la exportación si llegan búferes BGRA de 1080 × 1920. Se analiza el mismo cuadro antes de enviarlo al escritor y al decodificarlo. Se mantienen los controles de tiempo de [Capilar 151](../../Ciclos150/captura/README.md). El ensayo solicita H.264 a 12 Mb/s y 30 cuadros/s. La cámara física puede producir otra carga, cadencia o tasa efectiva.

El atlas consume 144 × 256. Cada celda cubre 7,5 × 7,5 píxeles del original. Se integra el área con pesos enteros sobre medias unidades de píxel. Cada canal guarda una suma de hasta 57375 en 16 bits. Dividir por 225 recupera la media exacta del cuadro BGRA ya procesado. Se conservan los niveles fraccionarios del promedio, sin atribuir 16 bits al sensor. Los dos MOV RGB que admite OpenCV se redondean a 8 bits una sola vez y mantienen los tiempos relativos de cada rama. Para trabajar con las medias originales en Python se puede usar `meta, rgb = importar162.atlas(path)` y `rgb[rama, cuadro].astype("f") / 225`. El índice 0 corresponde al directo y el 1 al decodificado.

El archivo binario `.cap162` de versión 1 se lee en el siguiente orden.

1. Ocho bytes ASCII `CAP162V1`.
2. N cuadros directos y N decodificados. Cada cuadro son 256 filas de 144 tripletas RGB sin relleno en enteros de 16 bits de menor byte primero.
3. Los bytes del MOV de cámara tal como los escribió AVAssetWriter.
4. Un manifiesto JSON UTF-8 con dimensiones, versión, orden de canales, denominador, longitud del MOV, recuentos de incidencias y tiempos relativos `directUS` y `decodedUS` en microsegundos.
5. La longitud del manifiesto en cuatro bytes de menor byte primero y una suma SHA-256 de 32 bytes de todo lo anterior.

El archivo pasa de parcial a exportable tras cerrar y comprobar la pareja. El importador revisa formato, tamaño, integridad, rangos, número de cuadros, orden temporal y desfase máximo de 4 ms. Comprueba que el MOV tenga una sola pista H.264 vertical y que sus tiempos coincidan. Por último, vuelve a leer ambos MOV RGB con OpenCV para verificar cada píxel y cada tiempo con tolerancia de 2 µs. La suma detecta daños accidentales. No autentica al autor ni garantiza confidencialidad.

## Repetir las pruebas sin teléfono

Desde la raíz del repositorio ejecutar `bash Research/Ciclos162/captura/probar.sh --xcode --lector 160 --ampliar`. Añadir `--historica` si se conservan las dos secuencias RGB de `build/ciclos150/codec/rgb0`. El [ensayo Swift](../../../iPhone/Tests/PairedCaptureTest.swift) incluye el reparto de un píxel entre cuatro celdas, las transiciones inválidas, cancelación y tiempos irregulares con un cuadro ausente. [Las pruebas Python](pruebas162.py) incluyen alteraciones, archivos truncados, metadatos incompatibles, permisos, no sobrescritura, 1200 marcas de tiempo y selección del reloj de 166 con un sustituto controlado.

En Mac se compilaron Release y el paquete de pruebas Debug de iOS sin firma. Las 24 filas de la regresión 156 coincidieron con las anteriores. En el patrón auxiliar 151 a 4 Mb/s, una ejecución mostró un error RGB de 1,114 niveles y dos repeticiones del mismo binario dieron 1,104. No se exige identidad binaria entre codificaciones distintas. La verificación de integridad se refiere a cada toma y sus propias secuencias. El iPhone emparejado no estaba disponible. No se activó ninguna cámara ni se hizo una instalación. Quedan por medir en el dispositivo físico la orientación, el coste térmico y de almacenamiento, los descartes bajo carga, la cancelación con interrupciones y el flujo real de Archivos.

Apple documenta la [rotación física de los búferes](https://developer.apple.com/documentation/avfoundation/avcaptureconnection/videorotationangle), el [coste del formato BGRA](https://developer.apple.com/documentation/technotes/tn3121-selecting-a-pixel-format-for-an-avcapturevideodataoutput) y el [selector para exportar copias](https://developer.apple.com/documentation/uikit/uidocumentpickerviewcontroller/init%28forexporting%3Aascopy%3A%29).
