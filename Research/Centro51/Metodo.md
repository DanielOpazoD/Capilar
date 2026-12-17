# Cómo repetir la ronda 51

## Usar la entrega local

- **Explorar.html** incluye ocho ejemplos seleccionados del examen. Se pueden activar las marcas, recorrer el video desde la primera retirada y comparar las 22 combinaciones de relojes. La curva es contraste cromático relativo a la cola del tramo leído. La marca temporal de 51 se dibuja sobre el eje de la retirada verdadera del simulador. El número en segundos se calcula desde la retirada estimada por el lector.
- **Pares.html** incluye cuatro videos de dos manos. Los botones llevan al momento de la respuesta, al primer fotograma que difiere y al final. El porcentaje procede de la curva programada del simulador. Ambos visores funcionan sin conexión y conviene conservarlos en la misma carpeta.
- **Medir-51.command** en este Mac selecciona un video local si no se indica un archivo. No guarda el video. Se abstiene si no puede reproducir la emisión en una copia temporal truncada. Requiere el repositorio, el entorno de Python y FFmpeg locales. El análisis solo tiene fines de investigación.
- **Mediciones.csv**, **Combinaciones.csv**, **Subgrupos.csv** y **Errores.csv** permiten revisar las 2.880 decisiones, las medias simples de cada conjunto, los grupos solapados y las 173 cifras problemáticas del examen. Las filas de error incluyen 164 mediciones válidas fuera del margen y 9 falsos. El identificador del video enlaza los archivos sin incluir rutas personales.

El paquete conserva el código de esta ronda, cuatro archivos de pesos, tablas, visores y documentación. El motor depende de versiones previas de Capilar y sus artefactos locales. No se incluyen los bancos completos de MP4 ni las dependencias históricas de Python. Para restaurar la ronda, usar los árboles Research y build del paquete en la raíz del proyecto correspondiente. Las tablas JSON y los visores ya incluyen los resultados.

## Diseño

Astra dirigió la implementación y la decisión. Claude Fable 5.2 con esfuerzo máximo propuso contrastar el centro con un desplazamiento invertido y un punto ideal, y calcular un reloj con un anillo próximo. Gemini Neon con esfuerzo xhigh recomendó auditar la deriva en el marco del tejido, comprobar los recortes y repetir el veto de reposo con la nueva ubicación. Se les entregaron contexto técnico y resultados simulados. Sus propuestas son revisiones de diseño, no evaluaciones independientes del resultado final.

El banco contiene tres particiones nuevas y disjuntas, por mano. Se entrenó sobre 7.344 videos de 1.464 manos, incluidos 6.192 históricos y 1.152 nuevos. Los datos utilizables permitieron ajustar 1.134 correcciones, 2.577 objetivos temporales largos, 4.055 ejemplos para el veto y 2.577 tramos largos junto con 943 breves para las redes de cada sitio. El piloto contiene 96 manos nuevas. Se utilizaron además 2.904 videos históricos para estrés de desarrollo. Las 240 manos del examen se conservaron aparte. Ver [diseño](Plan.md) y [criterios](Decision.md).

El localizador calcula el déficit de color con 100 veces el logaritmo de los canales, combinando 0,45 G + B − 1,45 R respecto a la falange. En una búsqueda de 41 por 41 posiciones se ponderan tono, saturación, radio y estabilidad del rojo. Sobre la posición fija se leen 49 puntos de un disco de radio 0,38 veces el radio aparente del dedo y 153 referencias. Las muestras espaciales se solapan. El movimiento se representa con una semejanza 2D por cuadro y una alternativa de traslación. El registro es una estimación sobre los cuadros visibles y no reconstruye la deformación tridimensional de la piel.

El reloj de corrección y el reloj de tramo largo usan bosques de árboles extremadamente aleatorizados. Tres redes convolucionales por sitio aportan una sola estimación espaciotemporal. La red recibe series de color y momentos transversales, longitudinales y radiales. Se usa el reposo inicial solo para el veto, perturbando además rojo y azul. La dispersión interna y los intervalos técnicos heredados carecen de calibración para pacientes.

El protocolo se fijó en el commit b7f0844 y los pesos, reglas y prueba quedaron cerrados en 7132f60. Los recortes intermedios, los pares de errores y las comparaciones posteriores son análisis descriptivos. No modifican las decisiones del lector.

## Ejecución desde Research/Centro51

En el proyecto local, con los bancos generados de 48, 49 y 50 y sus pesos correspondientes, se puede usar el lanzador directamente.

```sh
./Medir-51.command /ruta/al/video.mp4
```

Para reproducir las tablas con los pesos fijados, seguir este orden. La generación y el análisis usan CPU y almacenamiento locales. El script de examen reutiliza resultados por mano cuando coincide el sello de la prueba. Para una repetición limpia puede usarse una copia separada del proyecto con los cuatro pesos en build/r51 y sin las cachés de la ronda 51.

```sh
set -e
source ./entorno.sh
shasum -a 256 -c codigo.sha256
export NCPU=5
"$PYTHON" banco51.py curso piloto examen
"$PYTHON" preparar51.py anteriores curso piloto desafio
"$PYTHON" extraer51.py anteriores curso piloto desafio
"$PYTHON" combinaciones51.py piloto desafio
"$PYTHON" explorar51.py
"$PYTHON" sitio51.py piloto
"$PYTHON" brillo51.py
"$PYTHON" falsacion51.py
"$PYTHON" evaluar51.py desafio piloto
"$PYTHON" examen51.py
"$PYTHON" prefijos51.py
"$PYTHON" resumen51.py
"$PYTHON" errores51.py
"$PYTHON" panel51.py
"$PYTHON" pares51.py
```

Para entrenar desde cero, usar una copia independiente. Ejecutar entrenar51.py y espacial51.py después de extraer51.py. El entrenamiento escribe los pesos y sus resúmenes SHA-256. Cualquier cambio debe tratarse como un candidato diferente. El examen histórico de 51 sirve para reproducción y no para atribuir generalización a otro ajuste.

Las pruebas de los dos visores usan Playwright Core y Chrome para Mac en modo sin conexión. K apunta al directorio de salida. Los dos programas generan archivos HTML autónomos a partir de plantillas.

```sh
export K="$(cd ../../../outputs/Capilar-51 && pwd)"
export NODE_PATH="$(cd ../../build/r46/check/node_modules && pwd)"
node panel51.cjs
node pares51.cjs
```
