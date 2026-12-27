# Cómo reproducir Capilar 72

Todos los comandos se ejecutan desde `Research/Espectro72`. Usar el Python del proyecto con PyTorch, NumPy, OpenCV y FFmpeg disponibles, y cargar el entorno con `. ./entorno.sh`. Las rutas intermedias están bajo `build/r72`. Los pesos, informes y las dos políticas se conservan en Git. Los MP4 y las tablas auxiliares se regeneran localmente. Los bancos anteriores deben existir para repetir la comparación histórica.

## Entrenamiento

El conjunto de 71 se vuelve a usar sin cambiar la partición. Se obtiene con `paquete71.py` en `Contrastes71` una vez generados los cuatro bancos de entrenamiento y verificación descritos en esa ronda. En esta ejecución se comprobó la huella SHA-256 de `build/r71/banco71.npz` y se copió a `build/r72/banco72.npz` junto a `entrada.json`. Solo hay seis matrices NumPy, dos juegos de tres. Cada observación contiene 38 ventanas por 13 posiciones con 24 valores. La red selecciona sus cinco, diez o quince columnas antes de transformarlas. Las otras dos matrices son las cinco etiquetas y los 28 objetivos por ventana. No enviar la carpeta de trabajo a la nube.

El contenedor se compiló con `Dockerfile.entrenamiento` como único archivo en el contexto de construcción. Se montaron solo `programa/banco72.npz`, `programa/entrenar72.py` y `programa/red72.py` como entradas del ejercicio en un depósito privado, en modo de solo lectura en `/estudio`. Ejecutar `python -B -u /estudio/programa/entrenar72.py`. El proyecto y depósito se pasan como `PILOTO_PROYECTO` y `PILOTO_SALIDA`, sin credenciales dentro del contenedor. El trabajador requiere lectura del depósito y creación de objetos limitada a `resultado/`, sin sobrescritura. La coordinación usa nueve marcas de disponibilidad y espera como máximo 110 segundos. Las tres tareas del grupo asignan sus bandas de acuerdo con `CLOUD_RUN_TASK_INDEX`.

| GRUPO | Región | Acelerador por tarea | CPU y RAM por tarea | Tareas simultáneas |
|---|---|---|---|---:|
| 0 | us-central1 | RTX PRO 6000 | 20 vCPU y 80 GiB | 3 |
| 1 | us-central1 | NVIDIA L4 | 4 vCPU y 16 GiB | 3 |
| 2 | us-east4 | NVIDIA L4 | 4 vCPU y 16 GiB | 3 |

Se usaron grupos sin redundancia zonal, sin reintentos, con un límite de 900 segundos por tarea. Las tres órdenes se enviaron en paralelo. Cada tarea realizó 3.000 pasos de 96 ejemplos. Los 2.592.000 ejemplos procesados incluyen repeticiones y aumentos de 4.032 videos. Se seleccionó el paso con menor pérdida de verificación entre los puntos comprobados. La ejecución de CUDA puede variar entre dispositivos y versiones. Para repetir exactamente la inferencia usar los pesos ya incluidos.

Las nueve tareas guardan pares `color0.json` y `color0.npz` hasta el índice 8. Se descargan a `build/r72/gpu`. En un espacio separado, `python pesos72.py` valida las huellas y archiva los modelos. No reemplazar los pesos cerrados si se quiere comparar otro entrenamiento. `python aislamiento72.py` reproduce las pruebas de aislamiento con el banco de 71. Se revisaron el gradiente de las entradas, el orden de los cuantiles, la lectura sola y por lote y la respuesta a sustituir todos los canales excluidos.

## Tiempos y coste

El intervalo de entrenamiento se obtuvo de las marcas de los propios procesos, desde el inicio de la primera optimización hasta el fin de la última, sincronizando CUDA. Las nueve coincidieron durante 26,28 s dentro de una ventana de 75,74 s. Los entrenamientos sumaron 503,27 segundos de GPU. El compilado duró 481,98 s. La ejecución más larga medida por el cliente incluyó la importación del contenedor y tardó 336 s. No se hizo una carrera controlada de los mismos nueve entrenamientos en tres GPU.

La estimación de US$1,44 de `Nube.json` usa el tiempo completo del cliente por grupo multiplicado por tres tareas y por la tarifa de GPU, CPU y memoria. Incluye la compilación. Es una aproximación conservadora para esos rubros. Transferencias, almacenamiento, impuestos, descuentos, moneda local y créditos aplicados requieren el detalle de facturación. Se verificó la eliminación de los tres trabajos, registro, objetos, depósito y cuentas temporales, así como la restauración de permisos y servicios. Los archivos privados de administración no se distribuyen.

Las tarifas y requisitos se consultaron en [Cloud Run](https://cloud.google.com/run/pricing), [Cloud Build](https://cloud.google.com/build/pricing) y la [guía de trabajos con GPU](https://cloud.google.com/run/docs/configuring/jobs/gpu).

## Pruebas locales

Usar las políticas y pesos de Git. Los programas de selección son un registro del experimento y rechazan sobrescribir el cierre. Para reconstruir los archivos de desarrollo hacen falta las extracciones de 71 y sus bancos anteriores.

```sh
. ./entorno.sh
python banco72.py piloto examen replica seguridad
python extraer72.py piloto examen replica seguridad
python referencia72.py examen replica
python perturbar72.py estres
python perturbar72.py reto
python lotes72.py dev
python lotes72.py examen
python evaluar72.py
python local72.py
python embudo72.py
python lotes_b72.py
python relectura_b72.py regresion
python confirmar72.py pintar
python confirmar72.py observar
python confirmar72.py previo
python confirmar72.py luces
python confirmar72.py datos
python lotes_b72.py --nuevas
python relectura_b72.py confirmacion
python gemelos72.py
python placebo72.py
python auditoria72.py
python informe72.py
```

`local72.py` reproduce el tamaño de lote de los extractores mediante copias de la misma película. En el Mac el seguimiento de 67 y la corrección de 68 utilizan MPS. Las redes posteriores permanecen en CPU. En una prueba anterior el recorrido íntegramente por CPU obtuvo una diferencia máxima de 0,0163 en la primera comparación fallida de los puntajes, superior a la tolerancia de 0,0015. Se conservó la tolerancia y se volvió a ejecutar con el dispositivo y la forma de los tensores del lote. No se declara equivalencia numérica entre dispositivos.

`LectorB72().analizar(ruta, previo=evento67)` permite investigar un video vertical 9∶16 con reloj de video válido y reposo antes de presionar. Si se omite el estado de 67, solo se ejecutan los lectores a partir de 69B. El informe de perturbaciones y los gemelos usan esta segunda modalidad en ambos brazos. La vía de servicio `medir` conserva la decisión previa.

## Diagnósticos opcionales

Después de generar ambas cohortes y los gemelos se puede repetir `python diagnostico72.py` y `python alternativa72.py`. La primera orden identifica en qué etapa se pierden recuperaciones. La segunda sustituye exclusivamente para los casos que perderían el acceso por contraste la relación señal-ruido del verde por la mediana de las otras tres señales de 70. Se mantienen los umbrales de 2,5 para acceder y 4 para pasar el segundo filtro. Son evaluaciones posteriores al cierre. No generan decisiones oficiales.

La propuesta de Gemini Neon de emparejar todos los casos con sobrepaso y la de Fable 5.2 de incluir una réplica placebo se documentan en [Intervenciones.md](Intervenciones.md). La eliminación del rebote conserva la misma secuencia de números aleatorios del sensor. El placebo cambia el generador de ruido únicamente después del T90 y conserva el rebote. La compresión se repite en cada película. Se exige que la huella SHA-256 de los fotogramas decodificados hasta el cruce sea idéntica en los tres brazos. El cambio del color del simulador puede afectar también a la exposición automática y al registro posteriores.

La extensión de investigación se mantiene inactiva. Los archivos de resultados se generan solo para los bancos simulados. No se incluye la reserva 2.1.5, material clínico ni el video personal de Daniel.

La prueba opcional `python transferencia72.py` usa scikit-learn 1.10.0 con `alpha=10.0` y guarda `Transferencia.json`. Compara la combinación aprendida al dejar fuera, por turno, cada una de siete fuentes de desarrollo. No modifica las decisiones de 72B.
