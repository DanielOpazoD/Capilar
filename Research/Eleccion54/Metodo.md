# Capilar 54 · Probar y reproducir

## Uso local

Abre **Explorar.html** en un navegador con reproducción MP4. Las nueve escenas simuladas funcionan sin conexión. En cada una hay entre uno y cinco instantes de decisión. Al mover la barra se inspeccionan los cuadros disponibles en ese corte. Los tiempos propuestos corresponden al corte completo. Las mallas muestran derivadas locales suavizadas con cuadros vecinos del mismo corte. En las secciones de espera o abstención, la comparación manual es hipotética y el resultado continúa pendiente o sin confirmar.

En macOS, **Medir-54.command** abre el selector de videos autorizados o admite una ruta. La extracción del ZIP debe conservar las dos carpetas principales. El lector requiere FFmpeg y ffprobe en el PATH y Python con las bibliotecas indicadas en requisitos.txt. Se probó en este Mac con Python 3.12. Desde la raíz extraída, con el entorno de Python preparado, se puede ejecutar lo siguiente.

```sh
shasum -a 256 -c archivos.sha256
PYTHON="$(command -v python3)" zsh outputs/Capilar-54/Medir-54.command outputs/Capilar-54/Ejemplo-simulado.mp4
```

En el ejemplo, el simulador programó 6,05 s. La retirada estimada ocurre a los 3,92 s del archivo. La lectura es de 6,32 s y se comunica a los 9,83 s desde la retirada. La grabación puede durar hasta 40 s. El programa se abstiene si la cifra no se reproduce al recortar el archivo. Algunos códecs y marcas de tiempo impiden la verificación.

## Aprendizaje y separación

- El [plan](Plan.md) deja las pruebas principales fuera de la selección. La primera emisión cronológica de 53 es la referencia. No se usaron la reserva 2.1.5, el examen 48C ni videos personales.
- Las redes de la malla anatómica usan 8.085 observaciones de 1.859 manos con mapa del curso de 52. La regresión auxiliar de fracción pendiente tiene etiqueta en 4.981 observaciones. Se verificó que las manos no se repiten con los dos grupos de aprendizaje del selector ni con el piloto de 54.
- Para elegir entre relojes se usaron 7.216 videos de 1.004 manos del material reciente y 5.334 videos de 658 manos del histórico auxiliar. En 9.449 observaciones había 6.885 con cruce ya ocurrido. Las comparaciones de entrenamiento se dividieron en cinco pliegues por mano. Se pondera menos el material auxiliar y las visitas repetidas. El piloto de 54 incluye 768 videos de otras 64 manos y se empleó en la elección de reglas.
- Los rasgos de inferencia incluyen solo imágenes y mediciones disponibles en la visita. La etiqueta del simulador, la escena y la identidad de la mano se reservan para entrenamiento y evaluación. Los indicadores de reposo no eligen el tiempo. Las puertas y la puntuación están en [Decision.md](Decision.md).
- Se recibieron revisiones técnicas de Claude Fable 5.2 con esfuerzo máximo y Gemini Neon con esfuerzo xhigh. Recibieron texto técnico, código y resultados simulados. El paquete de entrega local incluye ambas opiniones. Las decisiones y las pruebas son responsabilidad de esta implementación.

## Reproducción del laboratorio

El paquete de inferencia incluye código, pesos, el visor y resultados. Las simulaciones completas requieren los bancos locales previos de 52 y 53, los modelos de investigación heredados y el entorno de desarrollo. Ejecutar desde Capilar/Research/Eleccion54. Los comandos de entrenamiento regeneran pesos y manifiestos. Para repetir un examen sellado se conservan los originales y se omite el reentrenamiento.

```sh
source ./entorno.sh
"$PYTHON" banco54.py
"$PYTHON" preparar54.py
"$PYTHON" aprender54.py curso anteriores piloto
"$PYTHON" muestras54.py base curso anteriores piloto
"$PYTHON" comparar54.py
"$PYTHON" red54.py
"$PYTHON" huella54.py
"$PYTHON" contraste54.py
"$PYTHON" desarrollo54.py
```

La evaluación original queda separada de la corrección del orden. **leer54.py** y **orden54.py** son los puntos de entrada corregidos. Al reproducir, conservar también los manifiestos originales de los modelos. Si se vuelve a entrenar pueden cambiar los archivos binarios.

```sh
"$PYTHON" examen54.py piloto
"$PYTHON" verificar54.py piloto
"$PYTHON" examen54.py
"$PYTHON" orden54.py
"$PYTHON" placebo54.py
"$PYTHON" replica54.py
"$PYTHON" revisar54.py
"$PYTHON" resumen54.py replica
"$PYTHON" mapas54.py examen transferencia piloto principal variable
"$PYTHON" prueba_gradientes54.py
"$PYTHON" onda54.py
"$PYTHON" evaluar_onda54.py
"$PYTHON" secuencia54.py
"$PYTHON" desfase54.py
"$PYTHON" comparar_ondas54.py
"$PYTHON" ruido54.py
"$PYTHON" panel54.py
```

El visor se comprueba con panel54.cjs, Node, playwright-core y Chrome. El empaquetador entregar54.py parte del ZIP de 53 ya verificado. Los CSV conservan la identificación de cada simulación, el instante de decisión y los errores. La tabla de gradientes se refiere a modelos auxiliares. En Secuencias.csv, cada valor es la magnitud del caso con desfase menos la del control uniforme. En Ruido.csv es la señal del positivo menos la del control. En ambos, un valor positivo equivale a ordenar correctamente ese par. No mezclar estas filas con las del lector.
