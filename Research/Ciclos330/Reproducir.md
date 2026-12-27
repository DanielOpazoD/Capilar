# Cómo reproducir la evaluación

## Desde el ZIP

Abre **Capilar334.html** en Chrome o Safari. Las películas del ejemplo están dentro del HTML. El visor procesa localmente los resúmenes de Directa 334. La guía del teléfono se incluye como Directa334.md.

Para recalcular las tablas y el visor en una copia extraída, usa Python 3.12 con NumPy y las aserciones activadas. No se necesitan credenciales, conexión de red o GPU para este paso.

```bash
set -e
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for script in informe335.py demora335.py codecSenal330.py confirmar334.py balance335.py auditoria335.py panel335.py
do
  python3 -B "$script"
done
```

[Comparacion334R.csv](Comparacion334R.csv) es la tabla breve de la réplica. [Tomas335.csv](Tomas335.csv) incluye 51 744 filas y [TomasReplica.csv](TomasReplica.csv) otras 384. Una fecha interna puede corresponder a una salida sin lado definido. Una casilla de tiempo vacía representa abstención. El valor T vacío indica una detención sin cruce programado. Los formatos con igual sourceKey comparten escena. Cada métrica usa la mano como grupo de remuestreo, con 20 000 repeticiones para las comparaciones principales. El archivo histórico es una regresión con datos reutilizados. El sello de la réplica verifica los datos y el código previos. Si una versión numérica distinta modifica algún byte de Resultado335.json al regenerarlo, verifica confirmar334.py desde una copia recién extraída y compara los números por separado.

## Con el repositorio y los bancos locales

La app y las dependencias de campañas anteriores permanecen en el repositorio. El ZIP incluye los parámetros del modelo y las tablas de evaluación. No contiene los bancos completos de películas ni las cachés históricas. Para la captura sigue la guía del repositorio en iPhone/Directa334.md. El script iPhone/directa328.sh mantiene su nombre original.

Desde Research/Ciclos330 con el entorno local de Capilar instalado se puede verificar el lector y analizar una sola toma de investigación.

```bash
set -e
source ./entorno.sh
"$P" -B sello334.py
"$P" -B pruebas334.py
"$P" -B lector334r.py /ruta/local/video.mp4
```

Para reconstruir las entradas desde cero se requiere una copia de trabajo con directorios de salida vacíos, los simuladores históricos y FFmpeg. Los comandos de generación nativa son bash generar.sh, bash preparar.sh y luego entradas335.py. Para la comparación de formatos sigue [codec330.md](codec330.md). Para el reto sigue el encabezado de reto330.py y ejecuta entrada334.py. Genera la réplica con bash replica334.sh generar, bash replica334.sh perfiles y bash replica334.sh matriz, en ese orden.

Una vez disponibles las cachés anteriores y los pesos verificados, ejecuta desde el mismo entorno en una copia de trabajo.

```bash
"$P" -B archivo333.py
"$P" -B evaluar335.py frontera codec reto archivo
"$P" -B informe335.py --exportar
"$P" -B confirmar334.py --exportar
"$P" -B releer335.py
"$P" -B releer334r.py
```

La paridad se comprobó con 32 tomas del examen original y 70 de la réplica. Incluyen la falsa alarma original y las 53 lecturas de 334R en la réplica. Coincidieron el permiso de lectura y la decisión de lado. La discrepancia máxima temporal fue de 0,00000104 s en el primer grupo y 0,00000090 s en el segundo, por debajo del límite de 0,001 s.

Los pesos en nube/pesos proceden de las entradas descritas en nube/matrices.json, preparadas por banco330.py. El programa de entrenamiento se conserva en train330.py y nube/entrenar330.py. El segundo nivel se ajustó con calibrar334.py. La corrección retrospectiva se reproduce con respaldo334.py sobre el archivo histórico y se conserva en Respaldo334.json. Estos pasos de desarrollo pueden cambiar archivos sellados. No son necesarios para reproducir las tablas. La reserva 2.1.5 se mantuvo separada.
