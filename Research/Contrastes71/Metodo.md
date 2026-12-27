# Capilar 71 · Método y reproducción

## Pregunta que se pone a prueba

Se pide al modelo decidir, con un solo video del pulpejo, si la señal simulada recuperó el 90 % en el intervalo observado. Si emite, el tiempo informado debe partir del primer movimiento de retirada. Se estudian dos cuestiones distintas. Una es detectar el cruce sin atribuírselo a un control. La otra es estimar su tiempo con menos de 0,5 s de error absoluto. Un cruce real con un error mayor deteriora la precisión. Una cifra en un control o una emisión previa al cruce cuenta como falso positivo. Se conserva la cadena anterior 67 + 69B + 70C sin modificar sus decisiones.

## Intervenciones

Cada escena da seis archivos H.264 a 30 fotogramas por segundo. Los dos pares incluyen un cruce entre 6 y 7,5 s o entre 7,5 y 9,5 s y una detención. Se añaden una observación sin perfusión variable y una todavía activa. Los miembros de cada par parten de la misma anatomía, movimiento, cámara, textura y ruido. La exposición puede responder al cambio de la escena. Se comprueba la igualdad del prefijo antes de la divergencia en los cuadros reducidos usados por el rastreador.

La parada brusca fija la amplitud en el valor de corte. La suave pasa de una caída a una aproximación exponencial con derivada continua. El límite continuo de recuperación varía entre 80 y 89,99 %, con concentración cerca del 90 %. Entre los cruces se simulan recuperación habitual, límite del 90,4 al 99,2 % y rebote transitorio. En el último caso se resta al déficit un pulso de forma u² exp(2−2u) que solo comienza después del cruce. Es una hipótesis del generador. La presencia del pulso y el hecho de sobrepasar el reposo son variables distintas. Los controles de pulso óptico y el análisis sin rebote investigan un posible atajo.

## Qué llega a la red

- El lector de 69 localiza reposo, inicio de contacto y primera retirada visible en cuadros de 48 × 80. El rastreador de 67 recupera las posiciones del centro y dos anillos del pulpejo. La segunda pasada usa cuadros reescalados a 144 × 256, una ventana de reposo y 38 ventanas de 0,50 a 9,75 s. El lector exige datos hasta 9,90 s. No presupone que el tejido sea visible en el momento de retirada.
- Se realzan las líneas oscuras y el relieve en el canal rojo. Se usa flujo óptico de Lucas–Kanade desde el reposo y de vuelta, limitado por la coherencia del ciclo, la calidad y el desplazamiento. El algoritmo reduce el peso de coincidencias débiles. Un pliegue aporta una referencia de textura. No hay una etiqueta manual de pliegue.
- Las 13 zonas se contrastan con 8 referencias del anillo exterior y 15 de la falange. Cada vector de 24 componentes contiene los cambios RGB de la zona, anillo y falange, el cambio previo al registro, el RGB de reposo, confianza, desplazamiento y textura, dos cromaticidades logarítmicas, tres estimaciones de 68 y visibilidad. La cuantización a media precisión es igual en entrenamiento y en lectura individual.
- El profesor conoce el campo material del simulador, con las demoras espaciales y la huella de la compresión. La variable principal es el primer paso del déficit ponderado por 0,10. Aparte se estima el cambio de verde ideal a iluminación fija. El reposo precontacto proporciona contraste, nunca una sustitución automática de la meseta final. El color residual final es una media de centros a 9,25, 9,50 y 9,75 s. Se estima también el mínimo de las 38 muestras, que puede diferir del instante exacto del primer cruce.

## Aprendizaje y selección

Se mezclan 384 manos nuevas y 288 anteriores para entrenar, 64 y 48 para seleccionar el paso de cada red. La función de pérdida ignora trayectorias no legibles. Cada lote contiene doce familias de seis videos. La inferencia en cada red opera película a película con normalización por capa. Solo la función de pérdida accede a las otras películas para supervisar la recuperación, la detención y la respuesta nula. Para nulos y activos no se inventa un par positivo. El reloj solo recibe etiquetas de los cruces. La red emite cuantiles ordenados y estima curvas locales y globales con signo.

Las tres variantes difieren en el intervalo de comparación, en el tratamiento del color y en si reciben la reconstrucción previa de 68. Las capas temporales contemplan ventanas a izquierda y derecha dentro del período cerrado. Son reconstrucciones retrospectivas. La distancia a los escenarios reconstruidos entra en la puntuación de la red y en la regla de decisión. Ni el tamaño del lote ni el orden de los archivos identifican la clase durante la lectura.

Se calibran bandas con una puntuación por mano, el mayor error normalizado de sus videos observables, y el cuantil de orden techo de 0,90 por el número de manos más una. La banda temporal caracteriza el reloj condicional de la red, mientras la decisión adicional combina tres generaciones de relojes. El nivel nominal de una banda en el banco de ajuste no garantiza el error individual de una lectura aceptada. Se comparan anchuras, cobertura por video y por mano en conjuntos diferentes.

## Evaluación

Las dos pruebas nuevas mantienen 320 manos con 1.920 videos en total. Se preservan la mano, sus pares y los controles juntos para 5.000 remuestreos. En la comparación de contrafactuales cada predicción recibe una sola película y se evalúa a posteriori contra las otras, alineadas por sus respectivos inicios detectados. El rival simple es copiar la observación recibida. Se puntúa el verde de cámara nulo durante las 38 ventanas y el desenlace contrario en las últimas cinco. La distancia a cada escenario en la prueba de proximidad usa las últimas seis. La separación entre desenlaces muy cercanos puede ser menor que un nivel de cámara.

La prueba de registro mide posiciones visibles en píxeles de la imagen 144 × 256 con posiciones materiales nominales a los centros de ventana, y promedia primero por video. La deriva descuenta el sesgo medio de las tres ventanas centradas en 1, 1,25 y 1,50 s. El contraste por sustitución retira la corrección de la zona central y sus dos anillos internos, manteniendo las referencias exteriores. Es una intervención sobre entradas del modelo ya entrenado. Comparar versiones completas no identifica por sí solo el efecto aislado de cada modificación.

## Repetir desde el directorio Contrastes71

Usar el entorno de investigación con NumPy, OpenCV, PyTorch y FFmpeg con libx264. Se requieren los módulos, pesos y archivos de las rondas anteriores. Los MP4 sintéticos, cachés, paquetes de entrenamiento y archivos privados de operaciones no se incluyen en Git. No se precisa una cuenta de nube para leer los pesos ya entrenados.

```sh
. ./entorno.sh
python -B banco71.py piloto entrena verifica ajuste seguridad examen replica
python -B extraer71.py piloto entrena verifica 70-entrena 70-verifica ajuste seguridad examen replica
python -B paquete71.py
python -B referencia71.py
python -B historico71.py
python -B lotes71.py piloto ajuste seguridad prev-calibra prev-seguro prev-69-ajuste prev-69-limites
python -B adversos71.py
```

Para repetir el aprendizaje, colocar banco71.npz junto a entrenar71.py y red71.py en el contenedor PyTorch con CUDA. Ejecutar una tarea por índice 0, 1, 2 de CLOUD_RUN_TASK_INDEX con un destino privado PILOTO_SALIDA y PILOTO_PROYECTO. El programa solo escribe en el prefijo resultado y exige que los objetos de salida no existan. Comprobar los pesos, el registro y las firmas con paquete71.py --verificar en un directorio independiente antes de usar otra política. Se eligieron 20 vCPU, 80 GiB, una GPU por tarea, 900 s como máximo y cero reintentos. No hay garantía de igualdad bit a bit entre aceleradores.

La política entregada está cerrada. Para repetir su construcción desde cero, en una copia aparte sin Politica.json, usar seleccion71.py --cerrar antes de leer los resultados de examen. Para reproducir el examen con la configuración entregada se conserva Politica.json y se verifican sus firmas.

```sh
python -B lotes71.py examen replica prev-examen prev-replica prev-borde prev-escalera prev-69-examen prev-69-replica prev-69-serieA prev-69-serieB prev-68-examen prev-68-camara prev-68-desafio prev-68-otra prev-68-otra_camara prev-68-otro_giro
python -B evaluar71.py
python -B contraste71.py
python -B registro71.py
python -B controles71.py
python -B sensibilidad71.py
python -B auditar71.py
python -B dispositivos71.py --cpu
python -B dispositivos71.py
python -B trasplante71.py
python -B ambiguos71.py
python -B informe71.py
```

Lector71.analizar permite evaluar una ruta de video con el resultado previo opcional de 67. La ruta de servicio medir devuelve el resultado previo sin activar la extensión. Se mantiene sin cambios el lector Swift de producción.

### Paridad de los dispositivos

El lector del lote usa la GPU de Apple mediante MPS para los extractores de las rondas 67 y 68 y la CPU para las tres generaciones siguientes. En la primera ejecución de la prueba estricta en CPU la desviación de una puntuación llegó a 0,00259, por encima de la tolerancia de 0,0015. Cambiar solo el dispositivo todavía dejó una diferencia de 0,00180 en la curva alternativa de cámara. La prueba original se conserva en pruebas71.py. Ejecutarla directamente con el constructor de CPU contrasta dispositivos diferentes y puede fallar por ese motivo.

Para reproducir el lote en este Mac se usa LectorLocal71 de local71.py, que iguala dispositivo y tamaño de entrada de ambos extractores. Se repite seis veces el mismo video y solo se lee el primer resultado. Esta opción de referencia cuesta más cómputo. No hay acceso a sus hermanos. dispositivos71.py configura ese lector y ejecuta las mismas aserciones sin cambiar tolerancias, umbrales ni pesos. Se comprobaron 45 películas con corte exacto, sustitución de cuadros futuros y corte medio segundo antes. La diferencia máxima de tiempo para las siete mediciones añadidas fue inferior a una millonésima de segundo.

Se conservó además la vía individual en CPU. No cambió ninguna decisión de la extensión en 1.920 videos y las 13 propuestas difirieron como máximo en 0,00051 s. En 119 de 273 videos con puntuaciones comparables hubo alguna desviación mayor de 0,0015 en los valores internos. La máxima fue 0,236. Esta prueba no garantiza equivalencia en otros dispositivos o videos.
