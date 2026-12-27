# Uso y método de Capilar 60

## Para revisar una medición

Abre **Resultados.html** para consultar el examen y la réplica por separado, los recuentos por duración y contexto, y la tabla de once estimadores. Los cambios de filtro son retrospectivos. Solo el simulador aporta la referencia necesaria para identificar aciertos.

Abre **Explorar.html** sin instalar nada. Cada escena es una simulación seleccionada para mostrar un comportamiento concreto. La cuadrícula permite recorrer las 25 trayectorias del pulpejo. El naranja identifica el punto elegido. Activa «Malla 59» para superponer la posición que habría seguido el sistema anterior. Los cuadros proceden del mismo MP4 que se puntuó. Se muestran los instantes muestreados a partir de la retirada estimada. La barra reproduce retrospectivamente un análisis ya terminado. Los pesos de relojes corresponden a la visita completa.

La posición se expresa en píxeles del plano normalizado de 90 × 160. Cada zona abarca un parche, no un capilar individual. El contraste se obtiene después de comparar el color con la falange y de reducir el efecto de la iluminación. Sus unidades son relativas. El 90 % corresponde a la recuperación definida por el modelo óptico. El cero de la curva dibujada no es ese umbral.

Para una grabación propia autorizada usa la cara del pulpejo, deja 1–2 s de reposo antes de la compresión del protocolo y evita mover el dedo y el teléfono al retirar la presión. Graba al menos 10 s tras soltar, o 15 s si a los 5 s el color todavía no ha vuelto. El archivo puede durar hasta 40 s. Las decisiones del laboratorio terminan como máximo a 10 s desde la retirada estimada. Se puede rechazar una grabación más corta, un pulpejo mal localizado o una curva incompleta.

### Lector de investigación en Mac

Extrae el ZIP completo. La primera carga de bibliotecas puede tardar un minuto antes de mostrar el selector de archivo. Usa Python 3.12 con las versiones incluidas y FFmpeg con ffprobe en la ruta de búsqueda. Con uv, desde la carpeta que contiene Capilar y outputs, se puede preparar el entorno y ensayar los lanzadores.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r outputs/Capilar-60/requisitos.txt
zsh outputs/Capilar-60/Medir-60.command outputs/Capilar-60/Ejemplo-1.mp4
zsh outputs/Capilar-60/Perfil-60.command outputs/Capilar-60/Ejemplo-1.mp4
zsh outputs/Capilar-60/Revisar-60.command outputs/Capilar-60/Ejemplo-1.mp4
```

Sin argumentos, los lanzadores abren el selector de videos de macOS. Medir repite cada emisión y espera en un recorte físico del archivo. Comprueba que coincidan los tiempos y la ruta elegida. Un fracaso de esta comprobación impide entregar la cifra. Perfil guarda un CSV nuevo junto al video original. El archivo contiene 1.150 filas en las visitas con trayectoria disponible, con las coordenadas de la malla anterior y de cada punto seguido, los tiempos de las tres muestras, el apoyo estimado, los pesos de color y la señal local. Puede existir un perfil aunque se rechace la medición. Los programas analizan los archivos localmente. Un error de enfoque o de identidad del pulpejo sigue siendo posible.

**Revisar-60.command** genera, a petición del usuario, una revisión visual del archivo elegido. Guarda junto al original un HTML privado que contiene 46 fotogramas reducidos de la trayectoria y otros cuatro alrededor de la retirada. Si se ejecuta sin argumentos, avisa antes de elegir el video y abre el visor al terminar. El informe local muestra el resultado de Medir. Omite los tiempos internos de los relojes y no conoce el T90 real. Una abstención puede tener trayectoria revisable. Si falta un registro continuo no se crea el archivo. El HTML contiene imágenes del video. Evita compartirlo sin autorización.

Para ejecutar las pruebas de regresión desde la raíz extraída se usa el mismo entorno.

```sh
export PYTHON="$PWD/.venv/bin/python"
cd Capilar/Research/Trayectorias60
. ./entorno.sh
"$PYTHON" pruebas60.py -v
```

## Del video a la cifra

1. **Sitio e inicio.** Se hereda la hipótesis anatómica de 59, la localización del dedo comprimido y el primer movimiento visible de retirada del operador. Esa marca es un sustituto de la descarga física, que la cámara no mide. Si se eligió mal el dedo o el instante, las etapas siguientes pueden conservar el error.
2. **Marco común.** Para cada visita, se toman únicamente fotogramas disponibles hasta ella con suficiente apoyo del registro previo. Una referencia próxima a medio segundo antes del corte limita la acumulación de deriva. El canal rojo filtrado en dos escalas define hasta 480 sitios estructurales próximos al pulpejo. Se estima una transformación de traslación, giro, escala y ganancia en seis iteraciones robustas. No se usa la trayectoria verdadera de la cámara.
3. **Trayectoria por zona.** Un flujo Lucas–Kanade sobre textura local propone la posición de cada punto y regresa al ancla. El autovalor mínimo, el error del ciclo de ida y vuelta, la distancia al borde, los vecinos y el acuerdo con el contorno regulan cuánto desplazamiento aceptar. Los 25 puntos se pueden mover de manera distinta. La cuadrícula de comprobación y las 36 referencias de falange se mantienen como comparadores. La confianza de un punto es una heurística, no una probabilidad calibrada.
4. **Color.** Se muestrean 16 posiciones por parche y se usa la mediana de los tres fotogramas elegibles más próximos a cada uno de los 46 tiempos, desde 0,60 s hasta 0,14 s antes del corte. Las excursiones del rojo respecto a la falange y los vecinos reducen el aporte local. Se comparan las dos mitades de la falange, las diferencias logarítmicas de RGB, la región central, el borde y el gradiente espacial. El inicio del reloj no se desplaza al instante de la primera muestra visible. Cuando la cámara oculta el principio, esa parte queda inferida.
5. **Red temporal.** Se aplica una proyección compartida a cada instante, otra sobre los 46 tiempos de cada canal y una rama de contexto de los relojes anteriores. La fusión predice una distribución de 41 valores de error alrededor del reloj de partida en el intervalo de −3 a +3 s y, aparte, una puntuación de cruce. Esta última solo interviene en el permiso. Los extremos del soporte de la red son límites del modelo. Los dos tiempos propuestos son la mediana y el centro ponderado de ventanas con alta probabilidad de quedar dentro del margen de medio segundo.
6. **Confianza relativa.** Once propuestas incluyen dos referencias casi coincidentes de la ronda anterior, seis relojes históricos, la huella y dos resúmenes de la nueva red. No son once observaciones independientes. Los bosques aprenden para cada uno el error truncado y una aproximación suavizada a la probabilidad de quedar a menos de 0,50 s. Una puntuación alta y un error esperado bajo reciben más peso. Se reduce el peso inicial de las familias repetidas. La combinación se contrae hacia la cifra anterior, se corrige el sesgo y se limita el cambio a ±0,54 s. Ver politica60.py. Los pesos no significan que el resultado final tenga esa probabilidad de acierto.
7. **Permiso.** Estimar un tiempo interno no basta para publicarlo. Una nueva cifra exige un registro alineado, sin espera ni veto, una visita entre 9,8 y 10 s, tiempo estimado inferior a 5 s, concordancia de los mapas y límites de calidad. El reposo previo sirve como veto. Los tiempos de una visita previamente admitida solo se ajustan dentro del intervalo ya observado. Si no se confirma el cruce, la salida es una abstención. La falta de cifra no establece que el T90 supere 10 s.

## Diseño de las pruebas

- El desarrollo recupera 12.587 visitas de 2.276 manos de 55 a 59. Usamos cinco pliegues agrupados por mano, con alternancia de señales locales y comunes en el entrenamiento. Los modelos históricos y los ajustes sucesivos comparten bancos. Las cifras de desarrollo se usan para diseñar, no como estimación independiente de rendimiento.
- El piloto y ensayo suman 208 MP4 de veinte manos. El examen tiene 3.200 escenarios de 416 manos. La réplica añade 1.144 de otras 144 manos. Las muestras son independientes por semilla y comparten las leyes de un simulador. No son 560 voluntarios distintos. La serie límite incluye continuaciones incompatibles fuera de los diez segundos. Veintiocho controles tienen bytes idénticos a otro control de la misma mano. Se comprueba la igualdad de las respuestas y se cuentan también los contenidos únicos.
- Los motores se comparan sobre los mismos archivos. Una emisión válida requiere que el simulador haya cruzado antes de la decisión o en ese instante. Si aún no cruzó o nunca cruza en la ventana, emitir es falso. Una emisión válida con tiempo equivocado se registra como error. La cobertura es el número de válidas entre todos los cruces. El error absoluto medio se calcula entre las válidas. Los aciertos exigen un error estrictamente inferior a 0,50 s. La abstención queda dentro del denominador al calcular la fracción de todos los cruces resueltos con acierto.
- El intervalo de la diferencia se estima remuestreando manos completas con sus videos emparejados. La dispersión entre expertos, el apoyo espacial y la salida de la red no sustituyen un intervalo clínico calibrado. Cero falsos añadidos en una prueba finita no demuestra riesgo nulo.
- El primer ensayo espacial compara malla fija y deformación programada de un fotograma, con y sin cambios de color, brillo y desenfoque. El segundo contrasta con la transformación exacta de cámara en MP4, usando la misma posición en el ancla. La referencia geométrica permite auditar el movimiento relativo. No valida la identidad inicial del tejido ni la forma de la huella real.
- La selección sigue Plan.md y Decision.md. La evaluación por lotes produjo diferencias pequeñas de redondeo. Se repitió el cálculo desde cada archivo con el lector unitario, sin redondear antes de puntuar. Las reglas, el código y los pesos se identifican mediante SHA-256. Los archivos de esta entrega no permiten reconstruir los videos personales de nadie.

## Archivos y reproducción del desarrollo

El ZIP contiene los lectores, los pesos para inferencia, tres ejemplos simulados, el visor y los informes. El entrenamiento completo necesita las cachés históricas del proyecto, que quedan fuera del paquete. Desde Research/Trayectorias60 con el entorno cargado y esas cachés disponibles, el orden es el siguiente.

1. Lanzar banco60.py y previa60.py para la primera muestra. Generar y preparar aparte banco60b.py y previa60b.py. El sello y las semillas de cada generador evitan mezclar muestras.
2. Ejecutar historia60.py, extraer60.py y preparar60.py. Después distribucion60.py, fusion60.py y desarrollo60.py. Al reentrenar, emplear un espacio de trabajo independiente para conservar los pesos entregados. La reproducción numérica puede variar según el entorno.
3. Usar deformar60.py piloto y deformar60.py para la sensibilidad espacial. posicion60.py lateral requiere las escenas de lateral59.py. Historia-local.json documenta el primer seguidor, anterior a la incorporación del contorno.
4. Ejecutar examen60.py piloto y verificar60.py 60 piloto. Tras fijar la versión, ejecutar examen60.py e informe60.py elegir. Usar la clave de datos/Examen.json en verificar60.py y a continuación informe60.py. Repetir con examen60.py replica, verificar60.py seguido de la misma clave y replica, e informe60.py replica. posicion60.py evalúa el registro en el examen.
5. Para las pruebas de movimiento ejecutar estres60.py render y después estres60.py. material60.py invierte el movimiento de cámara y aplica el mapa de deformación del generador sobre los puntos estimados. posicion_conocida60.py hace la prueba opuesta. Invierte numéricamente el mapa para muestrear las posiciones conocidas y conserva la confianza original. Estas dos auditorías usan la geometría verdadera y quedan fuera del lector, la selección y el entrenamiento.
6. Ejecutar componentes60.py para aislar el movimiento residual y asignacion60.py para separar corrección y pesos. Esta última usa los pesos medios de las validaciones de desarrollo con trayectoria. El contraste con pesos intercambiados usa permutaciones circulares que excluyen la misma mano. Las diferencias principales usan 5.000 remuestreos de manos. La prueba exploratoria de pesos usa 4.000 y solo incluye manos de las 483 visitas de interés.
7. Ejecutar auditar60.py, barreras60.py y radiografia60.py para diagnósticos, coste60.py para el tiempo de inferencia y tabla60.py y panel60.py para los visores. Los archivos de comprobación panel60.cjs y tabla60.cjs usan Chrome y playwright-core sin conexión. controles60.py reproduce las doce pruebas negativas usando los ejemplos. pruebas60.py comprueba la entrega extraída. Elegido.csv y Replica.csv son los registros por caso. Relojes.csv contiene cálculos internos, incluso cuando se deniega la emisión.

Prototipo técnico de investigación. No se estableció equivalencia con la medición visual humana, el flujo microvascular ni el pronóstico de pacientes.
