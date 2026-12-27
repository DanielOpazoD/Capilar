# Reproducir Capilar 216–220

[Informe](README.md) · [Protocolo](Protocolo.md) · [Panel](Panel.html)

## Estadísticas y visor

Descomprimir el paquete. Para revisar las cifras basta abrir Panel.html en el navegador, incluso sin conexión. Los CSV emplean separador de punto y coma y coma decimal. Las fechas internas se mantienen como números para medir el error incluso al superar el límite de visualización de 8 s.

Con Python 3.12 y NumPy, sin desactivar las aserciones, ejecutar en la carpeta extraída.

```sh
python3.12 -B sello220.py
python3.12 -B nube/auditar.py
python3.12 -B comparar221.py
python3.12 -B informe221.py
```

La verificación del sello en la carpeta exportada coteja la nueva generación de pesos, los programas y los criterios. En el repositorio también verifica los motores anteriores. El cálculo estadístico vuelve a generar las comparaciones a partir de cada fila. El remuestreo puede producir diferencias de redondeo con otras versiones numéricas. La decisión de avance es independiente de que se hayan reproducido bien los resultados. El control `node comprobar.cjs` usa Chrome y playwright-core para probar los filtros y contrastar las tablas con Resultado.json.

## Lector individual local

Los pesos históricos y programas de las generaciones previas se necesitan para leer MP4. Se utiliza Python 3.12 con PyTorch, NumPy, OpenCV y SciPy. El estudio de recodificación también usa FFmpeg. Desde la raíz del repositorio local, en una terminal nueva, usar lo siguiente.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos216
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export PYTHONPATH="$PWD:$PWD/../Ciclos210:$PWD/../Ciclos204:$PWD/../Ciclos198:$PWD/../Ciclos192:$PWD/../Ciclos186:$PWD/../Ciclos180:$PWD/../Ciclos174:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas220.py
"$P" -B lector220.py /ruta/al/video.mp4
"$P" -B lector220.py /ruta/al/video.mp4 --hasta 6
```

La última orden limita el análisis a los primeros seis segundos del archivo. El lector por cierres usa únicamente ventanas completas y conserva el primer anuncio. El lector retrospectivo exige los 9,9 s posteriores a la retirada y puede usar el resto del archivo para valorar la trayectoria. El análisis de movimiento sin reposo es un diagnóstico exploratorio. No completa una ventana con fotogramas inventados ni aporta por sí mismo un T90. Un video que empieza con el pulpejo cubierto puede carecer de la referencia necesaria.

## Reconstrucción desde los bancos

Las instrucciones siguientes requieren los bancos de desarrollo, vídeos simulados y pesos históricos en el repositorio y en build. El ZIP contiene el código de la ronda, sus pesos y las lecturas para recalcular las estadísticas, sin las grabaciones ni los modelos históricos completos. Trabajar en una copia separada, preservando los archivos originales y sus sellos. Para reproducir con los pesos incluidos se puede omitir la fase de entrenamiento de pago.

1. Consultar [entrenamiento](nube/README.md), [banco principal](banco/README.md) y [prueba de compresión](frontera/README.md). Los datos se almacenan en build/ciclos216. Para los cálculos históricos se necesitan también los bancos 185, 203, 209 y 215.
2. Ejecutar preparar217.py con los ocho pesos, luego rescate217.py y cierres219.py en desarrollo. El parámetro de ensayo de rescate217 usa los pesos antiguos únicamente para comprobar la interfaz. Las reglas de la corrida definitiva se guardan en Regla217.json y Cierres219.json.
3. En la reproducción completa se pueden verificar las huellas con sello220.py. La opción de creación de un sello solo admite una ruta nueva. Ejecutar prefijos219.py tras generar las tomas del banco y esperar los 768 registros. Para repetir los desgloses, retirar únicamente en la copia de trabajo las salidas N y R preexistentes, Prefijos.json y Resultado.json.
4. En la carpeta de la ronda, dentro del entorno anterior, ejecutar los programas en el siguiente orden.

```sh
for serie in 185 203 209 215 frontera fina fuerte 173 deriva estres
do
  "$P" -B evaluar221.py "$serie" || break
done
"$P" -B progresivo221.py
"$P" -B movimiento220.py
"$P" -B releer221.py
"$P" -B comparar221.py
"$P" -B informe221.py
```

La auditoría pública de reales220.py necesita la lista local previa del ciclo 156. Las recodificaciones son temporales. No se distribuyen originales públicos, material personal ni ubicaciones privadas en el informe.
