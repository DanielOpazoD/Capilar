# Capilar 80 · Cómo se obtiene cada número

El lector recibe un video vertical, estima el comienzo de la retirada del dedo del operador y busca el retorno al 90 % del color del tejido que sufrió la presión. La referencia del examen es la evolución latente del simulador. El tiempo registrado por el reloj y el instante en que puede anunciarlo son magnitudes distintas.

## Qué se midió en el pulpejo

Se conservan las 13 zonas de la estimación anatómica de 67 y su geometría en cada instante. Se intercalan 114 centros por máxima distancia al conjunto ya elegido. La transformación local hacia el video parte de los 13 centros y sus desplazamientos. Se corrige con seguimiento óptico de ida y vuelta sobre una vista de textura. Se vuelve a muestrear el RGB de la película en cada centro, con una ventana de reposo y 38 posteriores entre 0,5 y 9,75 s. Se usan ocho referencias periféricas y quince en la falange. Se reutiliza el localizador de 69. No hay coordenadas del simulador en la entrada. El dibujo del panel es un atlas de referencia, no una segmentación individual.

Son muestras correlacionadas, sobre una vista de 144 × 256 píxeles. La ubicación de nuevos centros sigue dependiendo del atlas original. Un error de identidad anatómica compartido puede engañar a todos los relojes. Los 23 controles espaciales no son observaciones fisiológicas independientes.

## Qué aprendieron las redes

- Cada vista de color ensaya cuatro densidades, cuatro versiones con pérdida por pares y un control de 61 zonas sin intercambio entre vecinos. La vista lineal compara con la falange y el anillo. La segunda añade una razón logarítmica de intensidades. Ambas proceden del mismo RGB.
- Un codificador compartido transforma 21 componentes por ubicación. La red combina los puntos en trece vecindades, contrasta cada una con el resto y con dos momentos anteriores, y pondera su aporte antes de una GRU de 48 componentes. El control sin grafo conserva la agrupación espacial inicial.
- La cabeza temporal asigna una puntuación local a cada ventana. El entrenamiento supervisa además la fase y si el cruce ya ocurrió. Para los positivos emparejados se penaliza cambiar la distribución temporal con el rebote o el contraste menor. Una segunda penalización separa cruces y detenciones. La variante de menor amplitud puede diferir desde el principio. Solo el ensayo de rebote de 80 exige prefijos idénticos.
- En entrenamiento se recortan aleatoriamente las ventanas y se altera la cámara. El límite de dos ventanas futuras aplica a la puntuación local una vez disponible el contraste inicial de cuatro ventanas. El seguimiento, la normalización de las probabilidades, la admisión y el selector final son retrospectivos. Ocultar datos fuera de la ventana en los tensores no demuestra causalidad de toda la lectura. La nueva vía emite a los 9,90 s de la retirada estimada.
- El banco de 74 aporta 1.920 secuencias de entrenamiento y 384 de selección de paso. Se anularon las pérdidas de 13 y 6 perfiles no localizados, respectivamente. Los negativos no tienen etiqueta temporal. No se transmitió el video personal.

## Decisión sin consultar otro archivo

El lector ejecuta 79 en el mismo archivo, sin pasarle una respuesta previa. Si emite, conserva íntegro su resultado. En paralelo se calcula una propuesta densa que también se evalúa por separado. Un clasificador logístico y dos modelos de árboles estiman la evidencia de cruce y de proximidad temporal. Tres regresores aportan una estimación directa, una corrección del reloj y una estimación especializada en lentos. Se combinan por mediana con los resúmenes de las redes. Los árboles se guardan como tablas numéricas y se comparan con las salidas del modelo entrenado.

Para el ajuste se usó ciega78. Se desarrolló el filtro y se calibró con replica78 y confirmacion79. Se probaron combinaciones de concentración del reloj, desacuerdo y probabilidad de cruce en material de desarrollo, primero con redes anteriores y después con las primeras seis de esta ronda. Se favoreció la concentración temporal y la posibilidad de acertar a medio segundo. La puntuación de confianza es una combinación de señales, no una probabilidad calibrada ni un intervalo de confianza. Se requiere superar al peor control elegible más un margen de 0,15 sobre esa puntuación. Las cifras de calibración no miden generalización. Las dos cohortes nuevas no participaron en estas decisiones.

Gemini Neon en xhigh recomendó separar admisión y fecha, controlar el códec, conservar los controles difíciles y usar la mano como unidad de incertidumbre. Se hicieron esas pruebas. Quedan pendientes el seguimiento estrictamente causal y una prueba en sensor crudo. La cuenta de Fable 5.2 rechazó la nueva consulta en esfuerzo máximo por cuota.
