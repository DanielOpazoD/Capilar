# Uso local y reproducción de Capilar 58

## Explorar los videos

Abre **Explorar.html** en la carpeta de entrega. Incluye 30 videos en cinco grupos de tres desenlaces, con y sin reflejo. Funciona sin servidor ni internet. La opción 02 permite ver los falsos de la pausa al 89 %. Las curvas de porcentaje pertenecen al simulador. Las cuadrículas y los puntos provienen del registro de las imágenes. Los mapas se calculan retrospectivamente en la visita desde 9,8 s y las estimaciones al pie de las tarjetas son las decisiones finales del reloj de la primera prueba.

## Medir en el Mac

El lector de investigación **Medir-58.command** permite seleccionar un archivo autorizado. Utiliza 58B y vuelve a abrir un recorte físico de la grabación hasta el instante de la decisión para comprobar que puede repetirse. Una abstención deja el tiempo por determinar. El archivo completo admite hasta 40 s y el análisis de recuperación observa hasta 10 s tras la retirada estimada. El prototipo requiere que se vea el pulpejo de la persona examinada. El operador puede llevar guante. Conviene incluir 1 a 2 s iniciales de reposo, mantener el pulpejo centrado y registrar la retirada y los diez segundos siguientes con iluminación y cámara estables. Los cuadros ocultos, la pérdida de registro y el brillo pueden invalidar la lectura.

En el Mac de desarrollo se puede abrir el archivo de comandos en la carpeta de entrega. Para trasladarlo hay que extraer el ZIP completo. Necesita FFmpeg y ffprobe disponibles y un entorno Python compatible. Se probó en Apple Silicon con Python 3.12. Desde la raíz extraída se puede usar lo siguiente.

```sh
shasum -a 256 --status -c archivos.sha256
python3.12 -m venv .venv
.venv/bin/python -m pip install -r outputs/Capilar-58/requisitos.txt
zsh outputs/Capilar-58/Medir-58.command outputs/Capilar-58/Ejemplo-simulado.mp4
zsh outputs/Capilar-58/Medir-58.command outputs/Capilar-58/Adicional-58B.mp4
export PYTHON="$PWD/.venv/bin/python"
cd Capilar/Research/Final58
source ./entorno.sh
"$PYTHON" pruebas58.py -v
```

El ejemplo del reflejo se eligió deliberadamente por su mejora de tiempo. El segundo ejemplo es la única cifra recuperada en la réplica. Las pruebas unitarias y la lectura de los ejemplos no requieren los otros bancos. Los modelos de la carpeta Capilar/build se incluyen en el ZIP local, se verifican antes de leer y no se guardan en Git.

## Diseño y procedencia

Se usaron 50.100 ventanas históricas disponibles hasta 54, de 4.415 manos simuladas. Cada una de las dos arquitecturas de entrada entrenó dos redes con las mismas submuestras emparejadas, 30.004 y 30.114 ventanas respectivamente. Ambas comparten el diseño temporal con desplazamientos de 1, 2, 4 y 8 pasos. La pérdida conjunta incorpora instante de cruce, progreso, residuo, velocidad y contexto de adquisición. El reloj espacial agrega el campo de vecindad a la serie de media y contexto.

Se entrenaron los ajustes posteriores con 12.072 visitas comparables de 1.716 manos procedentes de los 18.080 videos históricos de 55 a 57. Se mantuvieron por mano cinco pliegues y se reutilizaron las predicciones de calibradores históricos fuera de pliegue cuando correspondía. Los pilotos de 24 manos de 58 fueron desarrollo. El comparador 57 incluye la revisión cronológica 8a3066f. Se verificaron los identificadores de mano, video y las huellas SHA-256 entre los dos exámenes.

Los códigos de modelo en Por-video.csv son 57, reloj, vigilancia y 58. La columna **reloj** corresponde al elegido en el examen inicial. **58** es la primera variante completa descartada. Las columnas de ruta y motivo y los listados Adicionales.csv y Falsos-positivos.csv describen esa primera variante completa. Replica.csv presenta las tres alternativas de la réplica, incluida **58B**, el lector final. T90 es la duración estimada y emisión es el tiempo hasta comunicarla desde la retirada simulada. En el lector local la emisión toma como referencia la retirada estimada. Una celda sin lectura se deja vacía.

## Repetir el laboratorio en el entorno de desarrollo

La reproducción completa requiere los bancos históricos y los datos locales de entrenamiento de las rondas anteriores. Esos archivos voluminosos no se distribuyen en el ZIP. Para repetir la selección con los pesos existentes, se conservan los archivos de huellas y se ejecutan los pasos de examen en un entorno con los recursos originales. Desde la carpeta Final58 se usa el siguiente orden.

```sh
source ./entorno.sh
"$PYTHON" banco58.py
"$PYTHON" previa58.py
"$PYTHON" examen58.py piloto ensayo
"$PYTHON" verificar58.py piloto ensayo
"$PYTHON" examen58.py
"$PYTHON" verificar58.py
"$PYTHON" resumen58.py final
"$PYTHON" auditar58.py
"$PYTHON" espacio58.py
"$PYTHON" banco58b.py
"$PYTHON" previa58b.py
"$PYTHON" examen58b.py
"$PYTHON" verificar58b.py
"$PYTHON" resumen58b.py final
"$PYTHON" control58.py
"$PYTHON" llegadas58.py
"$PYTHON" ejemplo58.py
"$PYTHON" adicional58.py
"$PYTHON" panel58.py
"$PYTHON" pruebas58.py -v
```

Para entrenar una versión nueva se trabaja en otra copia. El entrenamiento regenera los pesos y sus huellas. No se pueden reutilizar los resultados sellados de la versión anterior. Los comandos que se ejecutaron antes de congelar los modelos fueron los siguientes.

```sh
"$PYTHON" historico58.py
"$PYTHON" muestras58.py
"$PYTHON" campo58.py
for red in media58 campo58
do
  for indice in 0 1
  do
    "$PYTHON" red58.py "$red" "$indice"
  done
done
"$PYTHON" red58.py pack
"$PYTHON" ver58.py
"$PYTHON" ajustar58.py
"$PYTHON" entorno_cruce58.py
```

El ensayo original se identifica en codigo.sha256 y la ampliación en replica.sha256. El visor se prueba con Chrome, Node y playwright-core mediante panel58.cjs. El empaquetador entregar58.py parte del ZIP verificado de 57. El lector no se integró en las aplicaciones Swift. No usar estos prototipos en decisiones clínicas.
