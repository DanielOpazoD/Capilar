# Reproducción de Capilar 222–226

## Revisar sin conexión

Abrir [Panel.html](Panel.html). En la carpeta del paquete, Python 3.12 y NumPy permiten verificar el informe estadístico sin los videos ni los modelos de generaciones anteriores. Mantener las aserciones activas.

```sh
python3.12 -B sello226.py
python3.12 -B localizacion222.py
python3.12 -B contrastes.py
python3.12 -B comparar227.py
python3.12 -B confirmar.py
python3.12 -B informe227.py
python3.12 -B nube/auditar.py
python3.12 -B registro/auditar224.py
```

El archivo [Tomas.csv](Tomas.csv) contiene solo el examen nuevo. Los históricos se conservan en los JSON con prefijo R. [Controles.json](Controles.json) distingue coincidencias y falsos positivos nuevos frente a ambos lectores. Los archivos de simulación emplean el punto decimal. Los resultados por archivo conservan tiempos internos para poder calcular errores sin truncarlos a 8 s. En el navegador, las pruebas adicionales usan Chrome y playwright-core mediante `node comprobar.cjs`.

## Lector sobre archivos locales

Se requieren el repositorio completo, pesos históricos, Python 3.12 con PyTorch, NumPy, SciPy y OpenCV, y FFmpeg para la prueba de compresión. Desde la raíz de Capilar en el entorno del proyecto, ejecutar lo siguiente. Sustituir la ruta de ejemplo por un archivo local.

```sh
cd Research/Ciclos222
. ./entorno.sh
P="$PWD/../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas226.py
"$P" -B lector226.py /ruta/al/video.mov
"$P" -B revision222.py /ruta/al/video.mov /ruta/al/visor-local.html
"$P" -B fecha.py /ruta/al/video.mov
```

El primer lector prueba el candidato completo. El visor requiere un centro candidato. Escribe un HTML nuevo que enlaza al original por ruta relativa. No compartir este HTML privado. El último comando prueba la extensión de fecha con la decisión del 220. Son programas de investigación. El motor de las aplicaciones instaladas no se modifica.

## Repetir la investigación

Usar una copia aislada del árbol y conservar los artefactos congelados como referencia. Se necesitan los bancos históricos locales en build. El paquete de resultados carece de esos archivos y de los videos. La generación del [banco](banco/README.md) se ejecuta con `bash banco/repetir.sh`. Para las pruebas de [registro](registro/README.md) y [entrenamiento](nube/README.md) ver las respectivas notas. Los pesos exportados permiten repetir la inferencia local sin abrir recursos en Google Cloud.

1. Con el entorno cargado, `prueba222.py --desarrollo` reproduce el piloto. `prueba222.py` verifica el sello y evalúa el inicio bajo presión. `transferencia226.py` necesita la lista pública y sus copias locales de desarrollo.
2. Con los pesos de 223, `preparar225.py` crea los 7.605 perfiles de desarrollo. `ajustar226.py` selecciona la regla y `referencias225.py` realiza las intervenciones. Evitar sobrescribir las reglas selladas para comparar plataformas.
3. En una copia sin salidas N ni R del examen, `evaluar227.py` recibe sucesivamente 173, deriva, estres, 185, 203, 209, 215 y 221. `releer227.py` contrasta la ruta completa con las matrices precalculadas. `fallos227.py` repite los errores principales y sus pares directamente desde los MP4. Los programas de comparación e informe vuelven a calcular los resultados anteriores.
4. La extensión fechada después del examen se genera desde la carpeta banco con `. ./entorno.sh` y `"$P" -B ../adicional.py generar`. Para leerla, volver al entorno de Ciclos222 y ejecutar `"$P" -B adicional.py leer` y `"$P" -B confirmar.py`. Se conservan el sello inicial y el corregido. El primer intento cargó en un mismo proceso dos generadores que comparten funciones globales y se detuvo en una aserción del grupo. Se separaron sus procesos antes de ejecutar el lector sobre la muestra adicional. Se conservaron semillas, criterios y reglas.
