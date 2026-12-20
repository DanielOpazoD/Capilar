# Cómo auditar los ciclos 162–166

## Sin Google Cloud ni videos originales

Abrir [Panel.html](Panel.html) localmente. Las curvas representan descriptores del atlas. Cada ejemplo ilustra un caso y la tabla del examen incluye todas las tomas. Desde esta carpeta, con Python 3.12 y las aserciones habilitadas, ejecutar lo siguiente.

```sh
python3.12 -B sello166.py
python3.12 -B auditoria/pruebas.py
python3.12 -B pruebas167.py
python3.12 -B verificar167.py
python3.12 -B relectura167.py
python3.12 -B auditar162.py
python3.12 -B nube/auditar.py
```

«Cumple False» indica que falló al menos un criterio científico de promoción. Un error en la integridad de las lecturas interrumpe el programa. Para recalcular los contrastes, el desglose de errores y el panel a partir de los registros incluidos, ejecutar en una copia lo siguiente.

```sh
python3.12 -B contraste167.py
python3.12 -B fallos167.py
python3.12 -B tablas167.py
python3.12 -B analisis167.py
python3.12 -B comparacion167.py
python3.12 -B estabilidad167.py
python3.12 -B herencia167.py
python3.12 -B panel167.py
```

En el ZIP, Revision.txt identifica el commit local. Capilar-162.patch recoge los cambios de la app respecto de la versión previa. El paquete no contiene videos, capturas privadas, credenciales ni los motores de ciclos anteriores. Las referencias a otros ciclos y al proyecto Xcode completo se resuelven dentro del repositorio.

## Con el repositorio y las imágenes

La ejecución original usa macOS, Python con PyTorch, NumPy, OpenCV y las dependencias de los motores previos, además de FFmpeg con libx264 y libx264rgb. Para las pruebas de la cámara se requiere Xcode. El lector experimental se ejecuta en el Mac. Consultar la [guía de captura](captura/README.md) para los archivos .cap162.

```sh
cd Capilar/Research/Ciclos162
. ./entorno.sh
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas166.py
"$P" -B lector166.py /ruta/al/video.mp4
"$P" -B captura/importar162.py /ruta/a/la/toma.cap162 --lector 166
```

Para reproducir la generación de casos consultar [principal](simulador/README.md), [reto lento](reto/README.md) y [deriva](reto/Deriva.md). Los motores anteriores, sus pesos y las matrices de ciclos previos son dependencias del repositorio. Para repetir el entrenamiento consultar [nube](nube/README.md). La entrada banco164.npz se obtiene copiando sin cambios banco157.npz del ensayo anterior. La reproducción de la inferencia usa los pesos incluidos. Volver a entrenar puede alterar los pesos y requiere un examen nuevo.

Trabajar en una copia separada, preservando el sello y apartando antes las salidas de evaluación existentes. El programa evita sobrescribir lecturas. El guion lanzamiento167.sh creó el sello antes del primer examen y no se vuelve a ejecutar. Con los MP4 y perfiles regenerados en build/ciclos162 se usó esta secuencia lógica. La extracción anatómica espera a disponer de las 2.112 entradas.

```sh
(cd reto && . ./entorno.sh && cd .. && "$P" -B codec162.py)
"$P" -B extra162.py
python3.12 -B formatos162.py
"$P" -B explorar163.py
"$P" -B ejecutar167.py 167 deriva167 estres167 final
"$P" -B ejecutar167.py rgb0
"$P" -B regresion166.py
"$P" -B pares166.py
"$P" -B gemelos166.py
"$P" -B estres166.py
"$P" -B repetir167.py
"$P" -B incidente167.py
```

Al final, repetir los controles y el cálculo de tablas de la primera sección. La regresión requiere los casos históricos del 161 y la auditoría de los parámetros de codificación requiere también las parejas del 156.
