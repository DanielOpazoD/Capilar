# Capilar 151 · ¿Cuánto cambia el color al guardar la toma?

**Prueba de cámara · Sin T90** abre una ruta opcional en el inicio de la aplicación. La grabación habitual y el lector de T90 siguen usando su flujo anterior. Este ensayo compara una imagen con su propia versión guardada. Un objeto de color basta para probarlo. No requiere personas ni datos clínicos.

## Qué se compara

1. La [cámara](../../../iPhone/App/Recording.swift) intenta fijar foco, exposición y balance de blancos. Solicita gran angular trasera a 1080p y 30 cuadros/s, con estabilización desactivada cuando el dispositivo lo permite. La prueba exige cuadros completos BGRA de 8 bits, con un tope de 40 s o 1200 cuadros.
2. El [comparador](../../../iPhone/App/CaptureLab.swift) extrae las medias RGB de 13 cuadrados antes de entregar **ese mismo búfer** al codificador H.264 de AVAssetWriter. La rejilla usa centros enteros con i² + j² ≤ 4, paso del 5 % del lado corto y cuadrados de 27 × 27 px en 1080p. Es simétrica ante rotaciones de 90°. Los cuadros no se guardan en memoria como historial.
3. El MOV temporal usa una tasa **objetivo** de 12 Mb/s. Tras cerrarlo, el lector lo decodifica a BGRA y vuelve a medir las mismas coordenadas. En ambos perfiles se usan los tiempos de presentación (PTS). Al original se le resta el inicio de sesión del escritor. No se corrigen desfases con ajuste retrospectivo ni se usan índices divididos por 30.
4. Se exige igual número de cuadros, dimensiones iguales, tiempos finitos y estrictamente crecientes y desviación por pareja de hasta 4 ms. Una discrepancia invalida la comparación completa. Las caídas de cámara recibidas durante la toma y los cuadros omitidos por saturación del codificador se contabilizan aparte. Los saltos de más de 50 ms se omiten al comparar cambios temporales. Hace falta al menos una transición sin salto.
5. Se presenta la diferencia absoluta media en niveles de 8 bits para cada canal y para el conjunto, el máximo absoluto en un canal de una zona y el error absoluto medio del cambio de R−G entre cuadros. El máximo se refiere a una media local, no a un píxel aislado.

Para distinguir un desplazamiento constante de una variación temporal, definimos el error de contraste como (R−G) del MOV menos (R−G) de la fuente. El sesgo es la media firmada. Para la variación, se ordena el error de cada zona, se quita el 5 % de cada extremo redondeado hacia abajo y se mide el recorrido restante. Se muestra el mayor de los 13 recorridos. El máximo RGB sin recortar ayuda a detectar picos breves.

## Qué queda fuera

El búfer entregado por AVFoundation ya pasó por la cámara y el procesamiento de imagen del teléfono. BGRA permite compartir el muestreo con la guía de luz y comparar ambos lados en el mismo formato. Tiene un coste de conversión y memoria respecto a los formatos nativos. El experimento incluye las conversiones de color de la cadena BGRA → H.264 → BGRA. No permite atribuir el cambio solo al códec ni recupera datos RAW. La negociación de formato, consumo, temperatura, cadencia y descarte bajo carga se deben comprobar en cada teléfono. El codificador de este ensayo puede diferir del de la grabación habitual con AVCaptureMovieFileOutput y del de Fotos.

La rejilla observa coordenadas fijas. Si entra el operador, un objeto o un reflejo, también los mide. Esta prueba no segmenta tejido, no fija la retirada, no determina recuperación y no cambia qué casos acepta Capilar. Los errores de color no se convierten en segundos ni en mejoras de cobertura.

El archivo existe solo en el directorio temporal de la aplicación durante escritura y comparación. La [gestión de tomas](../../../iPhone/App/PhoneAnalysis.swift) intenta eliminarlo al liberar la toma y limpia los restos al arrancar de nuevo. No hay audio, exportación, subida ni conservación de las medias por cuadro al finalizar. Una cancelación durante la lectura puede requerir que termine el trabajo en segundo plano antes de liberar la toma.

## Reproducción sin cámara

Desde la raíz del repositorio, ejecutar `bash Research/Ciclos150/captura/probar.sh` en Mac. Con `--xcode` se añade compilación sin firma para destino iOS genérico y compilación de pruebas. Ninguno de los dos comandos instala la aplicación ni inicia captura.

Las [pruebas Swift](../../../iPhone/Tests/CaptureLabTest.swift) usan un patrón sintético determinista de 1920 × 1080 con textura, cambio de color y una banda móvil. Se omite el cuadro 20 de 90 y se introduce una variación determinista de PTS sobre 30 Hz, con origen distinto de cero. El modo en tiempo real del escritor es un ajuste del codificador. La prueba espera a que haya capacidad y no demuestra rendimiento sostenido de captura. Hardware y sistema pueden cambiar los bytes y errores del resultado.

## Resultado local en Mac

Mac M5 Max con macOS 26.6 y Xcode 27.3. Un mismo patrón con 89 cuadros escritos y un hueco deliberado. En todas las configuraciones se recuperaron 89 de 89 cuadros con desfase máximo observado de 0 ms y se excluyó un salto. El cuadro omitido está fuera del denominador de la comparación. Las tres filas son recodificaciones de una sola escena.

| Objetivo H.264 | Modo del escritor | Error medio RGB | Máximo RGB | Sesgo R−G | Variación en la peor zona | Error del cambio entre cuadros |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 4 Mb/s | Diferido | 1,104 | 4,306 | −1,875 | 4,037 | 0,532 |
| 12 Mb/s | Diferido | 0,765 | 3,717 | −0,910 | 3,967 | 0,426 |
| 12 Mb/s | Tiempo real | 0,732 | 3,706 | −0,641 | 2,477 | 0,292 |

Triplicar la tasa objetivo en modo diferido redujo el error medio RGB un 30,7 %. El recorrido del error de contraste en la peor zona bajó solo un 1,7 %. La fidelidad del color medio y la de las variaciones temporales pueden responder de forma diferente. La comparación no establece la mejor configuración para un iPhone.

### ¿Puede variar el contraste si el centro nunca cambia?

El [control de centro fijo](CentroFijo.swift) repite exactamente una imagen durante 40 s y luego repite el ensayo alternando doce fondos con idéntico centro. Comprueba que las 13 medias de origen se mantengan idénticas. En cada ensayo se codificaron y leyeron 1200 de 1200 cuadros sin desfase observado a 12 Mb/s objetivo en modo de tiempo real. Se excluyó el cuadro que comienza exactamente en 40 s.

| Fondo | Error medio RGB | Sesgo R−G | Variación en la peor zona | Error del cambio entre cuadros |
| --- | ---: | ---: | ---: | ---: |
| Fijo | 0,718 | −0,173 | 0,750 | 0,004 |
| Cambiante | 0,614 | −0,341 | 0,605 | 0,013 |

Incluso con la imagen completa inmóvil hay una variación temporal pequeña en el archivo. Al cambiar el fondo aumentó el error medio entre cuadros sucesivos, mientras disminuyó el recorrido central de la peor zona. Un umbral universal deducido de una sola de estas cifras ocultaría esa diferencia. No se probó el efecto sobre el instante del T90.

### Verificaciones

En Mac pasaron las 22 comprobaciones de la guía de luz y `bash iPhone/prueba-mac.sh` reprodujo sin discrepancias numéricas las referencias de cinco ejemplos RGB y sus cinco MP4. Estos controles comparan implementaciones. No estiman precisión frente a una referencia clínica.

Xcode compiló la aplicación Release y el paquete de pruebas Debug para iOS genérico sin firma. Las pruebas ejecutadas usaron Mac. No había simulador iOS disponible y no se instaló la app ni se activó una cámara. Quedan pendientes las pruebas en un iPhone con objetos de color, incluidas las interrupciones de sesión, la cadencia bajo carga y el descarte del archivo temporal.

## Primera prueba física pendiente

Usar una carta mate con el centro de color uniforme, en un soporte y con luz constante. Comparar una toma fija con otra en la que solo se mueva una tarjeta del fondo, sin proyectar sombras sobre el centro. Repetir con luz reducida y con el teléfono ya caliente. Registrar el modelo de iPhone, la versión de iOS, los descartes, los saltos y el desfase junto con los errores. Si el dispositivo pierde cuadros, investigar primero el formato nativo de cámara y su coste antes de atribuir el efecto a la compresión. Repetir con cancelación y paso a segundo plano para comprobar que no persista el archivo temporal.

## Fundamento de la implementación

Apple documenta la entrega de fotogramas en [AVCaptureVideoDataOutput](https://developer.apple.com/documentation/avfoundation/avcapturevideodataoutput), el [coste de BGRA](https://developer.apple.com/documentation/technotes/tn3121-selecting-a-pixel-format-for-an-avcapturevideodataoutput) y el [anclaje temporal de una sesión QuickTime](https://developer.apple.com/documentation/avfoundation/avassetwriter/startsession%28atsourcetime%3A%29). Se usan [AVAssetWriterInput](https://developer.apple.com/documentation/avfoundation/avassetwriterinput) para codificar y [AVAssetReaderTrackOutput](https://developer.apple.com/documentation/avfoundation/avassetreadertrackoutput) para recuperar los cuadros de la pista.
