# Reproducción de Capilar 294–298

## Recalcular las tablas

El CSV incluye todas las decisiones y permite comprobar los resultados sin tarjetas gráficas. En el repositorio, desde `Research/Ciclos294`, ejecutar `python3 informe299.py` con NumPy instalado. En el ZIP, ejecutar el mismo comando en la carpeta que contiene `metricas287.py`. El informe se escribe en `Resultado299.json`.

La columna `T` está vacía para los controles. Las columnas de tiempo de cada lector están vacías cuando se abstiene. Los campos `original` de las copias son las lecturas de 298 antes de recodificar. Las fechas internas son anteriores al límite de presentación de 8 s. El campo `date` es una estimación auxiliar de las redes condicionada a que haya cruce. No se interpreta como una medición aceptada. `confidence` y `probed` son puntuaciones de la red antes y después de modificar el color. No son probabilidades clínicas calibradas.

## Ejecución en el repositorio completo

Se necesita el entorno científico de la serie 288 con Python 3.12, PyTorch, NumPy, SciPy, OpenCV, scikit-learn y FFmpeg con libx264, los pesos históricos y las rutas locales. Se puede configurar `CAPILAR_PYTHON` antes de cargar el entorno. Las aserciones deben permanecer activadas.

```sh
source ./entorno.sh
"$P" -B sello298.py
"$P" -B pruebas298.py -v
"$P" -B lector298.py /ruta/al/video.mp4
```

El lector usa la extracción histórica del pulpejo. Necesita reposo inicial, compresión visible y datos suficientes hasta 9,9 segundos desde el primer movimiento de retirada estimado. Utiliza observaciones futuras respecto del instante estimado del T90. Una abstención no permite asignar una duración.

## Desarrollo y examen

Los pesos guardados permiten ejecutar la inferencia sin reconstruir la imagen de entrenamiento. El programa `nube/preparar270.py` recompone el banco de perfiles a partir del material histórico local. El entrenamiento efectivo usó la [imagen de Google para PyTorch](https://docs.cloud.google.com/vertex-ai/docs/training/pre-built-containers) identificada por su digest en `nube/Nube.json`, con PyTorch 2.4.0 y CUDA 12.4. `nube/Dockerfile` corresponde al intento de compilación que se descartó. La función `train294.train` recibe el índice de 0 a 7, las parejas de tensores en los grupos `entrena` y `verifica` y el dispositivo. `nube/entrenar294.py` fue el punto de entrada para dos grupos de dos tareas de Cloud Run. Cada tarea entrenó dos réplicas. Los archivos JSON incluyen las semillas, la evolución de pérdida y el paso elegido. El límite de tiempo y los cálculos en GPU pueden producir diferencias al reentrenar.

Para revisar la decisión de desarrollo se requieren `build/ciclos282/dev.pkl` de confianza, las matrices de entrenamiento y las retículas históricas. Ejecutar `auditar297.py` y `regla298.py` en una copia de trabajo. Esta última escribe la calibración y recalcula `build/ciclos294/dev.npz`, que depende de los pesos y del código de extracción. Para un experimento distinto se debe usar otro directorio de trabajo y un sello nuevo.

Para repetir el banco se requieren los datos y programas de las rondas anteriores y una carpeta nueva para las cachés de 294. El ZIP es una entrega de esta ronda y depende del repositorio completo para procesar video.

```sh
source ./entorno.sh
bash generar.sh --workers 9
bash preparar.sh
"$P" -B optica299.py
"$P" -B evaluar299.py examen confirmacion frontera
"$P" -B evaluar299.py archivo
"$P" -B evaluar299.py copias
"$P" -B releer299.py
"$P" -B huella299.py
"$P" -B rechazo299.py
"$P" -B informe299.py --exportar
```

Se permite ejecutar el generador y la preparación en paralelo. Las perturbaciones en MP4 vuelven a pasar por el registro. El ensayo de imitación sobre los perfiles de 13 zonas es otro experimento y no representa una nueva grabación. El orden de parejas de la misma escena únicamente se usa para la auditoría.
