# Capilar 168–172 · Qué información usa el lector

[Protocolo previo](Protocolo.md) · [Consulta a Gemini Neon](r168/Consulta.md) · [Revisión de Gemini Neon](r168/Neon.md) · [Examen de simulación](simulador/README.md) · [Réplica](Reproducir.md)

## 168 · Reconstruir la trayectoria del pulpejo

Se conserva la definición del intervalo entre el inicio estimado de la retirada del dedo del operador y el cruce del 90 % de recuperación del pulpejo. El simulador proporciona el instante de referencia y el déficit de color respecto del reposo. La transformación que se grafica es 100 × (1 − déficit). El punto de interés tiene déficit 0,10. El porcentaje se refiere al modelo de color. No mide directamente el volumen ni el flujo sanguíneo.

El lector hereda el seguimiento anatómico, las referencias del halo y la falange y la comprobación de bordes y textura en cuatro instantes. Cada ventana usa 13 regiones del pulpejo. Los 38 centros espaciados 250 ms abarcan desde 0,50 hasta 9,75 s tras la retirada estimada. Una red convolucional lee de izquierda a derecha. Un segundo recorrido sobre la representación invertida revisa las estimaciones con el resto del intervalo. Se predicen el déficit, su variación pendiente hasta la última ventana observada, el estado y una distribución sobre 38 intervalos más la opción sin cruce. Si un cruce está fuera de la observación no se le asignan diez segundos.

Una [prueba de dependencia temporal](intervencion168.py) intercambia las colas de dos casos históricos e introduce una cola constante y otra con deriva. Comprueba que las salidas del primer recorrido no varíen antes del intercambio y cuantifica cuánto cambia la reconstrucción posterior. La primera pasada es causal respecto de sus descriptores. El seguimiento y el procedimiento completo son retrospectivos. El tiempo de emisión es 9,9 s desde la retirada estimada. Se conserva el resultado interno para el análisis, mientras que la salida para el operador agrupa tiempos a partir de 8 s.

## 169 · Separar el cruce de una continuidad normal del color

El paso del 90 al 100 % implica que el color todavía puede cambiar después de un T90 correcto. El [análisis de la trayectoria](reconstruir168.py) contrasta dos estimaciones en la fecha candidata. Una estima directamente el déficit de ese instante. La segunda lo reconstruye sumando el déficit final y el cambio restante. Ambas comparten datos y pueden equivocarse juntas. La diferencia media con el 0,10 objetivo se divide por la escala de error estimada. Es una puntuación interna de discrepancia, sin interpretación como intervalo de confianza clínico.

El [veto temporal](reloj171.py) combina un exceso mayor de 1,5 unidades de esa escala, una puntuación retrospectiva de cruce inferior a −1,4, dos estimaciones condicionales más de 0,65 s posteriores y dos propuestas hacia delante más de 0,50 s posteriores. Se abstiene si se cumplen las cuatro condiciones. Permite cuantificar cuántos aciertos pierde y qué errores o falsos evita. La fecha de las primeras tres ventanas favorables se usa como testigo. La ausencia de este testigo tiene un marcador interno, nunca se comunica como T90.

## 170 · Entrenar los dos recorridos

Doce modelos de 221.730 parámetros cruzan cuatro familias con tres inicializaciones. Se estudia la sustracción o conservación de la luz común, con y sin restauración previa. Las familias impares incorporan residuos observados de códec en intensidad variable y reciben supervisión auxiliar de la restauración. Las pares no aplican esa restauración. Las dos rutas comparten el diseño y la procedencia de los perfiles principales, con pesos independientes. Los seis modelos sin restauración tampoco equivalen a seis entrenamientos completos sobre capturas de sensor sin procesar.

La [entrada de GPU](r170/Banco.json) mantiene 6.968 perfiles sintéticos de desarrollo inicial y 480 de verificación. La exposición repetida a un mismo perfil sigue contando como una sola observación. La señal de entrenamiento combina clasificación de cruce y persistencia, contraste entre pares, pronóstico, error de color, velocidad y pérdida de reconstrucción retrospectiva. El recorrido hacia delante permanece separado del inverso al predecir. La selección de pesos usa la pérdida de verificación. Consultar los [registros de entrenamiento](r170/Entrenamiento.json) para los pasos efectivamente realizados.

## 171 · Elegir a qué propuestas dar crédito

La [selección](elegir171.py) usa 19.519 perfiles previos de 2.245 manos, en grupos completos y separados del examen. Los calibradores de procedencia se ajustan en 568 pares RGB y H.264 de tres series históricas. Una estimación interna de discriminación aparta cada serie sucesivamente. La serie 150 contribuyó también a la tarea auxiliar de restauración. Esta estimación sirve para desarrollo y queda separada del examen nuevo.

La [regla de admisión](confiar169.py) exige persistencia. Admite la ruta 154 salvo contradicción del nuevo perfil y permite recuperar candidatos corroborados con una combinación de la evidencia del 136 y de las nuevas redes. Se contrastan cuatro funciones de puntuación y tres criterios de elegibilidad. El umbral de cada función parte del margen máximo de los controles históricos elegibles más 0,16 desviaciones de los positivos. Se añade una protección por los fallos en grupos apartados. Se clasifica primero por el menor número de falsos en los grupos apartados y luego por cobertura de desarrollo. Las versiones 160 y 166 solo sirven de comparación. La calibración, la selección de la variante y la frecuencia de errores no se deben interpretar como validaciones independientes entre sí.

Con una propuesta respaldada y la anatomía corroborada se calcula la fecha base del 154 y una corrección aprendida de hasta 0,55 s. La selección de reloj penaliza los errores grandes y el error absoluto, con atención adicional a las recuperaciones de 6 a menos de 8 s. Se comparan los relojes manteniendo fijas las admisiones y se registra la propuesta anterior al veto. El resultado conserva [parámetros](r171/Politica.json) e [informe de desarrollo](r171/Desarrollo.json).

## 172 · Examinar con y sin compresión

El [lector](lector172.py) admite video convencional y una opción para RGB previo al codificador. El [adaptador](captura/README.md) conserva los tiempos de una misma toma. En el ensayo de compresión hay una recuperación y una detención por mano, elegidas con una condición rotativa predefinida. Se comprueba la identidad de los píxeles de la versión RGB y se extrae el pulpejo de cada archivo desde cero.

En el [diseño de cuatro combinaciones](r168/Pares.json) se cambia la imagen y, por separado, la ruta de análisis. Cambiar la ruta modifica tanto la familia de redes 170 como el calibrador. El contraste de imagen a ruta fija incluye las diferencias de seguimiento. RGB significa la imagen previa a H.264 en esta comparación. El video ya pasó por simulación óptica, cuantización y procesamiento de imagen. Para la prueba de Mac se añaden reducción espacial y redondeo.

## Qué contaría como avance

Las [reglas previas](Protocolo.md) se comprueban contra cada toma. En el examen se distingue entre anunciar un resultado antes de que ocurra el cruce, asignar una fecha demasiado temprana al reconstruirlo y emitir una cifra en una detención. El primer caso y el último cuentan como falsos. El segundo afecta al error temporal. Un acierto requiere un error absoluto estrictamente inferior a 0,50 s. Se conserva en el denominador toda recuperación sin seguimiento o sin confirmación. Para comparar medias de error se informa también el subconjunto de fechas compartidas.

Las diferencias descriptivas se remuestrean 10.000 veces por manos completas. Para el signo del cambio se cuentan manos con ganancia o pérdida de aciertos, descartando empates. La mezcla de duraciones está diseñada para pruebas de esfuerzo. Los 1.920 videos no son 1.920 sujetos independientes y siguen compartiendo una familia de simulación. Las intervenciones de luz son pruebas de sensibilidad sobre descriptores que mantienen fijos la geometría y los testigos anteriores del 136. Las regresiones conocidas 161 y 167 se presentan aparte. No se empleó la reserva 2.1.5, ni se hizo validación clínica o comparación nueva con observadores humanos.

## Diagnósticos posteriores al examen

El [análisis de las decisiones](r173/Diagnostico.json) mantiene las políticas intactas, identifica las admisiones exclusivas y descompone la diferencia de error en el orden especificado. Los sumandos dependen de ese orden. El [contraste del primer fotograma distinto](r173/Prefijo.json) utiliza el primer cambio de píxel decodificado en la pareja, a 30 Hz, para identificar fechas reconstruidas dentro del prefijo compartido. En el simulador algunos cambios de imagen aparecen tarde. Solo estar en el prefijo no demuestra error. Se cuenta por separado la intersección con un adelanto de al menos medio segundo frente a la referencia. Esta información se usa después de la medición y no se entrega al lector.
