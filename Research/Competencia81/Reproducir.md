# Reproducción de Capilar 81

## Auditoría del paquete local

Abrir Panel.html con las cinco películas junto al archivo y el subdirectorio simulador presente. Las imágenes son sintéticas. Para auditar huellas y resultados sin GPU, conexión ni dependencias externas se necesita Python 3.11 o posterior.

```sh
python3 verificar81.py
python3 diagnostico/resumen_pareado.py
```

El ZIP contiene los archivos propios de esta ronda. El lector y la simulación completa dependen además del repositorio de investigación, los pesos anteriores, los bancos locales y el entorno científico. No incluye credenciales, videos personales ni el banco masivo de desarrollo. Una verificación aritmética no prueba validez clínica.

## Un archivo desconocido

Desde Research/Competencia81, activar el entorno de Python 3.12 del proyecto con PyTorch, OpenCV, NumPy, SciPy y scikit-learn. Se necesita FFmpeg para generar películas. El encuadre debe ser vertical 9∶16 y mostrar el pulpejo antes de comprimir. Para evaluar la vía nueva se necesitan diez segundos observables desde el comienzo de la retirada. No modificar los archivos sellados.

```sh
. ./entorno.sh
python -B pruebas81.py
python -B lector81.py Par1A.mp4 Par1B.mp4
```

El T90 es un intervalo en segundos. Retirada y emisión son posiciones temporales dentro de la película. El valor nulo indica abstención. La ejecución desde el lector es local.

## Repetir el estudio en una copia de trabajo

1. Para generar el banco de aprendizaje con los perfiles de rondas previas, ejecutar banco81.py. Para usar las redes ya entrenadas basta conservar pesos/, Entrenamiento.json y el sello. La [repetición opcional de pago](nube/Repetir.md) es independiente. Tras un entrenamiento nuevo se importan los resultados desde build/r81/gpu con inferir81.py. No reutilizar un sello previo para pesos diferentes.
2. Generar los grupos siguiendo las [instrucciones del simulador](simulador/README.md). Ejecutar sus scripts desde su propio directorio. Para los pasos restantes volver a Research/Competencia81 y usar su entorno. Las películas se guardan en build/r81. Las cachés deben regenerarse si cambian las fuentes de observación.
3. Ejecutar capturar81.py, inversion81.py y escuela81.py. Las extracciones pueden empezar antes de que termine la generación. El primer script espera los manifiestos por mano, el segundo espera el manifiesto de inversión y el tercero prepara además el comparador para las dos escuelas. No abrir métricas de prueba durante el desarrollo.
4. Ejecutar datos81.py --dev y datos81.py --red, después `python -B -c "from datos81 import infer; infer('ampliado')"`, selector81.py y politica81.py. Esto reconstruye los archivos de desarrollo y selecciona la política. Solo para un estudio nuevo, antes de examinar los resultados, sellar con sellar81.py en una carpeta sin sello. El mismo conjunto ya observado no es una reserva nueva.
5. Con el sello y los pesos válidos, ejecutar datos81.py --test, evaluar81.py, diagnostico/competir.py, revisar81.py y, cuando esté disponible el resumen pareado, panel81.py. El lector individual se contrasta con el cálculo por lotes sobre cada emisión y una abstención por grupo. La diferencia permitida es como máximo un cuadro a 30 fps. El análisis de parejas incluye solo los perfiles presentes de ambos lados. La tabla principal conserva todos los videos.
6. Después de crear el panel, ejecutar `python -B diagnostico/rebote.py` para reproducir la prueba exploratoria y la quinta película. Requiere los bancos de examen y un directorio build/r81/rebote libre. Conservar el registro Nube.json del entrenamiento. Ejecutar verificar81.py. El panel se comprueba mediante `node comprobar.cjs` con playwright-core y Chrome en macOS. No se requieren esos programas para abrirlo.

## Prueba adicional con y sin rebote

Con las redes y la política ya congeladas, desde Research/Competencia81 y usando el mismo entorno, ejecutar los siguientes comandos. Para crear el banco desde cero debe estar libre build/r81/pareado. El primer programa utiliza ocho procesos locales y lee cada MP4 desde el lector experimental. La exportación genera Lecturas.json y Pareado.json en diagnostico. Para volver a calcular solo las métricas desde el paquete basta ejecutar el segundo comando sin --export.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -B diagnostico/pareado.py
python -B diagnostico/resumen_pareado.py --export
python -B panel81.py
```
