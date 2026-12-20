# Capilar 78 · Qué se parece al video real y qué falta

**La toma humana empieza con el pulgar del operador ya apoyado.** La uña visible es la del operador. Tras la retirada queda descubierto el pulpejo del receptor. En cambio las 360 manos de la comparación tienen entre 1,01 y 2,01 s de reposo inicial, 10 s posteriores a la retirada y dos o tres dedos en la mano receptora. Aquí el dedo receptor se distingue aislado y la grabación solo permite observar unos 1,80 s desde el movimiento. El corte por reposo y por duración impide obtener un perfil comparable mediante la cadena completa.

Este es un contraste exploratorio de **una toma humana** con videos simulados. Se realizó en local, sin imágenes en el informe. No se usó para entrenar, ajustar umbrales ni inferir el T90 de la persona. Una sola toma no estima la distribución de tonos de piel, teléfonos o pacientes.

## Dónde y cuándo observamos

Tomamos el eje definido en la ronda 64 y revisamos visualmente la anatomía y los cuadros de retirada. Las coordenadas se expresan en una vista vertical de 270 × 480, con origen en la esquina superior izquierda. La punta está en (109, 103), el vector hacia la base es aproximadamente (0,24, 0,97) y el ancho local D es 100 píxeles. El círculo de evaluación se centra a 0,58 D desde la punta en (123, 159), con radio 0,22 D. El primer pliegue distal queda aproximadamente a 1,17 D, alrededor de (137, 216). El pliegue más oscuro cercano a la base no se usa para determinar el color del pulpejo. Es una región anatómica aproximada. Sin referencia de contacto, la huella exacta de presión bajo el operador es desconocida.

Numerando los cuadros decodificados desde cero y usando sus marcas de tiempo, el cuadro 54 (1,802 s) es la primera retirada relativa que se sostiene. En vista de 540 × 960, el desplazamiento entre cuadros del pulgar respecto de la falange pasa de un máximo de 1,03 px en los pasos 35–53 a 3,22 px en el 54 y 10,00 px en el 55. Se compararon medianas del flujo Lucas–Kanade en dos ventanas de 180 × 130 centradas en (175, 305) y (280, 550). El centro queda visible en el cuadro 57 (1,902 s). Estas marcas son visuales, con incertidumbre de al menos un cuadro. No miden la fuerza ni su cese.

Una comprobación evitó una conclusión equivocada. El parámetro de salida del operador simulado dura entre 0,233 y 0,470 s, pero la región central se descubre antes. Calculando cuándo la máscara proyectada del operador cubre menos del 5 % del círculo fijo, la mediana es 0,10 s y el rango es 0,067–0,20 s. El tiempo aproximado de visibilidad de la toma humana sí entra en ese rango. La simulación mide geometría ideal antes de la cámara, mientras que la lectura humana tiene desenfoque de movimiento.

## Comparación por mano

Se eligió la primera película de cada una de las 360 manos de los bancos de 77, sin consultar predicciones. Se reconstruyeron el atlas y la orientación del dedo de cada semilla y se comprobó su correspondencia con las 13 zonas. En 19 casos no se obtuvo geometría utilizable o el círculo no quedó suficientemente sobre el objetivo. Los 341 restantes se compararon en 11 instantes entre 0,50 y 1,50 s desde la retirada. Se promediaron los colores del círculo por instante y se usó la mediana temporal por película. Cada mano tiene el mismo peso. No hay 11 observaciones independientes del ejemplo humano.

| Medida | Ejemplo | Mediana simulada | Percentiles 10–90 |
|---|---:|---:|---:|
| Ancho del dedo en píxeles nativos | 400 | 44,6 | 31,0–57,8 |
| Ancho del dedo como fracción del encuadre | 37,0 % | 32,2 % | 26,3–36,3 % |
| Movimiento máximo del contorno | 0,083 D | 0,059 D | 0,020–0,128 D |
| Distancia desde la punta al pliegue distal | 1,17 D | 1,65 D | 1,45–1,84 D |
| Textura relativa en verde | 1,18 % | 1,51 % | 0,98–2,11 % |
| Contraste de la línea de pliegue candidata | 1,19 % | 2,73 % | 1,03–5,06 % |
| Intensidad roja, escala 0–255 | 252,3 | 175,9 | 141,6–208,8 |
| Intensidad verde, escala 0–255 | 150,9 | 123,9 | 94,2–158,8 |
| Cambio de verde entre extremos de ventana | −24,4 | −3,5 | −9,9 a +1,5 |
| Fracción del círculo con rojo ≥250 | 91,7 % | 0 % | 0–0 % |

Textura y color se compararon a 18 píxeles por D con OpenCV. La textura es la desviación típica del residuo de verde tras restar desenfoque gaussiano de 0,08 D, relativa a su media. El cambio usa la diferencia de las dos últimas y dos primeras muestras. Diferencias de velocidad real, pigmentación y cámara pueden explicarlo. El movimiento se estimó por correlación normalizada de una plantilla del extremo y sus bordes a escala común. La discrepancia mediana respecto a la transformación afín conocida fue 0,008 D en el simulador. No se puede asumir el mismo error en la toma humana ni equiparar el contorno a un parche de tejido individual.

Con el detector de la ronda 64, la línea candidata coincidió con el pliegue anotado dentro de 0,12 D y superó el umbral de contraste en 2 de 11 instantes reales. En las simulaciones la mediana fue 11 de 11. La marca humana está más cerca de la punta que el mínimo geométrico simulado de 1,29 D. La definición visual y la proyección de la marca geométrica pueden diferir. Conviene variar la longitud distal y el contraste de pliegues e incluir líneas dobles o poco visibles. En la simulación la mano receptora tiene dos dedos en 246 escenas y tres en 114. Incorporar también tomas de un solo dedo con otros dedos del operador.

## La conversión de color forma parte del experimento

Desplazar el origen ±0,05 D mantuvo la fracción de rojo ≥250 entre 91,7 y 93,8 %. Con muestreo a 32 px/D fue 87,8 %. El máximo simulado a 18 px/D fue 43,8 %. Este indicador describe salida digital próxima al techo y no permite afirmar saturación física del sensor.

La matriz declarada en la toma es BT.709 con rango de video. Una segunda decodificación explícita con FFmpeg y esa matriz dio 70,8 % del círculo en rojo ≥250. Forzar deliberadamente BT.601 dio 0 %. En un MP4 de ejemplo del simulador la matriz no estaba declarada. Antes de aprender un umbral de saturación, fijaría y registraría la conversión de rango y matriz en cada plataforma. Auditaría además los tres canales antes de reducir la resolución, compararía las dos cadenas de decodificación y verificaría la misma región en distintas exposiciones reales. Es posible que una parte de la separación entre cámara y simulador proceda de la decodificación.

## Intervención en las redes de 77

Se sometieron a la misma intervención los 1.672 perfiles disponibles de las 27 redes congeladas de 77. Representan 470 recuperaciones y 1.202 controles, incluidos cambios de iluminación que reutilizan escenas. Estos perfiles proceden de los bancos anteriores. No forman parte del examen de 78. La media de las distribuciones originales calculada en CPU difirió como máximo 0,00000015 del archivo.

En las 13 zonas del pulpejo se multiplicó la intensidad roja reconstruida por una ganancia y se limitó a 255. Se modificaron coherentemente el basal, las diferencias con y sin corrección de trayectoria y ambos logaritmos de cromaticidad. Anillo y falange quedaron intactos para simular pérdida selectiva de margen en el centro. La última variante deshace la ganancia tras el recorte. Así se conserva la pérdida de detalle en las zonas recortadas. La fracción recortada se calcula sobre todos los puntos y tiempos simulados. No es el mismo indicador que el porcentaje de píxeles rojos ≥250 en la toma humana.

| Intervención | Muestras recortadas | Casos que se mueven ≥0,50 s sobre 470 | Error interno medio | Positivos con puntuación >0,5 | Controles que suben / bajan del umbral |
|---|---:|---:|---:|---:|---:|
| Original | 0,001 % | 0 | 1,132 s | 456 | 0 / 0 |
| Rojo ×1,25 | 19,73 % | 47 | 1,173 s | 431 | 12 / 97 |
| Rojo ×1,50 | 62,89 % | 135 | 1,382 s | 379 | 18 / 278 |
| Rojo ×1,50, recorte y división por 1,50 | 62,89 % | 132 | 1,377 s | 369 | 12 / 286 |

El tiempo interno es la media condicional del instante de cruce. Es el que la red propondría suponiendo que el cruce ocurre. La puntuación es la masa cruda asignada al cruce antes del cierre. El umbral 0,5 sirve para ver cambios de lado en esta prueba. En los controles originales ya había 1.072 puntuaciones superiores a 0,5 sobre 1.202. Los recuentos **no son emisiones ni falsos positivos del programa**. No se aplicó la política de selección, se mantuvo el seguimiento anterior y no se reprodujeron las decisiones automáticas de la cámara. Se recortaron valores espaciales ya promediados, por lo que no se detecta la saturación parcial previa de píxeles individuales.

Los 132 desplazamientos que persisten al deshacer la ganancia son compatibles con pérdida de información. La siguiente prueba útil consiste en guardar una máscara de canal por zona y por instante, aplicar el recorte antes del promediado en el simulador y comprobar si excluir las muestras sin margen aporta estabilidad. Habría que exigir que las zonas consideradas útiles para calcular T90 también sirvan para identificar el mismo tejido. Reducir el número total de puntuaciones altas no basta si aparecen controles nuevos que cruzan el umbral.

## Reproducción

Desde Research/Observacion78 en la copia completa con los bancos locales de 77, dependencias de Python de 77 y FFmpeg, indicar la ruta local de la misma toma vertical ya anotada. No usar esas coordenadas con otra grabación.

```sh
. ./entorno.sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -B realismo78.py "$VIDEO_LOCAL"
python -B saturacion78.py
```

Los archivos auxiliares en build/r78/realismo contienen geometría de simulación. La grabación personal se lee en memoria. [Mediciones y distribución](Realismo.json) · [Sensibilidad del lector interno](Saturacion.json).

## ¿Cuánto se puede reconstruir?

Entrené una regresión robusta en mil perfiles válidos extraídos aleatoriamente del entrenamiento de 74. Predice los cambios de rojo con y sin corrección de movimiento, usando el verde, el azul, las referencias espaciales y los cambios temporales de esas señales. No conoce el T90. Se aplica donde el rojo basal o instantáneo llega al máximo digital, antes de recalcular el logaritmo cromático. No recupera físicamente los fotones perdidos. Esta intervención se estudió después de ver los fallos de la ronda 77 y permanece fuera del lector principal.

| Ganancia roja | Estimaciones desplazadas ≥0,50 s antes | Después de reconstruir | Controles con masa de cruce >0,5 antes | Después |
|---|---:|---:|---:|---:|
| 1,00 | 0 | 0 | 1.072 | 1.072 |
| 1,25 | 47 | 35 | 987 | 1.055 |
| 1,50 | 135 | 97 | 812 | 1.011 |

Con ganancia 1,50 el error temporal interno bajó de 1,286 a 1,220 s en un bloque y de 1,458 a 1,353 s en el otro. Sin embargo, la recuperación de señal también restauró confianza en muchos controles sin cruce y empeoró el Brier en ambos. Estas cantidades describen la salida cruda condicional, sin los filtros de autorización de la aplicación. Dejar esta reconstrucción fuera de la política de emisión. En el siguiente diseño daría al modelo una máscara de recorte por canal y zona, capturada antes del promedio, y compararía con una toma en que el teléfono reduce la exposición antes de comprimir.

[Regresión y prueba](rojo78.py) · [Resultados por bloque](Rojo.json)
