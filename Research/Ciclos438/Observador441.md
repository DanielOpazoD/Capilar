# Observador 441 · Reconocer una transición antes de mirar el reloj

**Hipótesis de ingeniería.** Una persona puede comparar la zona pálida con lo que la rodea, detectar que el cambio continúa y decidir retrospectivamente dónde sitúa el final. No conocemos qué porcentaje elegiría una persona concreta ni se ha medido que realice estos cálculos. El modelo intenta separar el reconocimiento visual de la conversión del instante a segundos.

## Regla visual

La misma red recorre treinta bloques centrados entre 1,50 y 8,75 s. Cada bloque tiene nueve ventanas espaciadas 0,25 s. Se comparan tres promedios consecutivos de tres imágenes. Se mide el nivel y la persistencia del contraste, la diferencia entre los cinco puntos interiores y ocho exteriores, el movimiento cromático transversal, las variaciones locales tras retirar el componente común y el desacuerdo de dos referencias de luz. Se emplean 71 variables. La red no recibe el número de ventana ni el reloj estimado por modelos anteriores.

El bloque local usa capas de 40 y 20 unidades. Una representación global de 20 unidades resume las medias y los máximos de los bloques y la media de los tres últimos. La salida global puntúa la existencia de recuperación. Otra salida por bloque, condicionada a la existencia de recuperación, puntúa si ya se produjo. Se busca un solo cambio que minimice las contradicciones acumuladas antes y después. Solo entonces se convierte la posición a segundos. La salida time vale cero si el cambio no queda delimitado. La puntuación confidence multiplica cross por el aumento del estado estimado entre principio y final. No es una probabilidad de acierto calibrada.

La regla visual no utiliza tiempo absoluto explícito. Depende del orden, el muestreo, la duración fija, la referencia temprana y el contexto final. Es retrospectiva y puede aprovechar indicios de fase del simulador. Las pruebas verifican que sobrescribir los canales del cronómetro no altera la salida y que reordenar bloques interiores ya codificados conserva el cálculo local en el orden nuevo. Esto no demuestra invariancia frente a otras cámaras o velocidades.

## Desarrollo en vídeos simulados

Se predijo cada banco histórico omitiéndolo entero al ajustar el observador. Los seis bancos 400, 406, 412, 418, 424 y 430 reúnen 288 manos y 5.760 vídeos. Se omitieron diez perfiles sin señal. Se conservaron sus posiciones con ceros. Los perfiles se apoyan en extracciones anteriores del proyecto. Las pruebas son exploratorias y no certifican independencia de todos los lectores previos.

- Entre 5.750 perfiles válidos, área bajo la curva ROC de 0,867 y Brier de 0,149 para llegada frente a control. Una versión preliminar sin contexto global, con objetivos y entrenamiento distintos, obtuvo 0,810 y 0,197. La comparación no aísla el efecto de una sola capa.
- De 1.152 recuperaciones entre 6 y menos de 8 s, 1.078 tuvieron una propuesta temporal y 491 quedaron a menos de 0,5 s. Error medio de 0,703 s entre propuestas. Este diagnóstico ignora deliberadamente el lado del corte y presupone recuperación.
- Incluso con cross de al menos 0,98, hubo diez controles entre los positivos y solo 68 lecturas lentas a menos de 0,5 s. Se recomienda usar esta señal como contraste auxiliar. Por sí sola no justifica afirmar una llegada.
- Un veto exploratorio de cross inferior a 0,25 retiró dos de las 34 falsas alarmas entre las 529 respuestas históricas de 430 sin retirar respuestas en recuperaciones. A 0,40 retiró tres falsas alarmas y cuatro respuestas en recuperaciones. Estos umbrales se exploraron viendo las etiquetas y necesitan confirmación independiente.

Para reproducir los resultados, desde Ciclos438 y con el entorno activo, ejecutar `"$P" -B entrenar441.py` a partir de screen.npy y dev.jsonl de ciclos432 en una copia de trabajo. El entrenamiento escribe Pesos441.npz, Observador441.json y las 5.760 filas de observador441.jsonl en el directorio de trabajo del experimento. Las listas de tiempos en el JSON expresan población, propuestas, error medio y errores menores de 0,5 s. Las pruebas se ejecutan con `"$P" -B -m unittest pruebasObservador441`.

## Piloto voluntario de lectura humana

[Abrir los doce videos](Observador.html). El orden cambia al reiniciar. Por defecto basta anotar los segundos al terminar cada video. También se puede indicar que no hubo recuperación o que se tiene una duda. El reloj opcional se inicia al pulsarlo y se detiene con otra pulsación. Sigue el tiempo del archivo, por lo que una pausa de reproducción detiene también la cuenta. Las referencias se muestran al acabar y entonces se puede descargar un CSV. Las respuestas se pierden al cerrar o reiniciar.

El muestreo de generarObservador.py usa metadatos y MP4 del banco sintético 436. Elige doce manos diferentes por orden de huella reproducible, con seis clips de cada compresión. No usa aciertos del programa para seleccionar los ejemplos. El reloj manual es opcional en cada toma. Se registra la modalidad, el número de reproducciones y los instantes marcados si los hubo. Se puede corregir la cifra antes de registrarla.

Es un piloto de observación individual. No estima el rendimiento humano medio ni permite comparar limpiamente modalidades elegidas por el mismo observador. La familiaridad con el banco y la repetición pueden modificar la respuesta. Conviene conservar la primera ronda y registrar por separado cualquier repetición. La marca manual final permite estudiar el desfase respecto del T90 simulado, aunque la latencia del observador y la percepción del color contribuyen conjuntamente a ese desfase. Este piloto no identifica por sí solo un umbral fisiológico.

Para regenerar el HTML desde el repositorio ejecutar `"$P" -B generarObservador.py`. En Node con Playwright y Chrome, `node testObservador.cjs` reproduce el principio de cada MP4 y adelanta hasta el final solo en la prueba automatizada. Se comprobaron tres anchuras, ambos modos, la descarga local y el reinicio. Safari no se verificó.
