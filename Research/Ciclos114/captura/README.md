# 118 · Guía de luz antes de grabar en iPhone

La cámara ya fijaba exposición, enfoque y balance de blancos. Ahora la vista previa indica cuándo conviene cambiar la luz, el ángulo o la distancia **antes** de bloquearlos. El aviso queda a criterio del operador. Nada cambia en el detector de retirada, la selección del tejido, el cálculo del T90, la presentación de resultados ni la exportación. El lector de investigación del Mac y el motor de la app se mantienen separados.

## Qué verá el operador

1. Centrar el pulpejo descubierto en el círculo y mantener el primer pliegue visible. Esperar un segundo sin mover el teléfono.
2. Si el círculo se pone amarillo, leer el aviso. Si hay brillo, cambiar el ángulo de la luz. Si el rojo se acerca al máximo, reducir la luz directa. Si faltan luz o detalle, revisar la iluminación difusa, la distancia y el enfoque. Si el color varía, estabilizar la cámara y la luz.
3. Al tocar **Fijar luz y grabar** se apaga el análisis de vista previa. Los avisos no impiden grabar. La ausencia de aviso no garantiza que el dedo esté bien situado o enfocado, ni que la señal vaya a ser interpretable.

## Qué observa el software

El [muestreador](../../../iPhone/App/PreviewLight.swift) recorre los puntos de una cuadrícula de 32 × 32 que caen en un círculo fijo. Su diámetro mide el 28 % del lado corto del video. No hay segmentación anatómica durante este paso. Los píxeles se reciben en BGRA de ocho bits antes de la codificación de la película. Ni el brillo detectado ni el rojo alto prueban que se haya saturado el sensor.

A 30 cuadros/s se leen aproximadamente seis muestras por segundo, con 0,16 s como separación mínima. Se conservan los últimos cinco resúmenes en memoria. Este filtro espera cinco muestras para empezar. El aviso espacial requiere que predomine el mismo problema en al menos tres. Se evalúa por orden de la tabla en cada fotograma.

| Aviso | Regla experimental del fotograma |
|---|---|
| Brillo intenso | Al menos 3 % de los puntos con los tres canales en 245 o más |
| Rojo cerca del máximo | Al menos 10 % de los puntos con R ≥ 250 |
| Poca luz | Al menos 65 % de los puntos con 0,2126 R + 0,7152 G + 0,0722 B ≤ 30 |
| Poco detalle | Desviación estándar espacial menor de 2,5 niveles en cada canal |

Si no predomina ningún problema se examina la variación temporal de la media de cada canal. Se eliminan los dos extremos de cinco muestras. Un rango restante de al menos 14 niveles activa el aviso de cambio. Esto también puede deberse al movimiento o a cambios en lo que cubre el círculo. Una pausa mayor de medio segundo reinicia el filtro. Al cabo de un segundo sin señal se muestra que la guía no está disponible.

Son parámetros de ingeniería iniciales. No separan categorías de riesgo clínico. Una superficie homogénea puede activar el aviso de detalle sin desenfoque. El color de piel, las sombras y el fondo pueden afectar las reglas. No se han estimado sensibilidad o especificidad por dispositivo ni por tono de piel.

La [captura](../../../iPhone/App/Recording.swift) añade una salida opcional de vista previa, descarta cuadros tardíos y comprueba compatibilidad BGRA y presupuesto de hardware. Si no se admite esa salida se mantiene la ruta habitual de grabación. El proceso no almacena estos fotogramas, no requiere micrófono y no transmite datos.

## Ensayo con grabaciones simuladas

Se decodificó el primer segundo de los tres MP4 sintéticos incluidos en la app. En memoria se multiplicó solo R por 1,25 y por 1,50, redondeando y recortando en 255. Cada celda presenta el promedio de la fracción de puntos con R ≥ 250 en siete muestras y el aviso final de la guía. El aviso usa las últimas cinco muestras. No se simuló la reacción de la exposición automática, ni se modificó el archivo.

| Video | Original | R × 1,25 | R × 1,50 |
|---|---|---|---|
| Destello | 1,72 % · sin aviso | 28,04 % · rojo | 78,24 % · rojo |
| Ejemplo | 0 % · sin aviso | 0 % · sin aviso | 66,01 % · rojo |
| Lento | 0 % · poca luz | 2,04 % · poca luz | 26,04 % · rojo |

La última escena tenía el 66,75 % de los puntos centrales con luminancia baja. El círculo sigue el centro del cuadro, no el movimiento del dedo. El nombre «Destello» describe la grabación completa, no lo ocurrido durante ese primer segundo. Este ensayo mide la respuesta del aviso al alterar píxeles, no una mejora de precisión posterior.

## Contraste geométrico local en I‑MICRO

Se utilizó la única copia lógica de la [demostración pública 1 de I‑MICRO](https://link.springer.com/article/10.1186/s13063-020-04549-y#MOESM1), Legrand y colaboradores, *Trials* (2020), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). El análisis, las perturbaciones de encuadre y los resúmenes son propios. Se comprobó la misma huella del [estudio 112](../../Ciclos108/real/README.md). No se conservan aquí imágenes, fotogramas ni archivos de personas.

La demostración usa una lámina y guante. Se tomaron siete muestras en el intervalo de 0,50 a 1,50 s tras la retirada aproximada, desde el cuadro 382 (índice inicial cero). Este tramo ya permite ver la yema. No reproduce la vista previa en reposo ni ofrece una referencia de T90. El cuadro horizontal de 1920 × 1080 tiene el centro en (960, 540), a unos 245 píxeles del [punto del pulpejo marcado a los 13,5 s](../../Optica/anotaciones.py). El radio de 151 píxeles no alcanza ese punto. Se comparó con un recorte fijo de 128 × 228 centrado en (939, 296), con un radio de 17,92 píxeles, y desplazamientos de diez píxeles. Se usaron píxeles nativos sin reescalar.

| Encuadre | Fracción media con R ≥ 250 | Aviso final |
|---|---:|---|
| Cuadro completo, centro fuera del pulpejo | 1,21 % | Sin aviso |
| Recorte centrado en la marca | 2,46 % | Sin aviso |
| Diez píxeles a la izquierda | 1,30 % | Sin aviso |
| Diez píxeles a la derecha | 2,74 % | Sin aviso |
| Diez píxeles arriba | 17,47 % | Rojo |
| Diez píxeles abajo | 0 % | Sin aviso |

El cambio de aviso al desplazar el recorte dentro de una única grabación muestra la sensibilidad a la posición. La grabación ya estaba codificada. No permite atribuir las diferencias al sensor, la superficie cutánea o el reflejo. Queda pendiente una comparación en iPhone real entre la guía previa y el video final de la misma toma.

## Verificación local

Desde la raíz del repositorio, ejecutar `bash Research/Ciclos114/captura/probar.sh`. Las 22 [comprobaciones sintéticas](../../../iPhone/Tests/PreviewLightTest.swift) se ejecutan en Mac con el mismo código Swift. Incluyen BGRA, filas con relleno, orientación, brillo fuera del círculo, destello aislado, cambio cromático, reinicio por pérdida de continuidad y costo de muestreo. El [ensayo de MP4](Ensayo.swift) deja estadísticas en `build/ciclos114/captura/Ensayo.json`. Si `IMICRO` contiene una ruta local a la demostración original, comprueba su SHA-256 y añade la comparación pública. Dos ejecuciones independientes del ensayo en este Mac produjeron el mismo informe.

Se comprobó con Xcode 27.3 la compilación Release y la de las pruebas de iOS para dispositivo genérico, sin firma ni instalación. No se ejecutó XCTest en un simulador ni en un teléfono. La compilación conserva advertencias previas de APIs de lectura de video en desuso. Probar en hardware sigue siendo necesario para verificar la correspondencia entre el círculo y la imagen del sensor, la presión sobre la cámara, la cadencia, el bloqueo de la exposición y el comportamiento ante interrupciones.
