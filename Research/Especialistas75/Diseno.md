# Capilar 75 · Qué aprende la red y cómo intentar refutarla

## Separar dos preguntas

1. ¿Hubo un cruce del 90 % dentro de la ventana? Los controles incluyen detenciones, ausencia del fenómeno, recuperación aún activa y alteraciones de luz. El permiso para dar una cifra se evalúa por separado.
2. Si lo hubo, ¿qué reloj es más fiable en esta película? Un buen pronóstico de tiempo condicionado al cruce puede ser muy seguro y estar completamente fuera de lugar en una detención.

## Arquitectura

Cada toma aporta 38 ventanas de 0,25 s con centros entre 0,50 y 9,75 s tras detectar la retirada, 13 ubicaciones del pulpejo y 24 canales. La extracción de 71 calcula la diferencia respecto al reposo, usa el halo y la falange y trata de seguir el mismo relieve en cada ventana. Se heredan el filtro de señal de 74 y las señales de color de 72. La geometría del simulador y los gemelos se reservan para generar ejemplos o evaluarlos.

- Once representaciones ópticas y tres familias temporales por representación. Una GRU, una red de convoluciones dilatadas y una de atención causal. Cada una de las 33 redes estima el color, el déficit local, el primer paso, la incertidumbre y la masa de probabilidad que aún no ha cruzado.
- Tres distribuciones de tiempo se especializan en intervalos superpuestos de 0,50–4,75 s, 2,50–7,75 s y 5,00–9,75 s. Un cuarto reloj combina regresión directa y distribución libre. Cada experto recibe pérdida de tiempo en su intervalo. Se normaliza por experto. Las tomas del solapamiento entrenan ambos.
- El selector estima error absoluto y acierto a menos de medio segundo por reloj. Aprende a repartir el peso a partir de los errores observados en entrenamiento, desconectados del gradiente de la etiqueta. Solo los positivos aportan esta pérdida. Otra salida, entrenada también con controles, estima si hay un cruce. Los ejemplos de control intervienen en la reconstrucción, la supervivencia y la discriminación de parejas. El número de segundos virtual de una detención nunca entra como observación.
- Para combinar se toma la mediana entre once vistas dentro de cada familia y la mediana entre las familias. Cada red hace su propia mezcla antes de calcular las medianas. El visor promedia los pesos por familia y muestra las medianas por reloj. Multiplicar las dos columnas del visor no reproduce exactamente la mezcla.
- Además se calcula, en desarrollo, una posible corrección de sesgo regularizada y limitada a 0,35 s. La evaluación por cinco pliegues mantiene las dos recuperaciones de una misma mano juntas. Los datos de desarrollo también se usan para decidir la política. Esas cifras no son una estimación independiente del rendimiento.

## Revisión técnica

Se consultó a Claude Fable 5.2 con esfuerzo máximo y a Gemini 4 Neon con esfuerzo extralto, con código y resultados sintéticos de 74. Las sugerencias se sometieron a pruebas independientes del texto de los asesores.

**Fable propuso contrastar cinética temprana y paso observado.** Se entrenó en el Mac otra red temporal causal con cinco retardos de 1, 2, 4, 8 y 16 ventanas. Usa contrastes logarítmicos con falange y halo, cromaticidad y cambios de logaritmo del déficit. La estimación de densidad es aproximada y reutiliza el nivel basal del pulpejo para el denominador de la falange. Su interés es la variación relativa, que atenúa el efecto de una ganancia multiplicativa estable. Una deriva aditiva o una referencia móvil pueden romper ese supuesto.

El supervisor enseña el pronóstico de tiempo en prefijos aún anteriores al cruce, con recuperación del 30 al 84,5 %. En inferencia se guarda la mediana de hasta tres pronósticos al detectar por primera vez un déficit entre el 16 y el 32 % con voto de cruce negativo, desde 0,75 s. Luego se busca el primer déficit de hasta el 10 % con voto positivo. Se comprueba si el pronóstico fue anterior y difiere en menos de 0,50 s. También se compara la velocidad logarítmica en los 0,75 s previos con el tramo anterior. Que dos tiempos coincidan no garantiza que la recuperación exista.

**Gemini propuso vigilar el uso del futuro, el sesgo por rebote y los cambios de iluminación.** Se prueba por separado la causalidad de las trazas y la estabilidad de la lectura retrospectiva completa. Se cambia solo el color posterior al T90 en 128 parejas ya generadas por 74 y se prueban otras 128 reduciendo el contraste al 64 %. El T90 físico del simulador se mantiene. En el primer experimento es idéntica la recuperación simulada hasta el T90. La codificación del MP4 y el registro visual pueden introducir diferencias. Se comparan las lecturas entre ambas películas y las abstenciones discordantes.

## Alcance temporal

El T90 cuenta desde el primer movimiento de retirada del dedo del operador hasta el 90 % del color recuperado en la zona comprimida. La trazabilidad del pronóstico temprano es causal en los sensores de entrada. Tanto los relojes especializados como la decisión final ven la ventana completa. La revisión de una cifra previa queda fechada al cierre y su primera emisión sigue contando para puntuar anticipos. Medir retrospectivamente un cruce a 2 s no implica poder anunciarlo a los 2 s.
