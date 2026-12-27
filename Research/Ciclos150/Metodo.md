# Qué estima Capilar 154

[Protocolo anterior al examen](Protocolo.md) · [Cambio motivado por el control histórico](r153/Enmienda.md) · [Pesos y política sellados](r155/Sello.json)

## Señal y reloj

La referencia sintética es el intervalo entre el comienzo de la retirada y el primer cruce del 90 % de recuperación del color simulado. El lector estima el inicio en el video. Se le permite observar hasta 9,875 s tras el inicio estimado. Su anuncio se sitúa a 9,9 s del mismo origen y el T90 estimado es retrospectivo. El desfase de la retirada hace que este límite pueda diferir del tiempo del simulador. Por encima de 8 s el lector comunica la banda 8–10 s. Las tablas conservan los valores continuos para poder auditar el error.

Hay 38 ventanas cada 250 ms, centradas entre 0,5 y 9,75 s. La confirmación inicial exige evidencia persistente en las tres últimas. Los pronósticos de 0,5, 1 y 2 s se comparan con observaciones que ya llegaron antes de usarlos para fechar. En la API de decisión no entran las fechas propuestas por los relojes. El cálculo por lotes reproduce además los motores antiguos para su comparación y aprovecha sus decisiones binarias. La causalidad de las convoluciones en los perfiles registrados no implica que el rastreador o el lector entero funcionen en tiempo real.

## 150 · Cuatro versiones del mismo estímulo

Una pareja por cada una de las 96 manos del reto, rotando cuatro condiciones por índice antes de evaluar. Cada pareja tiene una recuperación y una detención. [Generación](codec150.py) reconstruye la fuente y verifica el SHA-256 del H.264 CRF 27 original. Conserva las mismas imágenes de entrada al crear H.264 CRF 18, HEVC de 10 bits CRF 22 y RGB sin pérdidas. El último se verifica por igualdad de cada píxel decodificado. Todas las entradas nacen en 8 bits. Cambian varias propiedades del codificador a la vez. Los CRF no son escalas comparables entre códecs.

- La [primera pasada](extra150.py) vuelve a localizar el instante y el pulpejo en cada archivo. Es la que se usa para informar el T90 y los falsos.
- En la [segunda pasada](fijo150.py), las 150 posiciones, tiempos y puntuaciones de calidad estimadas en RGB se repiten en cada otra versión. La geometría sigue moviéndose a lo largo del video, pero sigue exactamente el mismo trayecto en todas las versiones. La diferencia con el RGB de partida recoge el efecto de codificar, decodificar, convertir color y remuestrear. La diferencia frente al seguimiento independiente incluye también el cambio de origen temporal. Estos errores absolutos no son aditivos.
- Se calcula el R−G medio de 127 parches del pulpejo y se resta el valor de reposo de la misma toma. La gráfica muestra esta variable sencilla para explicar posibles diferencias. La red recibe un vector multicanal más amplio. [Exclusiones](r150/Exclusiones.json) separa perfiles perdidos de recuperaciones y controles. Las cotas suponen alternativamente cero o todas las emisiones en las tomas fuera de la intersección. Las cifras principales siempre usan el banco entero.
- [Gemini Neon](r150/Neon.md) cuestionó la independencia de los testigos y [sugirió](r150/Neon2.md) fijar la geometría y estudiar la selección. En el control nulo de iPhone las regiones ya eran fijas. Allí las diferencias no proceden de un rastreador.

## 151 · Captura comparada

El [instrumento de cámara](captura/README.md) utiliza 13 cuadrados fijos en el encuadre, sin segmentación anatómica. El análisis de video posterior sí sigue el pulpejo. Los cuadrados son un control del almacenamiento de color. El BGRA de la cámara ya ha pasado por el procesamiento del dispositivo. La prueba es independiente de la recogida de videos personales. Solo se han usado estímulos generados en Mac.

## 152 · Qué se aprende

[Doce redes](r152/red152.py) de 125.214 parámetros, tres inicializaciones por condición. Cada una reconstruye señales espaciales de color con un grafo de 13 zonas, referencias de 8 parches de halo y 15 de falange y convoluciones temporales con dilataciones 1, 2, 4, 8 y 16. Los primeros 172 descriptores quedan fuera de esta entrada óptica. El aprendizaje supervisa color, residuo, cambio de residuo, incertidumbre, estado, persistencia y pronóstico.

1. Modelo convencional con las dos referencias.
2. Mismo modelo expuesto a redondeo y retención temporal de descriptores durante el aprendizaje.
3. Sustracción de la media de las referencias en escala logarítmica para cada canal y ventana antes de la primera capa aprendida.
4. Sustracción más la perturbación de entrenamiento.

Las ramas 3 y 4 son invariantes a una variación aditiva exactamente común en estos descriptores, salvo redondeo numérico. Esto no garantiza invariancia del lector 154 completo, que también usa motores previos. Tampoco se garantiza invariancia ante cambios de exposición de una cámara real. Los descriptores perturbados del entrenamiento son una aproximación y su prueba en archivos completos se informa aparte. [Resultados de las cuatro familias](r155/Optica.json) incluye rechazos y acepta que el residuo físico en ausencia de blanqueamiento tiene interpretación limitada.

## 153–154 · Cuándo aceptar y cómo fechar

El conjunto histórico abarca 19.519 perfiles hasta 143. Cada nueva emisión respecto de 148 exige persistencia, aprobación del 136, residuo medio terminal diferencial de hasta 10 % en la comprobación de las tres ventanas y evidencia positiva en ambas ramas diferenciales. Se admite si supera el contraste elegido por calibración o la regla de incertidumbre previa 148-R. El [veto](r153/Enmienda.md) afecta a emisiones sin apoyo del 136 que se contradicen al retirar la tendencia de iluminación. Los márgenes y la incertidumbre son puntuaciones internas, sin interpretación probabilística clínica.

La selección del contraste prioriza menos falsos al omitir cada una de seis particiones agrupadas por mano. Para cada alternativa se usa el máximo negativo de desarrollo y una holgura del 15 % del rango intercuartílico positivo. El ajuste del reloj compara regresiones regularizadas del residuo y combina los cruces suaves con estimadores anteriores. Las decisiones se congelan antes de predecir en el examen 155. Las particiones internas sirven para desarrollar. Los extractores previos y las decisiones históricas no se reentrenan desde cero en cada partición.

## Qué permite concluir el examen

Los [bancos](simulador/README.md) son nuevos por identidad, pero comparten generador. La cobertura es el porcentaje de recuperaciones que reciben cifra válida, incluidas las no registradas en el denominador. Precisión temporal es la proporción con error absoluto estrictamente menor de medio segundo entre cifras válidas. Un falso es una emisión en un control o una emisión prematura. Los errores de al menos un segundo se enumeran aparte. La ausencia de falsos en una muestra no demuestra riesgo cero.

Los intervalos descriptivos del 95 % remuestrean 10.000 veces manos completas, no fotogramas. El [dictamen](r155/Dictamen.json) compara 154 con 85 en el principal y dos estratos de 6 a menos de 8 s, además de revisar identidades falsas frente a todos los lectores. Los controles de deriva sobre descriptores mantienen fija la aprobación del 136 original. Son pruebas mecánicas, distintas de cambiar la luz en un video y repetir la cadena completa. Las réplicas de compresión comparten tomas con el reto. No se suman al tamaño del examen.
