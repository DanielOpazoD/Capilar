# Cómo reproducir el estudio 293

## Entorno

Desde `Research/Ciclos288`, en el repositorio completo de Capilar, cargar el entorno antes de ejecutar un programa de la serie. El entorno local está en `build/r63/verificar/.venv`. Para usar otro intérprete científico, definir `CAPILAR_PYTHON` con una ruta absoluta antes de cargar el archivo. Se comprobaron Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, OpenCV 5.1.0, PyTorch 2.15.0, scikit-learn 1.10.0 y FFmpeg con libx264. Las aserciones deben estar activas.

```sh
source ./entorno.sh
"$P" -B ../Ciclos282/pruebas286.py --completo
"$P" -B sello292.py
"$P" -B pruebas292.py -v
```

El archivo de desarrollo de 286 contiene objetos de Python. Cargar únicamente la copia local de confianza. La parte de inferencia de los dos modelos nuevos usa matrices NumPy y comprueba el sello de las versiones anteriores. Un video individual requiere el repositorio, los pesos y el entorno científico.

```sh
"$P" -B lector292.py /ruta/al/video.mp4
```

El lector es experimental. Espera una toma con reposo visible, compresión y suficiente material hasta 9,9 segundos después del inicio de la retirada estimada. Mantiene la referencia al primer movimiento de retirada. Las curvas usan ventanas centradas de 0,5 a 9,75 s en pasos de 0,25 s. Las estimaciones son retrospectivas. Una abstención no permite asignar una duración.

## Recrear el estudio

Usar una copia de trabajo separada con los datos y modelos previos, incluyendo las campañas del desarrollo y las 49 series históricas. El paquete de esta ronda conserva las decisiones y el código nuevo. Los MP4 y la cadena histórica permanecen en el proyecto local.

1. Para reentrenar en una copia de experimentación, ejecutar `ajuste289.py`, `persistencia290.py` y `regla291.py` con el intérprete científico. Debe existir el directorio de trabajo `build/ciclos288`. El ajuste valida la paridad de las predicciones exportadas. El sello identifica los archivos originales, incluidos los pesos y la calibración. Para reproducir las cifras oficiales usar esos archivos.
2. Para reconstruir el examen desde cero, usar una copia con `build/ciclos288` y `Research/Ciclos288/lecturas` inicialmente vacíos. La preparación crea enlaces internos en el directorio de trabajo para conservar la estructura de los lectores previos. Los scripts reutilizan resultados intermedios si ya existen. Evitar mezclar ejecuciones de versiones diferentes.
3. Conservar los pesos, reglas y scripts sellados. El historial se contrasta contra 244 y 286 por identidad, emisión y tiempo. Las etiquetas se consultan después de calcular la salida en cada lote. Los informes de separación y calidad se calculan a posteriori.

```sh
bash generar.sh --workers 9
bash preparar.sh
"$P" -B evaluar293.py archivo
"$P" -B evaluar293.py examen confirmacion
"$P" -B luz293.py
"$P" -B auditar293.py
"$P" -B releer293.py
"$P" -B separacion293.py
"$P" -B informe293.py
```

Para volver a calcular las tablas a partir de decisiones exportadas basta con `informe293.py`, NumPy, `metricas287.py`, `Luz293.json` y la carpeta `lecturas`. En el repositorio el entorno coloca ese módulo en la ruta de importación.

En el CSV, un campo de referencia vacío indica un control. Las columnas de los lectores quedan vacías en las abstenciones. Las fechas internas se guardan antes del límite de presentación de 8 s. Las columnas de falange y halo son comprobaciones auxiliares. Un 10 en ellas señala ausencia de cruce. La propuesta y los márgenes internos se guardan solo en las filas que alcanzan la evaluación espacial. El margen regional se expresa en unidades del ruido estimado. El factor de contraste del simulador se adjunta solo para análisis.

En los archivos de lecturas el campo interno `movement` cuantifica la deriva logarítmica del cociente rojo/verde de las referencias. No mide desplazamiento geométrico. Las máscaras de color excluyen canales recortados y ponderan el registro. El soporte de color puede seguir siendo positivo con un registro local débil. La auditoría de calidad cuantifica esa diferencia.
