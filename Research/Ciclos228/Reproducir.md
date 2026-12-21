# Cómo repetir los resultados

El paquete contiene las decisiones, los pesos nuevos, la configuración congelada y los programas de esta ronda. La comprobación de tablas funciona sin videos ni datos privados. Para procesar videos desde cero se necesitan el repositorio Capilar completo con sus dependencias históricas y los archivos locales originales. No se incluyen imágenes reales en la entrega.

## Verificación en una carpeta independiente

Usar Python 3.12 y NumPy con las aserciones activas. Ejecutar desde la carpeta del paquete.

```sh
python3 -B sello232.py
python3 -B comparar233.py
python3 -B informe233.py
python3 -B nube/auditar.py
python3 -B tejido/auditar230.py
```

El segundo programa calcula las cifras desde las decisiones por archivo y comprueba los intervalos por mano. El tercero coteja el ensayo complementario y el panel. Para probar la interfaz en Chrome con Playwright Core disponible, ejecutar `node comprobar.cjs`. La tabla de tiempos usa el T90 interno para auditar errores de más de ocho segundos. La interfaz del lector muestra «≥8 s» desde ese límite.

## Repositorio y entorno local

```sh
cd Research/Ciclos228
. ./entorno.sh
P="$PWD/../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas232.py
"$P" -B tejido/pruebas230.py
"$P" -B banco/pruebas233.py
"$P" -B lector232.py "$VIDEO"
"$P" -B visor228.py "$VIDEO" "$DESTINO_HTML"
```

El visor requiere una retirada reconocible y un archivo de destino nuevo. Vincula el original de forma local, guarda trayectorias y valores de color y no genera una lectura del T90. Mantener esos archivos fuera de Git. Las herramientas usan NumPy, SciPy, OpenCV, scikit-learn, PyTorch y FFmpeg según la fase.

## Orden de ejecución del estudio

Trabajar sobre una copia separada y directorios de resultados nuevos. No volver a cerrar los sellos tras ver los resultados. Algunos programas crean archivos de salida exclusivamente si todavía no existen.

1. Para localización, ejecutar `estudio228.py --piloto`, verificar `sello228.py`, ejecutar `estudio228.py` con las películas disponibles, y luego `localizacion228.py` y `real228.py`. El recorte de la prueba usa la referencia para elegir el segmento que se entrega a ambos localizadores.
2. Consultar el [entrenamiento de redes](nube/README.md), el [seguimiento](tejido/README.md) y el [banco](banco/README.md). Para el desarrollo local, ejecutar `ruido231.py`, `preparar231.py` y `ajustar232.py`. El primer paso requiere los videos públicos del inventario anterior. Se parte de la matriz de desarrollo del 222 y de las redes 229 ya entrenadas. Los sellos de archivos registran identidad de contenido y por sí solos no certifican fechas.
3. Verificar el lector con `sello232.py`. Ejecutar `evaluar233.py` una vez por argumento entre 185, 203, 209, 215, 221, 227, deriva, estres y 173. Ejecutar `releer233.py` y `comparar233.py`. Los lotes antiguos se cotejan con las decisiones guardadas de cada comparador.
4. Para el análisis posterior, ejecutar `auditoria.py`, `sensibilidad.py` y `filtros.py`. En [Filtros.json](Filtros.json) cada fila contiene las recuperaciones y controles que sobreviven a todas las exigencias hasta esa fila, luego los que pasan solo esa exigencia entre los omitidos con geometría suficiente y finalmente los aciertos y errores de al menos un segundo que habrían quedado hasta allí.
5. El ensayo de [concordancia óptica](Puente.md) usa semillas y un sello propios. En la misma terminal del repositorio, con el entorno anterior cargado, ejecutar los comandos siguientes. El registro por lotes verifica las huellas de las 64 manos adicionales y reutiliza los comparadores del banco. Se vuelven a leer por separado todos los cambios de admisión entre lectores más una muestra sistemática.

```sh
(
  cd banco
  . ./entorno.sh
  export PYTHONPATH="$D:$PYTHONPATH"
  cd ..
  "$P" -Bu puente.py generar
  "$P" -Bu extra_lotes.py 173
  "$P" -Bu extra_lotes.py estres
)
"$P" -Bu extra_emitir.py
"$P" -B informe233.py
```
