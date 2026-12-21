# Reproducción de la serie 186–190

[Informe de resultados](README.md) · [Panel sin conexión](Panel.html) · [Diseño previo](Protocolo.md)

## Revisar los números del paquete

El ZIP contiene los modelos de esta serie, código y resultados. Descomprimir y abrir Panel.html desde la carpeta. Con Python 3.12 y NumPy, utilizar las aserciones predeterminadas.

```sh
python3.12 -B sello190.py
python3.12 -B nube/auditar.py
python3.12 -B comparar191.py
python3.12 -B auditar191.py
python3.12 -B bordes191.py
python3.12 -B exportar191.py
python3.12 -B panel191.py
```

El comparador lee las distribuciones sin redondear de Lecturas.json y las salidas de Regresion.json. El campo de criterios puede ser falso al reproducir correctamente una prueba que no superó los objetivos. Para verificar las simulaciones de incertidumbre con igualdad exacta usar la misma plataforma y biblioteca numérica. El panel se prueba con Chrome, Node y playwright-core mediante `node comprobar.cjs`.

## Analizar una toma en la copia de investigación

El lector completo necesita los módulos históricos del repositorio y sus pesos. El ZIP excluye videos, perfiles de entrenamiento, credenciales y entornos. El ejemplo usa el entorno macOS de investigación con PyTorch, NumPy, OpenCV y FFmpeg. Desde la raíz del repositorio, en una misma sesión de shell.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos186
export PYTHONPATH="$PWD:$PWD/../Ciclos180:$PWD/../Ciclos174:$PYTHONPATH"
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas190.py
"$P" -B lector190.py /ruta/a/toma.mp4
```

El modo `--diagnostico` muestra las estimaciones intermedias, incluidas fechas sin agrupar, únicamente para investigación. La lectura se efectúa sobre una película completa. Las ventanas intermedias de 125 ms se evalúan por separado en el reto lento. No forman parte de la regla de emisión del lector individual.

## Regenerar el experimento

Usar una copia de trabajo separada. Se requieren los perfiles y MP4 sintéticos de desarrollo de ciclos anteriores, incluidos los archivos locales de construcción de 174 y 180. El orden de los archivos del banco se comprueba por clave.

1. Ejecutar datos186.py. El archivo banco189.npz agrupa las campañas 125, 131, 137 y 143. Ver [procedencia del entrenamiento](Banco189.json) y [comprobaciones de Google Cloud](nube/README.md). Se pueden usar los ocho pesos guardados sin servicios externos.
2. Ejecutar inferir189.py y ajustar190.py. Los parámetros elegidos figuran en Politica.json. Un reentrenamiento o un cambio de parámetros requiere un nuevo banco independiente. El modo `--cerrar` de sello190.py está destinado a un protocolo nuevo y evita sobrescribir el sello existente.
3. La [generación del banco 191](banco/README.md) y la [extracción de ventanas](ventanas/README.md) generan entradas sin consultar el rendimiento. preparar191.py utiliza los MP4, las matrices de registro originales y las entradas del contraste histórico de 185. La carpeta de construcción es build/ciclos186.
4. En una copia sin salidas de examen y con el sello verificado ejecutar evaluar191.py y releer191.py. La primera orden genera lecturas y tablas. La segunda repite desde MP4 una selección fija de tomas más todos los rescates. Después ejecutar auditar191.py y panel191.py.
5. Para repetir la auditoría de adelantos de los descriptores, consultar banco/README.md. La identificación retrospectiva de la anatomía impide interpretar la predicción sobre prefijos de color como una validación del seguimiento en vivo.
