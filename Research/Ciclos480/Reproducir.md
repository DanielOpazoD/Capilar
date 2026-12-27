# Reproducción de Capilar 480–484

El [panel](Capilar484.html) y el [visor del centro](Trayectoria480.html) funcionan sin conexión. El archivo comprimido incluye observaciones sintéticas, resultados, programas de esta ronda, pesos y las dependencias históricas del cálculo agregado. Los MP4 de trabajo, credenciales, entornos de simulación y redes históricas completas quedan fuera del paquete.

## Recalcular resultados desde el paquete

Desde `Research/Ciclos480`, con Python 3.10 o posterior, NumPy y OpenCV, sin desactivar aserciones.

```bash
export PYTHONPATH=../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474
python3 -B metricas484.py
python3 -B verificar484.py
python3 -B fijo484.py
python3 -B pruebas484.py
python3 -B panel484.py
```

[Evaluacion484.jsonl](Evaluacion484.jsonl) contiene los 576 archivos iniciales. [Extra484.jsonl](Extra484.jsonl) y [Repeticion484.jsonl](Repeticion484.jsonl) contienen 288 cada uno. El cálculo reproduce [Verificacion484.json](Verificacion484.json) y [Seguimiento484.csv](Seguimiento484.csv). El primer grupo sirvió para revisar la política y es retrospectivo para 484R. Las dos confirmaciones son independientes del desarrollo de 484R dentro del mismo simulador. El ensayo de cobertura fija es posterior a todas.

En el CSV, `T` vacío denota control. Las columnas de motor vacías indican abstención y `>=8` indica prolongado sin cifra. `FP` cuenta emisiones en controles o antes del cruce. `Lado` marca un lado erróneo de 8 s. `Error` se expresa en segundos solo en las cifras evaluables. `Util` vale uno por acierto puntual con error menor de 0,5 s o por categoría prolongada correcta. Las tres codificaciones y los tres desenlaces comparten la mano `seed`. Los remuestreos conservan los nueve archivos de cada mano juntos en la evaluación global y sus tres recuperaciones juntas en la banda.

## Repetir en el repositorio completo

El análisis de archivos individuales requiere los motores anteriores, su cadena de sellos y el entorno científico local configurado en `entorno.sh`. Se comprueba el contenido de los pesos antes de usarlos. El lector es de investigación.

```bash
source ./entorno.sh
"$P" -B lector484.py --video /ruta/a/la/toma.mp4
"$P" -B lector484r.py --video /ruta/a/la/toma.mp4
```

Para regenerar el banco y las evaluaciones se necesitan FFmpeg, las dependencias del simulador y las cachés históricas de la serie. El script usa los pesos guardados y no crea recursos de pago. Trabajar en una copia separada si se cambia el codificador o el simulador. Las colisiones esperadas se verifican en la versión original. Las estimaciones anatómicas y sus mediciones de referencia se reconstruyen mediante los pasos de [Trayectoria480.md](Trayectoria480.md). [Banco484.md](Banco484.md) y [Oculto482.md](Oculto482.md) detallan las auditorías adicionales.

```bash
bash reproducir484.sh
source ./entorno.sh
"$P" -B -m unittest pruebas480 pruebas482 pruebas483 pruebasBanco484 pruebas484
node pruebasPanel484.cjs
```

La última prueba utiliza Playwright con Chromium instalado. Se verificaron 40 combinaciones del panel en dos anchos, el CSV y el vínculo al visor sin acceso a la red. [Paridad484.json](Paridad484.json) compara 41 archivos individuales y [Paridad484R.json](Paridad484R.json) otros 22. Las pruebas incluyen duplicados y decisiones cambiadas, por lo que su distribución de resultados no es una estimación de cobertura.

## Trazabilidad

[Sello484.json](Sello484.json) enlaza el plan inicial, los motores, el modelo y los pesos. [SelloRevision484.sha256](SelloRevision484.sha256) fija la decisión posterior, las reglas 484R y la repetición. Los sellos locales comprueban integridad de archivos. El contraste de tiempo a cobertura fija y las presentaciones se añadieron después.

[datos483.py](datos483.py) genera las matrices históricas, [train483.py](train483.py) define las cuatro familias y su función de pérdida, [nube/entrenar483.py](nube/entrenar483.py) organiza las tareas con PyTorch y [nube/matrices.json](nube/matrices.json) separa entrenamiento de verificación. Cada uno de los 16 archivos de pesos tiene un JSON con el identificador de entrada, identificador de pliegue, pérdida cada 50 pasos y huella SHA-256. El código de infraestructura privado y los permisos de nube no son necesarios para recalcular el informe.

Para generar el paquete de una revisión confirmada con Git, `bash empaquetar484.sh` exporta las rutas permitidas, prueba el ZIP, lo extrae en una carpeta temporal y vuelve a calcular el panel, las métricas, el análisis de cobertura fija y el CSV. Comprueba que los resultados son idénticos a los originales antes de copiar la carpeta de salida.
