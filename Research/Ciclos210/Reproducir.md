# Cómo reproducir los ciclos 210–214

[Informe](README.md) · [Protocolo](Protocolo.md) · [Panel](Panel.html)

## Comprobación sin videos ni GPU

Descomprimir el paquete completo. Abrir Panel.html junto a Cuadros.js para poder ver los fotogramas locales. El panel no necesita internet. Con Python 3.12 y NumPy, ejecutar desde la carpeta extraída sin desactivar las aserciones.

```sh
python3.12 -B sello214.py
python3.12 -B nube/auditar.py
python3.12 -B frontera/verificar210.py
python3.12 -B comparar215.py
python3.12 -B analizar215.py
python3.12 -B exportar215.py
python3.12 -B panel215.py
```

El sello cubre pesos, modelos, reglas, protocolo y evaluador primario. El remuestreo de manos puede presentar pequeñas diferencias numéricas entre versiones de las bibliotecas. Las comprobaciones pueden pasar mientras que la decisión de promoción sea negativa. Las comprobaciones del panel usan Chrome y Node con playwright-core mediante `node comprobar.cjs`.

## Lectura de una toma local

El ZIP contiene las novedades, pesos y datos para comprobar las estadísticas. Los lectores completos necesitan los pesos y las dependencias de las series anteriores en el repositorio de Capilar. Desde la raíz en el entorno local con Python 3.12, PyTorch, NumPy, SciPy, OpenCV y FFmpeg.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos210
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export PYTHONPATH="$PWD:$PWD/../Ciclos204:$PWD/../Ciclos198:$PWD/../Ciclos192:$PWD/../Ciclos186:$PWD/../Ciclos180:$PWD/../Ciclos174:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas214.py
"$P" -B lector214.py /ruta/al/video.mp4
(cd ../Ciclos198/registro && . ./entorno.sh && cd ../../Ciclos210 && "$P" -B revisar210.py /ruta/al/video.mp4)
```

La última orden también imprime los resultados de confirmación fija y adaptativa. La opción `--diagnostico` del lector 214 contiene propuestas rechazadas, que no deben interpretarse como cifras emitidas. El motor mantiene el filtro de trayectoria de archivo completo y necesita reposo previo, retirada identificable y observación posterior suficiente. No se estudió el uso clínico.

## Reconstrucción completa

Se precisan los bancos, perfiles de desarrollo y motores 174–208 en el repositorio y en build. Los scripts de este ciclo escriben en build/ciclos210. Trabajar en una copia separada para evitar sobrescribir resultados. La reproducción con pesos guardados no necesita nuevas ejecuciones de pago.

1. Usar como banco213.npz una copia idéntica del banco207.npz de ciclos204. [Entrenamiento en Google Cloud](nube/README.md) contiene la composición, verificaciones y costes. La rama por cierres se entrenó localmente con secuencia211.py y se calibró con confirmar211.py.
2. Con los pesos 213, ejecutar inferir213.py y ajustar214.py. La opción `--ensayo` usa las redes 207 como sustituto para comprobar la mecánica sin escribir una política. Verificar el [sello](Sello.json) antes de aplicar el lector. La opción de cierre está reservada a nuevas campañas. No reemplazar el sello de este examen.
3. Reproducir los [videos del 215](banco/README.md) y la [prueba de compresión](frontera/README.md). Generar los sensores históricos del banco con previo215.py. Desde el entorno anterior, extraer los registros por cierres y los cuadros para el panel.

```sh
(cd ../Ciclos198/registro && . ./entorno.sh && cd ../../Ciclos210 && "$P" -B registrar211.py)
"$P" -B cuadros215.py
```

4. Se requieren las matrices de los exámenes 203 y 209 y los archivos del 185. Ejecutar evaluar215.py en una copia sin Lecturas.json. A continuación ejecutar releer215.py y los verificadores del inicio. La lectura principal no necesita acceder al rastreador por cierres para decidir una cifra. La rama 211 usa un rastreador independiente y se contrasta por separado.
