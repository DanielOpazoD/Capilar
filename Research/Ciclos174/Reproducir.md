# Repetir y auditar la ronda

El panel se abre directamente en el navegador. El archivo ZIP contiene las lecturas, las redes de la ronda y las evaluaciones. No incluye credenciales, videos ni dependencias de las versiones previas. Los tiempos de laboratorio se guardan internamente sin truncar. El lector de investigación agrupa las fechas de 8 s en adelante.

## Desde el paquete, sin servicios de nube

Usar Python 3.12 con las aserciones activas. Las dos primeras comprobaciones solo necesitan la biblioteca estándar. Para la tercera y la regeneración del panel se requiere NumPy. Las pruebas de la red necesitan PyTorch.

```sh
python3.12 -B sello178.py
python3.12 -B nube/auditar.py
python3.12 -B metricas179.py
python3.12 -B panel.py
python3.12 -B pruebas176.py
python3.12 -B pruebas178.py
```

Si el equipo usa otra biblioteca de álgebra lineal, las últimas cifras decimales del remuestreo pueden cambiar. La verificación del panel necesita Node, playwright-core y Chrome. Se ejecuta con `node comprobar.cjs` en escritorio y móvil simulados sin conexión.

## Desde el repositorio completo

Usar una copia de investigación independiente y conservar la evaluación original. Las dependencias del lector incluyen el registro de la app, los lectores históricos, los materiales de simulación y el entorno de Capilar con NumPy, PyTorch, OpenCV y FFmpeg. El siguiente ejemplo parte del directorio Capilar en macOS.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos174
export PYTHONPATH="$PWD:$PYTHONPATH"
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B lector178.py /ruta/a/toma.mp4
```

Añadir `--diagnostico` para ver las estimaciones internas del modelo y la simulación de espera. El intervalo representa cuantiles de la distribución condicional del cruce, previo a la corrección puntual. El valor de espera se interpreta sobre los descriptores. El registro usa la toma completa.

## Replica del desarrollo y del examen

El entrenamiento [en Google Cloud](nube/README.md) y el [modelo físico](Fisica176.md) se pueden inspeccionar por separado. Para reproducir la inferencia bastan los pesos incluidos. El ajuste requiere los cuatro conjuntos históricos de desarrollo en build. Ejecutar por separado `inferencia174.py` con los argumentos `phys`, `old` y `net`, y luego `desarrollo178.py`. Esto genera una política. Para una réplica conservarla en una copia independiente y contrastarla contra la original. Un cambio de política o de pesos requiere un examen distinto.

La [guía del banco](banco/README.md) explica la generación de las manos. Tras verificar las entradas, se ejecuta `sello178.py --cerrar` solo en un experimento nuevo. Para repetir con los archivos originales conservar el sello y apartar de la copia las salidas anteriores, incluida Lecturas.json. Ejecutar `evaluar179.py`, `releer179.py` y `panel.py`. La puntuación supervisada se calcula después de que el lector haya producido las decisiones. El programa impide sobrescribir una evaluación existente.
