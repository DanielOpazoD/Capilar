# Qué cambió en los cinco ciclos

[Informe](README.md) · [Protocolo](Protocolo.md) · [Entrenador](train189.py) · [Regla de decisión](integrar190.py)

La pregunta se divide en tres. ¿El video contiene evidencia de cruce? Si la contiene, ¿en qué instante ocurrió? ¿La evidencia permite informar una cifra con un margen de error aceptable? Estas tareas comparten imágenes y pueden equivocarse juntas.

## 186 · Comparar recuperaciones con detenciones

El [banco de entrenamiento](Banco189.json) reunió 5.709 perfiles sintéticos. En 1.432 parejas de deriva o de reto lento hay una recuperación y un control de la misma intervención. En cada lote de 96 perfiles se incluyen 24 parejas y 48 muestras aleatorias con reposición, con la misma selección para todos los brazos. Cada red estima la distribución entre 38 intervalos de 250 ms y una clase sin cruce. Se penalizan el error de clase, el error de probabilidad acumulada en el tiempo y el error de anunciar un cruce dentro del horizonte.

El primer brazo es la referencia para comparar las pérdidas. El segundo añade 0,48 veces la media de softplus(0,5 − puntuación de recuperación + puntuación de control). Aquí las puntuaciones son logaritmos de oportunidades. El estímulo favorece ordenar bien las dos tomas, manteniendo la penalización individual anterior. La inferencia prescinde del índice del control. Los brazos denominados «uniforme» y «pareada» en los datos reciben los mismos lotes. Solo cambia la función de pérdida.

## 187 · ¿Qué habría pasado de seguir como un control?

Del cambio de densidad óptica verde menos roja se descuenta la media de dos referencias de iluminación. Las 13 señales resultantes y 14 canales de referencia alimentan una red recurrente unidireccional. En el tercer brazo esta red aprende en controles emparejados a pronosticar cada zona un segundo después del corte. Se evalúa a partir del instante de 4,5 s. El error de pronóstico alimenta el clasificador una vez que llega la observación. Se impide que el clasificador modifique el pronosticador mediante retropropagación. El cuarto brazo conserva este mecanismo.

El modelo aprende la evolución habitual de controles en el conjunto sintético. Algunos controles aún se recuperan parcialmente al inicio del intervalo de pronóstico. Por ello, la trayectoria es una hipótesis estadística de comparación y carece de identificación causal individual. Mantener constante el último color constituye la referencia mínima. La auditoría compara errores absolutos medios por tiempo y zona, en unidades de contraste. El panel representa el promedio espacial y el pronóstico renovado. Cada punto naranja se predice con un segundo de anticipación. El origen temporal y el registro proceden del video completo.

## 188 · Volver al video para leer puntos intermedios

Se conservan las 38 ventanas originales y se añaden 37 ventanas de 250 ms desplazadas 125 ms con fotos del mismo video. Los [controles de geometría](ventanas/README.md) llevaron a sustituir la interpolación de posiciones por un anclaje anterior. En la campaña 149 las anticipaciones en 384 parejas de perfusión pasaron de 30 a cero. En el 191, los [tiempos de primera diferencia](banco/Adelantos.json) se adelantan 125 ms en 178 de 382 parejas alineadas y se pasa de 318 a 324 parejas distinguibles a la hora del cruce. Medio segundo después, ambos pasos distinguen 377. La iluminación introduce diferencias prematuras en 186 de 382 comparaciones desde la rejilla original, por lo que se conserva la calificación retrospectiva.

Para aislar el muestreo sin duplicar el número de parámetros, se usa el brazo de pronóstico dos veces. La segunda lectura emplea las 37 ventanas intermedias y comparte la última observación con la lectura original. Se reparte la probabilidad de cada intervalo desplazado entre los dos adyacentes y se promedian ambas distribuciones. En las [cuatro campañas de desarrollo](Fases.json), el error de Brier y el RPS aumentaron en todas. Se mantiene como experimento separado. Queda abierta la posibilidad de entrenar directamente con las 75 observaciones, incluyendo sus tiempos exactos y correlación.

## 189 · Preservar la dirección

Cada zona resume un sector de las 127 posiciones del atlas. El cuarto brazo añade las dos coordenadas del centro de cada sector, dos momentos locales de color y posición por sector, diferencias entre vecinos de la corona y diferencias respecto al centro. Los momentos se obtienen con los 127 puntos y retienen la componente direccional del gradiente. La agregación incluye proyecciones sobre ambos ejes del atlas. Es una compresión espacial y no permite reconstruir el valor de los 127 puntos por separado.

Los [ocho entrenamientos](nube/README.md) emplearon dos inicializaciones por brazo y 3.000 pasos por modelo. Se seleccionaron pesos por pérdida sobre 1.915 perfiles de la campaña 143. Las probabilidades de cada familia se promedian entre sus semillas. Solo se subieron matrices sintéticas y código del entrenamiento. La comparación independiente de las familias se hace en el examen 191.

## 190 · Integrar y permitir la abstención

La base conserva las admisiones del 182. En ellas la fecha de partida es el reloj 178, también calculable para tomas originalmente descartadas. En candidatas adicionales se parte de la mediana de una mezcla de distribuciones. Las ponderaciones son 35 % para la combinación física y neuronal previa, 15 % para la lectura con máscara, 15 % para las redes 183 y 35 % para las redes de esta serie. Se usan promedios para evitar multiplicar señales correlacionadas. La corrección robusta de la fecha se limita a 0,35 s. El error de un segundo o más recibe una penalización especial durante el desarrollo.

Se estiman por separado tres puntuaciones logísticas regularizadas. Sus objetivos son cruce, error inferior a 0,50 s y error inferior a 1 s. Los dos últimos se entrenan con recuperaciones. Las admisiones adicionales requieren concordancia con la distribución física, una ventana temporal concentrada, concordancia de fechas, márgenes en las tres puntuaciones y respaldo neuronal en dos generaciones de redes. No son probabilidades clínicas calibradas. El [desarrollo](Desarrollo.json) explora seis intensidades de corrección y 48 límites de admisión, excluyendo una campaña por turno y comprobando también el reajuste completo. Las cuatro campañas comparten simulador y los criterios se eligieron con esos datos. Su rendimiento es orientativo.

En desarrollo la regla incorporó 19 cifras respecto de la base de 714, con 16 aciertos adicionales entre esas 19. La corrección de fecha añadió dos aciertos netos en la base. Con ello se alcanzaron 662 aciertos en 733 cifras. El [sello](Sello.json) fija la política, los pesos y la puntuación antes del examen 191. El diagnóstico posterior por instante de inicio y final no interviene en la selección.
