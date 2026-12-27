# Repetir las comprobaciones de Capilar 204–208

[Informe](README.md) · [Protocolo de decisión](Protocolo.md) · [Visor local](Panel.html)

## Paquete sin conexión

Tras descomprimir el archivo, abrir Panel.html. Con Python 3.12 y NumPy, sin desactivar las aserciones, se pueden verificar los resultados y reconstruir las tablas.

```sh
python3.12 -B sello208.py
python3.12 -B nube/auditar.py
python3.12 -B frontera/verificar.py
python3.12 -B huella209.py
python3.12 -B cierres209.py
python3.12 -B comparar209.py
python3.12 -B balance209.py
python3.12 -B motivos209.py
python3.12 -B cuantizacion209.py
python3.12 -B exportar209.py
python3.12 -B panel209.py
```

La igualdad numérica exacta de los remuestreos puede depender de la plataforma. El resultado de la decisión científica puede ser negativo aunque el código y los datos superen las comprobaciones. Las pruebas del panel usan Chrome y Node con playwright-core y se ejecutan con `node comprobar.cjs`.

## Lector individual experimental

El paquete conserva código, pesos nuevos, lecturas y distribuciones. No incluye videos, intermediarios grandes ni pesos históricos. Para analizar archivos hace falta el repositorio completo con los motores previos, FFmpeg, OpenCV, NumPy, SciPy y PyTorch. En el entorno local desde la raíz de Capilar se usa lo siguiente.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos204
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export PYTHONPATH="$PWD:$PWD/../Ciclos198:$PWD/../Ciclos192:$PWD/../Ciclos186:$PWD/../Ciclos180:$PWD/../Ciclos174:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas208.py
"$P" -B lector208.py /ruta/a/toma.mp4
```

La opción `--diagnostico` incluye una propuesta interna aunque el lector la haya rechazado. La única decisión es el campo 208, que puede ser nulo. El cálculo no controla la cámara ni determina la presión aplicada. Los tiempos de investigación se refieren a la retirada del operador. Desde 8 s se muestra la categoría superior.

## Reconstrucción completa en una copia de trabajo

1. Se requieren los perfiles y salidas de las series 180, 186, 192 y 198 en build. La serie nueva usa build/ciclos204. Ejecutar datos204.py para formar el banco auxiliar. [Entrenamiento](nube/README.md) detalla la ejecución de Google Cloud. Para inferir con los pesos guardados no se necesitan servicios de pago.
2. Ejecutar rasgos205.py, inferir207.py y ajustar208.py. La opción `--ensayo` de este último usa predicciones sustitutas y no escribe el ajuste. Verificar [el sello](Sello.json) y la política antes de leer el examen. La orden de cierre solo corresponde a una nueva campaña, nunca se debe reemplazar el sello publicado para probar otra política en este examen.
3. Reproducir el [banco de 240 manos](banco/README.md) y la [frontera de 64 manos](frontera/README.md). Ejecutar previo209.py una vez generados los manifiestos y relojes de los tres grupos. Para el control histórico se usan los videos y perfiles locales del 185 y 203.
4. Para comparar fotogramas ejecutar huella209.py con `--decodificar`. Para la rama temporal independiente ejecutar los siguientes comandos en el entorno anterior.

```sh
(cd ../Ciclos198/registro && . ./entorno.sh && cd ../../Ciclos204 && "$P" -B registrar209.py)
"$P" -B cierres209.py --procesar
```

5. Ejecutar evaluar209.py en una copia sin el archivo de resultados Lecturas.json. No se sobrescribe un examen ya abierto. Ejecutar releer209.py para el contraste directo con los MP4. Comparar después los informes mediante los comandos de verificación del paquete.

## Análisis posteriores

Para generar la comparación de redondeo y compresión, el siguiente comando vuelve a renderizar las 128 tomas de las posiciones 0 y 3 en una carpeta temporal. Se verifica la huella de cada MP4 antes de comparar los valores internos. Para releer el falso histórico y su gemelo ejecutar repetir203.py con los dos archivos del 203 disponibles localmente.

```sh
(cd frontera && . ./entorno.sh && "$P" -B ../cuantizacion209.py --generar)
"$P" -B repetir203.py
```

[La relectura directa de 110 videos](Relectura.json) y [el control histórico](Repeticion203.json) incluyen salidas de investigación. Balance y motivos se recomputan a partir de las lecturas. La identificación original del grupo de siete decisiones antiguas usa los resultados históricos del 203. El paquete conserva esas claves para poder repetir la comparación sin el repositorio completo.
