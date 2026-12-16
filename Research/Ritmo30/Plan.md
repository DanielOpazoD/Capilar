# Capilar 30 · Plan de trabajo

**Objetivo de Daniel.** Estimar el T90 del pulpejo desde el primer movimiento de retirada del operador. Excluir el dedo que comprime. En simulaciones con y sin guantes, con dedos vecinos y cámaras heterogéneas se busca emitir una cifra en al menos el 90 % de las recuperaciones y tener error absoluto menor de 0,50 s en al menos el 90 % de las cifras, también entre las lentas (T90 de 6 s o más). El error absoluto medio debe ser inferior a 0,25 s y la proporción de controles sin relleno que reciben una cifra inferior al 1 %. El 81 % de aciertos sobre el total es una consecuencia de las dos primeras metas y se informa por separado. Ninguna combinación de métricas reemplaza los criterios individuales.

El propósito es localizar y reducir los errores sin cambiar ni el hecho físico que se mide ni el origen del reloj. Trabajar en el laboratorio con videos sintéticos locales. La reserva 2.1.5 sigue excluida. No calibrar con exámenes de rondas previas. El teléfono y la validación con referencia independiente requieren comprobaciones propias.

## Secuencia de decisiones

1. **Costo.** Compartir decodificación, seguimiento y parches entre ramas. Comprobar con Capilar 29 que se conservan los campos de observación y los resultados. Comparar tiempos con calentamiento y orden alternado de los métodos. Cronometrar por separado las lecturas y los rechazos y repetir en 1080p. Revisar si un cambio de escala o compresión altera las cifras. Un archivo ampliado sólo aproxima carga de cálculo.
2. **Identificación del final.** Entrenar con recuperaciones cuyo inicio es idéntico y cambia la fase tardía. Usar cronologías independientes para la iluminación y el movimiento. Incorporar contraste espacial, forma y amplitud de la señal y estimar la incertidumbre en cada archivo. Contrastar con la corrección lineal previa. Un aumento uniforme de todos los tiempos no resuelve esta prueba.
3. **Cobertura segura.** Separar la detección de una recuperación de la estimación del tiempo. Entrenar con negativos iluminados, medir el efecto de los cambios en los mismos identificadores y congelar el criterio de admisión antes de puntuar los exámenes. Conservar un brazo con las admisiones antiguas. La cifra en cualquier control cuenta como falso positivo. Conservar una alternativa restrictiva para comparar el costo en cobertura.
4. **Evaluación separada.** Congelar pesos e hiperparámetros. Evaluar todos los clips, informar también los que no se pudieron seguir. Las familias completas se asignan a una sola partición. Calcular diferencias emparejadas con intervalos de 95 % por remuestreo de familias dentro de cada banco. La comparación principal es la proporción de aciertos sobre todas las recuperaciones, incluidos rechazos. Comparar además errores sobre lecturas comunes, cambios de sesgo, latencia y respuesta al cambio tardío. No promover una versión que aumente los falsos positivos. Un mal resultado se conserva en el informe.

## Bancos previstos antes de entrenar

| Banco | Escenas | Clips por escena | Uso |
|---|---:|---:|---|
| Formación | 420 | 8 | Tiempos, verificación y controles |
| Selección | 132 | 8 | Comparación de candidatos y política |
| Calibración | 120 | 8 | Incertidumbre y control de falsas admisiones |
| Mezcla | 144 | 10 | Tiempos cruzados con iluminación independiente |
| Habitual | 144 | 7 | Distribución sin forzar tiempos lentos |
| Final | 120 | 8 | Inicio igual y final diferente |
| Cámaras | 120 | 10 | Cambio de respuesta de color y curvas fuera de distribución |
| Señuelos | 120 | 6 | Sólo controles con perturbaciones de luz |

Se permiten datos de entrenamiento de rondas anteriores. No pasar al lector la referencia, semilla, identidad de escena, duración verdadera, pertenencia al grupo o al control, modelo de cámara o forma del simulador. Cada predicción debe poder reproducirse partiendo de un solo MP4. Si se decide iterar después del examen, se requieren otras escenas para el nuevo contraste.

## Pasos posteriores según resultados

* Si la sensibilidad a la fase tardía sigue baja, contrastar la información recuperable de pares con la de las observaciones ya reducidas. Concentrar el aprendizaje en las diferencias que se pierden en el procesamiento.
* Si fallan la estabilidad o la tasa de controles, aislar luces locales, cambios de escala, sombras y movimiento. Los cambios deben mejorar sobre datos nuevos.
* Para el iPhone, medir costo de decodificación, memoria, consumo y latencia de una implementación reducida frente al lector completo, conservando decisiones y tolerancias. Conservar el prototipo instalado hasta tener evidencia de equivalencia.
* Para grabaciones reales, separar por participante, dispositivo y sesión. Usar referencias temporales independientes, análisis ciego, controles y un conjunto reservado de personas nuevas. Conservar incertidumbre y abstención. La simulación no acredita utilidad clínica.

## Separación y responsables

Astra coordina los experimentos, implementa y audita las decisiones. La revisión de Fable 5.2 se limita a código y datos sintéticos. No se proporciona ninguna grabación privada.

Se programan 10.704 videos en 1.320 familias. Los 5.376 de desarrollo se separan en formación, selección y calibración. En los 5.328 de evaluación hay 3.408 recuperaciones y 1.920 controles. Entre las recuperaciones hay 1.668 lentas. Las semillas se comprueban frente a los generadores de las rondas 26 a 29. Los perfiles con inicio compartido emplean un reloj racional en desarrollo y una interpolación de Hermite en la evaluación. Se calcula un reloj a partir de los píxeles de cada archivo. La referencia del simulador se conserva solo para supervisar y evaluar.

La comparación con Capilar 29 comparte las observaciones espaciales para aislar las decisiones temporales y evitar duplicación de cálculo. Antes de aceptar una equivalencia se comprueba el recorrido original desde el archivo. El nuevo motor se evalúa también con su propia política de admisión, incluyendo los casos que el lector anterior rechazaba.

## Revisión conjunta antes de entrenar

Fable 5.2 observó que una pendiente pequeña puede originarse en la representación del color y también en el lector. Se añade un diagnóstico retrospectivo en los tríos 6, 7,5 y 9 s de la ronda 29. Comparar la señal media verde menos rojo en logaritmos antes y después de corregir exposición, proyectar las direcciones de movimiento y luz y codificar el tiempo. Medir orden y separación en escenas excluidas, con un filtro lineal entrenado solo en otras familias de este diagnóstico. No trasladar ningún peso ni umbral al nuevo lector. Las diferencias de ruido y la correlación entre parches impiden afirmar un techo universal de precisión a partir de esa prueba.

Se acepta su propuesta de comparar un ajuste con asíntota libre y un control en la tercera fila de la falange sin usar la cuarta para ese ajuste. Se contrastará el modelo físico con lectores temporales que vean también el color sin proyectar. Se mantienen como metas exploratorias de pendiente 0,8 sin foco añadido y 0,6 con foco. Se evaluarán en recuperaciones con inicio común. No son condiciones de selección sobre el examen.

La detección debe mejorar sobre el 6,14 % anterior y se persigue menos del 1 %. Se calibrará en negativos ajenos al entrenamiento agrupando por familia. Se medirán por separado la proporción observada y su incertidumbre, sin asumir que los controles emparentados sean independientes.

## Controles de repetibilidad y reglas de admisión

A petición de la segunda revisión de Fable se añaden 720 réplicas de las 720 señales de calibración. Cada réplica conserva todos los factores excepto la semilla del ruido y el identificador. No cuentan como otras personas, nuevas familias ni resultados de examen. El percentil 95 de los cambios absolutos entre las réplicas admitidas proporciona una referencia de repetibilidad. En el examen de inicio común se medirá la fracción de pares que cambia en el sentido correcto más que ese umbral.

Para la decisión primaria, fijar el umbral con los máximos de presencia en los controles de cada familia de calibración y exigir superar estrictamente el máximo de esos máximos. No usar los exámenes para relajar el umbral. También informar la frecuencia de familias con al menos un falso positivo y la cota unilateral binomial al 95 %. El umbral de referencia de menos del 1 % se informa tanto por clip como por familia. El cálculo por familia supone que sean independientes e intercambiables, hipótesis más fuerte en una mezcla de generadores. Comparar por separado los señuelos. La alta sensibilidad al cambio de duración y los intervalos de incertidumbre deben examinarse aunque la tasa de falsos positivos sea baja.

## Selección cerrada antes de calibrar

Se comparan tiempos obtenidos por cuatro redes (directa, tardía, local y con modificación del ritmo), dos de ellas con un énfasis adicional en la parte final o la distinción de controles. Cada una informa la media y la mediana de la distribución, el intervalo de mayor concentración y el área de la curva de supervivencia. Se compara con el ajuste de asíntota libre de diez familias, con y sin eliminación de direcciones de luz y movimiento y con un bosque sobre esos ajustes. Se admite que la combinación deje fuera el modelo físico. Se eligen estimador y detector por separado en Selección. Para los tiempos se penalizan el error absoluto y los errores de al menos 0,50 s, con igual peso de cortos y lentos. Para el detector se compara la sensibilidad a tasas bajas de falsos positivos. El umbral principal es un máximo de familia de Calibración. El segundo, más permisivo, usa el percentil 99 de los controles individuales de Calibración. El segundo es sólo un análisis de sensibilidad. Reportar por separado las decisiones forzadas a las mismas admisiones de la ronda anterior.

Las variantes posteriores a la apertura de etiquetas de examen no se pueden presentar como confirmatorias con esas escenas. Los contrastes secundarios y el análisis de subgrupos son exploratorios.

## Cierre del lector principal

La selección eligió el promedio de las cuatro medias de T90 y el cuartil inferior de las cuatro puntuaciones de presencia. Ninguno necesita los dos bosques sobre plantillas. Se omiten ambos en el recorrido individual. La dispersión para los intervalos usa el ancho central, la diferencia entre medias de lectores y la diferencia entre media y mediana. La calibración se hizo después de esta decisión. El contraste espacial explícito permanece como comparador de desarrollo. Se explorará además una red pequeña destilada, entrenada sólo en las observaciones de formación y sin intervenir en la elección principal.
