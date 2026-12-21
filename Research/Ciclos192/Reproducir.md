# Revisión de Capilar 192–196

[Informe](README.md) · [Panel](Panel.html) · [Protocolo anterior al examen](Protocolo.md)

## Volver a calcular las tablas del paquete

Descomprimir y abrir Panel.html. No requiere red. Usar Python 3.12 con NumPy y las aserciones activadas. El comparador verifica la igualdad exacta del remuestreo con la biblioteca numérica de origen, que puede variar por plataforma. La indicación de que el protocolo falló es el resultado científico del examen.

```sh
python3.12 -B sello196.py
python3.12 -B nube/auditar.py
python3.12 -B continuo/Verificar.py
python3.12 -B comparar197.py
python3.12 -B diagnostico197.py
python3.12 -B auditar197.py
python3.12 -B evaluar_contraste197.py
python3.12 -B exportar197.py
python3.12 -B panel197.py
```

El sello abarca las reglas del examen, su cálculo y los ocho pesos. Se verifica también la cadena de versiones anteriores si se ejecuta dentro del repositorio. Los diagnósticos descriptivos y las intervenciones posteriores se incluyen aparte. El paquete contiene los nuevos pesos y salidas por video. Para limitar su tamaño excluye MP4, matrices intermedias, entornos y motores de generaciones anteriores. Para probar el visor con Chrome, Node y playwright-core usar `node comprobar.cjs`.

## Leer una toma en la copia completa de investigación

Desde la raíz de Capilar, con las dependencias de investigación del Mac, incluidas NumPy, PyTorch, SciPy, OpenCV y FFmpeg. Cambiar la ruta del intérprete si procede.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos192
export PYTHONPATH="$PWD:$PWD/../Ciclos186:$PWD/../Ciclos180:$PWD/../Ciclos174:$PYTHONPATH"
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas196.py
"$P" -B lector196.py /ruta/a/video.mp4
```

La salida de investigación emplea «Sin cifra» o el T90, agrupado desde 8 s. Con `--diagnostico` se conservan tiempos internos y variables auxiliares. Es un análisis retrospectivo de una grabación completa, con requisito de observación hasta 9,9 s después de la retirada estimada.

## Regenerar con las dependencias y los bancos locales

Utilizar una copia separada con los perfiles de desarrollo de 174, 180 y 186, atlas de texturas, modelos históricos y MP4 sintéticos del 185. La carpeta intermedia de esta serie es build/ciclos192. Para evaluar otros pesos se requiere otro examen.

1. Seguir [el diseño continuo](continuo/README.md) y [la preparación independiente del examen](banco/README.md). Ejecutar datos192.py para construir banco195.npz. Las huellas de entrenamiento y la auditoría de los ocho pesos se encuentran en [nube](nube/README.md). No es necesario abrir recursos remotos para verificar las predicciones guardadas.
2. Para replicar el ajuste, ejecutar curvas194.py, inferir195.py y ajustar196.py en orden. Comparar los archivos con [la política](Politica.json) y [el desarrollo](Desarrollo.json). El modo de cierre de sello196.py se reserva a un protocolo nuevo y evita sobrescribir el sello.
3. Ejecutar preparar197.py y preparar_extra.py con los MP4 y manifiestos correspondientes. Después de verificar el sello, ejecutar evaluar197.py en una copia sin salidas del examen y releer197.py. La [relectura](Relectura.json) cubre todos los rescates y una muestra predeterminada de resultados y abstenciones.
4. Para repetir el estudio de registro, usar origen197.py y prefijo_individual197.py con los archivos de banco/estres. La primera prueba necesita las dos películas. La segunda genera señales individuales sin intercambiar coordenadas. Usa como instante de corte la retirada estimada registrada y verifica esa retirada de nuevo en el prefijo. Las ventanas posteriores al corte se enmascaran.
5. Para el experimento adicional de contraste ejecutar, desde Ciclos192 y en una copia sin Contraste.json, los siguientes comandos. El generador usa ocho procesos locales. El comando final verifica los resultados sobre el paquete sin regenerar videos.

```sh
(cd continuo && . ./entorno.sh && cd .. && "$P" -B contraste197.py)
"$P" -B evaluar_contraste197.py --generar
"$P" -B evaluar_contraste197.py
```
