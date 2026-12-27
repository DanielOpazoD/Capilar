# Método y reproducción de Capilar 52

## Probar el lector y los ejemplos

Abrir **Explorar.html** en la entrega local permite estudiar nueve casos y recorrer los fotogramas de cada lectura. **Pares.html** compara dos pares con el mismo inicio y desenlaces distintos. Los videos se integran en los HTML para abrirlos sin conexión. En el primero se representa el cambio del contraste óptico. En el segundo se conoce el porcentaje programado por el simulador. El sistema no recibe esa curva programada.

En el Mac del proyecto, **Medir-52.command** permite elegir un archivo o pasar su ruta como argumento. El programa calcula localmente, exige una duración máxima de 40 s y repite la lectura sobre una copia temporal que termina al emitir. Si hubo espera también exige reproducir la decisión anterior. El contenedor o el códec pueden impedir comprobar los recortes, en cuyo caso no se comunica la cifra. La versión con interfaz de investigación es independiente del binario distribuido de Capilar. Usar únicamente material autorizado.

El ZIP incluye la carpeta de lectura, el ejemplo, la ronda 52 y las dependencias del proyecto para inferencia. Los módulos externos, FFmpeg y las bibliotecas de Python se instalan por separado. En el entorno de prueba se usaron Python 3.12.16, PyTorch 2.15.0, OpenCV 5.1.0, NumPy 2.5.5, SciPy 1.18.1 y scikit-learn 1.10.0, con FFmpeg y ffprobe 9.1. Desde la raíz del ZIP extraído, con el entorno de Python activo en macOS, se puede lanzar el ejemplo.

```sh
PYTHON="$(command -v python3)" zsh outputs/Capilar-52/Medir-52.command outputs/Capilar-52/Ejemplo-simulado.mp4
```

En ese ejemplo de reanudación la primera decisión se aplaza y la segunda comunica alrededor de 4,41 s. El T90 del simulador es 4,59 s. Los tiempos se redondean al mostrarlos. El error se calcula antes del redondeo.

**Mediciones.csv** permite revisar todas las decisiones. **Errores.csv** filtra las cifras emitidas que no son aciertos. **Subgrupos.csv** separa duración, modalidad, movimiento, guante, otros dedos y propiedades de la cámara. **Relojes.csv** compara sobre el mismo subconjunto con cifra válida y combinación calculable. El candidato base es la cifra de 51 si existía o, en las nuevas, la media de sus relojes espacial y de bosque. La columna de cruce local describe un cambio relativo de contraste y sirve para analizar desacuerdos.

## Entradas, separación y control

El plan quedó en 4139930 y el lector, los pesos y las reglas se sellaron en 4f1956d. El comparador corresponde a 63ffa0d. Se usaron escenarios de generaciones anteriores como desarrollo, incluido el examen ya conocido de 51. Las manos de aprendizaje de 52, desarrollo histórico, piloto, examen y transferencia fueron disjuntas entre esos cinco conjuntos. Algunos componentes heredados ya conocían material histórico. La generalización se evalúa solo en las manos nuevas del examen y de transferencia. Ambos comparten familia de simulador.

| Conjunto | Manos | Videos | Con mapa | Observaciones del mapa |
|---|---:|---:|---:|---:|
| Entrenamiento histórico | 2.334 | 12.402 | 6.559 | 8.085 |
| Desarrollo histórico | 306 | 1.878 | 821 | 1.001 |
| Piloto nuevo | 64 | 768 | 249 | 303 |

Cada toma se trata de forma independiente. La primera observación se genera con el prefijo que termina en la oportunidad de respuesta de 50 o en el primer punto de control entre 9,8 y 10 s. El centro de blanqueamiento de 51 permanece fijo en las coordenadas del tejido. Se proyectan 49 puntos de la huella y 153 referencias mediante registro de contornos y una transformación plana de semejanza. Esta aproximación permite que el dedo se traslade, rote y cambie de escala. No garantiza capturar una deformación local de piel.

Se derivan 16 señales sobre 91 posiciones temporales interpoladas desde los fotogramas disponibles. Se comparan contrastes de logaritmo de color entre zonas, variaciones del rojo y de las referencias, cambio tras una meseta, ruido y movimiento. Los puntos vecinos y las muestras interpoladas están correlacionados. La caída tardía puede deberse a un cambio óptico. El cierre se contrasta con la concordancia de otras lecturas. El modelo sostiene una hipótesis sobre un fenómeno óptico y no observa directamente la perfusión sanguínea.

Se entrenan un bosque para el estado, dos relojes condicionales y un veto de reposo, además de dos redes temporales con semillas distintas. Estas redes estiman el estado, el tiempo por intervalos de 0,25 s, la presencia de una pausa y si el umbral ya se alcanzó. Solo se supervisa el tiempo con prefijos que tienen cruce. Las puntuaciones y la anchura de la predicción son características internas sin calibración clínica ni garantía de cobertura individual. En el paquete de investigación el campo interval de los eventos heredados conserva la dispersión del comparador y no debe usarse como intervalo de confianza de 52.

La segunda trayectoria se prepara por lotes cuando existe, con el mismo anclaje y sin modificar los fotogramas iniciales. La función request recibe únicamente la primera observación y la cifra previa. Solo una decisión explícita de esperar habilita el acceso a la segunda. Si no se dispone de ella, queda sin confirmar. La prueba reproduce cada decisión aplazada en el primer corte, cada emisión en su corte y la lectura sobre el video completo. El registro de la geometría real del simulador se consulta después de cerrar las decisiones.

## Reproducir en el repositorio completo

Se requieren las rondas previas, sus modelos, sus cachés de desarrollo y la instalación de Python local. La entrega compacta omite los bancos históricos y el entorno. Las rutas de trabajo parten de Research/Espera52. Para reproducir el examen se conservan los pesos y el archivo codigo.sha256. El contenido sintético ocupa varios gigabytes.

```sh
source ./entorno.sh
"$PYTHON" banco52.py
"$PYTHON" preparar52.py curso control piloto examen transferencia
"$PYTHON" datos52.py curso control piloto
"$PYTHON" explorar52.py
"$PYTHON" evaluar52.py control piloto
"$PYTHON" verificar52.py
"$PYTHON" examen52.py
"$PYTHON" gemelos52.py
"$PYTHON" sitio52.py
"$PYTHON" resumen52.py
"$PYTHON" errores52.py
"$PYTHON" prefijos52.py
"$PYTHON" coste52.py
"$PYTHON" panel52.py
"$PYTHON" pares52.py
export NODE_PATH="$(cd ../../build/r46/check/node_modules && pwd)"
node panel52.cjs
node pares52.cjs
"$PYTHON" placebo52.py
"$PYTHON" empaquetar52.py
"$PYTHON" comprobar_entrega52.py
```

Para estudiar un nuevo entrenamiento, usar otra copia independiente de los pesos sellados. Después de datos52.py se ejecutan entrenar52.py y secuencia52.py. Cada uno reescribe su modelo y su SHA-256. Otra versión requiere un nuevo cierre y otras manos para evaluarla. La repetición desde cero del ensayo de referencia se hace sin reutilizar las subcarpetas de resultados de build/r52.

## Rendimiento de cálculo

En un Mac con Apple M5 Max se alternó el orden de 51 y 52 en 48 MP4 simulados, uno por mano, con resolución horizontal de 108 a 180 píxeles y duración mediana de 14,33 s. Con modelos cargados y sin reutilizar las predicciones, las medianas fueron 0,828 y 0,827 s, los percentiles 90 fueron 1,066 y 1,121 s y los totales 39,20 y 41,26 s. No se incluye el arranque ni el segundo procesamiento del lanzador de comprobación. Esta medición no estima el tiempo en un iPhone o en video de alta resolución.

## Colaboración y prueba con imagen congelada

Astra dirigió la implementación, la evaluación y la elección. Se solicitaron revisiones de diseño a Gemini Neon con esfuerzo xhigh y Claude Fable 5.2 con esfuerzo máximo. Recibieron fragmentos técnicos y resultados simulados de la ronda anterior. Las respuestas originales están en la entrega local. Gemini recomendó separar las dos decisiones sobre la misma posición del tejido, buscar cambios tras una meseta y comprobar físicamente los recortes. Se incorporaron esos principios y se hizo explícita la incertidumbre del estado.

Fable respondió después del cierre del candidato. Advirtió que esperar hasta un instante fijo no resuelve por sí solo el problema y propuso comprobar qué pasaría si la imagen se quedara congelada. La lectura directa tras una segunda meseta y la decisión basada en un nuevo cambio de color quedan como alternativas para un ensayo posterior con manos nuevas. Los umbrales sugeridos por los revisores son hipótesis.

En la prueba suplementaria se conservaron todos los fotogramas originales hasta la primera decisión de esperar, reemplazando solo los posteriores por copias exactas del último cuadro. Se reescribieron con FFV1 sin pérdida y se verificaron todos los píxeles y las marcas de tiempo. Se repitió la inferencia con los pesos cerrados. La clasificación de acierto en la copia congelada requiere que el T90 real ya fuera visible antes de la sustitución. Los resultados de este ensayo adverso se mantienen separados de los exámenes.

```sh
"$PYTHON" placebo52.py
```

El lanzador local añade una comprobación de integridad antes de mostrar una cifra aplazada. Si desde la primera decisión hasta el corte todos los fotogramas coinciden con la última imagen de la primera lectura, se abstiene. Esta protección posterior al examen no modifica las reglas de candidato52.py ni las puntuaciones publicadas. Basta una diferencia de un píxel para superar este control específico. No detecta copias con ruido, recompresión o cambios ajenos al pulpejo.
