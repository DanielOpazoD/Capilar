# Auditoría y reproducción

Para revisar las cifras del paquete descomprimido se requiere Python 3.11 o posterior, sin dependencias externas. El panel funciona sin conexión. Los informes y las tablas se pueden abrir por separado.

```sh
python3 verificar79.py
python3 panel79.py
```

La verificación revisa el sello de la ronda, las huellas de las 27 redes, los conteos, las horas de emisión y los errores para los diferentes lectores, los falsos por identidad, las fechas condicionales internas y las relecturas de MP4. Comprueba también el sello de 78 si se ejecuta en el repositorio. No es una demostración de eficacia clínica.

## Reproducción en el repositorio

Los lectores dependen de los módulos anteriores y los bancos de investigación locales. El paquete de esta ronda no incluye los videos, los bancos intermedios, credenciales ni el entorno Python. Se usó Python 3.12 con NumPy, PyTorch, OpenCV, SciPy, scikit-learn y FFmpeg. Usar una copia de trabajo para que las corridas nuevas no reemplacen los informes guardados.

Desde Research/Temporal79, con el intérprete del proyecto activado, ejecutar lo siguiente. El primer grupo no vuelve a entrenar ni usa la nube.

```sh
set -e
. ./entorno.sh
python -B pruebas79.py
python -B -c 'from examen79 import verify; verify()'
python -B lector79.py /ruta/al/video.mov
```

El lector de investigación acepta una película vertical local. La salida incluye el motivo de abstención o la cifra. Un candidato de movimiento aislado no autoriza un T90. El indicador de parche solo se produce cuando hay seguimiento y marcas de tiempo suficientes. Es un modelo de cámara experimental ajustado sobre tomas simuladas y puede equivocarse ante un códec desconocido.

## Bancos y aprendizaje

- Preparar el archivo sintético de 74 y los datos de desarrollo según la [ronda 78](../Observacion78/Reproducir.md). Para el examen principal seguir [banco79.md](banco79.md). Para la confirmación ejecutar `python -Bu confirmacion79.py crear` desde Temporal79 en una copia sin el directorio de la cohorte. Las dos carpetas de datos quedan en build/r78 por compatibilidad.
- Rehacer los cuatro brazos de cámara con las instrucciones de [camara79.md](camara79.md). Para reconstruir el clasificador de parches se ejecuta `python -B detalle79.py` en una copia antes de generar un sello nuevo.
- El [reentrenamiento de las 27 redes](nube/Repetir.md) tiene costo. Para reentrenar usar otra copia sin Sello.json de 79 y guardar los archivos de las tareas en build/r79/gpu. Ejecutar en orden `python -B inferir79.py`, `python -B datos79.py`, `python -B experto79.py` y `python -B examen79.py sellar`. La opción de desarrollo `--proxy` usa predicciones de 78 para comprobar el diseño y no participa en el sellado. Si solo se desean los intermedios de desarrollo para revisiones79.py, basta con datos79.py usando las redes entregadas.
- Usar los mismos pesos, sello y política en ambos exámenes. El código se detiene si cambian las huellas. El ciclo de revisión emplea una selección de MP4 originales y conserva la primera decisión histórica. Los controles de luz correlacionados se evalúan por lotes.

```sh
python -Bu examen79.py prueba
python -Bu releer79.py
python -Bu replicar79.py
python -Bu ventanas79.py camara
python -Bu ventanas79.py ventanas
python -Bu revisiones79.py
python -Bu contraste79.py
python -B verificar79.py
python -B panel79.py
```

El primer banco se rotula replica78 en los archivos por su generador. El segundo se llama confirmacion79. Las ventanas de observación se estudian en el primero. El análisis emparejado de precisión interna usa una observación lenta por mano con perfil. Las comparaciones de componentes son descriptivas y no se ajustan por multiplicidad.

## Pruebas posteriores

Para recrear las dos películas de ejemplo y los análisis exploratorios desde los bancos locales, ejecutar lo siguiente antes de generar el panel. Se copian dos MP4 sintéticos del banco y dos variantes de la prueba de rebote comprobando sus huellas. En el ZIP ya vienen junto al panel.

```sh
python -B combinado79.py
python -B directa79.py
python -B rebote79.py
python -B ejemplo79.py
python -B panel79.py
```

La variante exploratoria de un solo video se ejecuta con `python -B combinado79.py /ruta/al/video.mov`. Se distingue de 79 en que conserva toda emisión de 78. El análisis de rebote se hace sin aportarle una lectura previa al programa. Se vuelve a generar y decodificar el MP4 original para poder separar esta diferencia de ejecución del efecto de la intervención.
