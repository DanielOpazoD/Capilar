# Capilar 156 · Cronometrar un cambio de color conocido

El [patrón de pantalla](Patron156.html) permite investigar qué parte del error aparece cuando la misma imagen pasa por un archivo H.264. **Solo sirve para el disco de prueba.** El punto central marca el inicio, el anillo indica dónde seguir el color y el fondo claro aporta una referencia simultánea. No hay medición de tejido ni cambio del lector habitual de Capilar.

## Un resultado que cambia según la referencia

En la simulación de 8 s con movimiento, el archivo indicó **8,058 s** y la lectura directa **7,867 s**. El tiempo matemático de la función era 8 s. Sin embargo, al redondear el rojo y el verde a enteros de 8 bits, el primer cuadro con el 90 % del contraste ya apareció a los **7,867 s**. La rama MOV quedó más cerca del tiempo nominal mientras se alejaba de la señal que recibió el codificador.

| Referencia del cálculo | Error absoluto medio directo | Error absoluto medio MOV |
| --- | ---: | ---: |
| Función continua diseñada | 0,081 s | 0,045 s |
| Primer cuadro RGB de 8 bits que llega al 90 % | <0,001 s | 0,126 s |

Estas medias incluyen las 12 secuencias positivas. La segunda referencia se calculó con los enteros del generador antes de medir los píxeles. La coincidencia directa es una prueba de consistencia en sectores idealmente uniformes. Las dos referencias comparten el mismo modelo de color. Ninguna representa por sí sola la salida física de una pantalla, el movimiento de sangre ni una verdad fisiológica.

### Secuencias sintéticas a 30 Hz

Cada toma de 412 cuadros pasó por [AVAssetWriter y AVAssetReader](../../../iPhone/App/CaptureLab.swift) en Mac. Una prueba de color genera una misma curva en dos formatos, estable y móvil. Las dos últimas repeticiones cambian simultáneamente resolución y tasa objetivo. No se puede atribuir una diferencia entre esos grupos a un único parámetro.

| Resolución y tasa objetivo | Nominal | Directo | MOV fijo | MOV móvil |
| --- | ---: | ---: | ---: | ---: |
| 512 × 320 · 1 Mb/s | 1 s | 1,000 s | 1,025 s | 1,026 s |
| 512 × 320 · 1 Mb/s | 3 s | 2,967 s | 3,025 s | 3,026 s |
| 512 × 320 · 1 Mb/s | 6 s | 5,900 s | 6,058 s | 6,058 s |
| 512 × 320 · 1 Mb/s | 7 s | 6,900 s | 7,058 s | 7,058 s |
| 512 × 320 · 1 Mb/s | 8 s | 7,867 s | 8,058 s | 8,058 s |
| 1920 × 1080 · 12 Mb/s | 7 s | 6,900 s | — | 7,044 s |
| 1920 × 1080 · 12 Mb/s | 8 s | 7,867 s | 8,044 s | — |

Dos ejecuciones completas produjeron tablas idénticas. Las dos ramas devolvieron 12 de 12 lecturas previstas y se abstuvieron en los 12 ensayos de control. Se probaron cinco duraciones positivas distintas. Las repeticiones y recodificaciones no son muestras independientes. El mayor error frente al estímulo RGB fue de 0,192 s en MOV. El desplazamiento desde la señal de inicio llegó a 162 px en el ensayo móvil de 1080p. El localizador encontró el disco en 9887 de 9888 pares de cuadros. La pérdida fue la oclusión que se insertó a propósito.

Los controles incluyen color constante, detención al 89 %, destello, ausencia del marcador, ocultación de un cuadro, cambio instantáneo, variación de luz, salto espacial, retorno de solo medio disco, señal de inicio repetida y una curva que no llega al 90 % en 10 s. Se repitió el control del 89 % a 1080p. Incluyen fallos de captura y curvas incompatibles con la tarea, por lo que este resultado no estima una tasa clínica de falsos positivos. Los motivos de cada abstención figuran en [Resultados.tsv](Resultados.tsv).

## Cómo probar el instrumento

1. Abrir [Patron156.html](Patron156.html) en una pantalla distinta del teléfono. Elegir una duración o un control. Comenzar sin movimiento, con el brillo constante y sin luz directa reflejada.
2. En el iPhone entrar en **Prueba de cámara · Laboratorio** y elegir **Patrón 156**. Centrar el anillo en el círculo de encuadre, con la cámara perpendicular a la pantalla y espacio claro alrededor del disco.
3. Pulsar **Fijar luz y comparar**. Cuando el iPhone indique que graba, pulsar **Iniciar patrón** en la otra pantalla. No redimensionar la ventana ni cambiar de pestaña.
4. Detener la toma cuando aparezca **Fin**. Si la página avisa de una interrupción, desechar el resultado. La página y el teléfono no intercambian información. Un aviso del navegador no invalida automáticamente el informe del teléfono.
5. Repetir con el movimiento activado y con los controles. Registrar también las abstenciones, los descartes de cámara, el desfase, la frecuencia de la pantalla y la versión del sistema. La prueba no guarda ni transmite videos o resultados. El MOV local es temporal y se desecha tras la comparación.

## Cómo calcula el tiempo

- El [capturador](../../../iPhone/App/Recording.swift) activa la prueba solo si se elige **Patrón 156**. El modo **Color fijo** conserva las 13 zonas de [Capilar 151](../../Ciclos150/captura/README.md). El ensayo temporal usa otras 12 zonas que se desplazan con el disco.
- El [localizador](../../../iPhone/App/OpticalTarget.swift) busca el anillo exterior por los ejes horizontal y vertical. Comprueba su circularidad y contrasta doce direcciones. La primera versión confundió el punto negro interior con el anillo cuando el centro estaba desplazado. Se corrigió buscando la salida exterior hacia el fondo claro y comprobando la geometría de la circunferencia.
- Antes de codificar cada imagen, se extraen medias de rojo menos verde en doce sectores, alternando los radios 0,35 y 0,59. A cada sector se le resta la referencia local del fondo a 1,12 radios. Después de cerrar la toma se calcula el tiempo con esos datos directos y, por separado, se decodifica el MOV y se repite todo el seguimiento sin pasarle las coordenadas originales. Cada lectura tiene sus propios tiempos de presentación. Se exige correspondencia completa entre cuadros escritos y decodificados con desfase máximo de 4 ms.
- La página mantiene el color de referencia durante 2 s y el color de partida durante 1,5 s. El cambio del punto negro a blanco inicia el reloj. El detector no recibe la duración elegida. Por zona toma la mediana de color de −3,2 a −1,9 s y la de −1,25 a −0,15 s, con tiempos relativos al primer cuadro con marcador blanco. La recuperación se expresa como fracción de la diferencia entre ambas referencias. Usar el estado inicial diseñado es específico de este objeto de calibración.
- Se observa un máximo de 10 s tras la marca. Se aplica una mediana centrada de cinco muestras, se interpola el cruce ascendente de 0,90 y se exige persistencia posterior durante al menos 0,32 s. La mediana de las últimas 14 muestras debe quedar entre 0,915 y 1,12 de la amplitud de referencia. Si no hay al menos diez cruces compatibles de doce, se omite la cifra. La dispersión mostrada es la diferencia entre el penúltimo cruce y el segundo, sin interpretar ese rango como intervalo de confianza.
- Se rechazan saltos temporales, cambios grandes de geometría o luz, falta de señal, amplitud insuficiente y secuencias sin transición progresiva. Son límites de ingeniería específicos de este estímulo. La diferencia MOV menos directo requiere además concordancia del inicio dentro de 40 ms y de los centros dentro de 4 px.

## Reproducción y límites

Ejecutar `bash Research/Ciclos156/captura/probar.sh --xcode` desde la raíz del repositorio con Mac y Xcode. [Las pruebas Swift](../../../iPhone/Tests/OpticalTargetTest.swift) incluyen nueve tiempos continuos, una pausa de 0,4 s, once controles de señal y 24 secuencias de imágenes. Se escribe una tabla en `build/ciclos156/iphone/Resultados.tsv`. Si hay Node.js, [la prueba de la página](comprobar-patron.mjs) verifica 24 secuencias de reloj a 30, 60 y 120 Hz sin requerir acceso a cámara.

Se ejecutaron las pruebas en un Mac M5 Max con macOS 26.6 y Xcode 27.3. Se compiló para iOS genérico sin firma y se verificó la página en Chrome. No se activó una cámara ni se instaló una app en un teléfono. Queda pendiente probar una pantalla y un teléfono físicos, con el barrido de pantalla, el tiempo de exposición, los cambios de enfoque, el ruido y los cuadros perdidos bajo carga.

La rama directa usa [cuadros de AVFoundation](https://developer.apple.com/documentation/avfoundation/avcapturevideodataoutput) en BGRA después del procesamiento de imagen del teléfono. Apple explica el [coste de convertir a BGRA](https://developer.apple.com/documentation/technotes/tn3121-selecting-a-pixel-format-for-an-avcapturevideodataoutput) y el [origen temporal del MOV](https://developer.apple.com/documentation/avfoundation/avassetwriter/startsession%28atsourcetime%3A%29). Los cambios de la rama MOV incluyen conversiones de espacio de color y decodificación. Los resultados no demuestran que la rama directa mida mejor un pulpejo.

## Revisión del lector de MOV del disco

En dos simuladores el disco móvil de 6 s produjo un cruce a 5,90 s en directo y 6,58 s en MOV. Una variación de pocos niveles de contraste basta para desplazar el cruce en la cola. El origen preciso de la diferencia no está aislado. La tabla histórica de este documento corresponde a la primera implementación.

El lector conserva el cruce observado y los rechazos anteriores. Solo para el MOV de este disco exponencial, después de un cruce aceptado, estima también la escala como mediana de −t/log₁₀(1−fracción) en el tramo del 15 al 70 % del tiempo observado. Exige diez muestras por zona, diferencia relativa de hasta 18 %, residuo mediano de hasta 0,032 y diez sectores concordantes con dispersión recortada de hasta 0,42 s. Si el ajuste no concuerda, conserva el cruce. Al ajustar, la app permite comparar ambas cifras y avisa si el cruce original se desplazó al menos 0,5 s. No usa el valor programado ni la lectura directa para ajustar. Este cálculo solo se aplica al patrón de laboratorio.

El ajuste sistemático empeoró los doce MOV válidos de la prueba local aunque mejoró la lectura de 6,58 a 6,21 s en ambos simuladores. Por ello se conserva el cruce observado si la escala ajustada se encuentra dentro del 5 % de ese cruce. Es una decisión posterior al examen de esos patrones y se limita al disco. Se mantiene la tolerancia de error de menos de 0,5 s para aprobar las pruebas.
