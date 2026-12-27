# Comprobación de Capilar 156–160

## Informe y paquete independiente

Abrir [Panel.html](Panel.html) en un navegador. La página funciona sin red. El botón de ejemplo elige la primera pareja con registro común en la que el RGB recupera una medición que H.264 CRF 27 pierde, si existe esa discordancia. Es una selección ilustrativa. Las cifras proceden del conjunto completo.

Desde esta carpeta, con Python 3.12 y sin la opción de desactivar aserciones, se pueden ejecutar los siguientes controles sin los videos.

```sh
python3.12 -B auditoria/pruebas.py
python3.12 -B pruebas161.py
python3.12 -B verificar161.py
python3.12 -B relectura161.py
python3.12 -B auditar156.py
python3.12 -B nube/auditar.py
```

La última línea de verificar161.py indica si pasó la regla de promoción. «Cumple False» significa que se incumple al menos una condición científica. Una discrepancia de datos interrumpe la ejecución. Los siguientes programas reconstruyen los documentos y los intervalos derivados.

```sh
python3.12 -B contraste161.py
python3.12 -B fallos161.py
python3.12 -B tablas161.py
python3.12 -B huella161.py
python3.12 -B incidentes161.py
python3.12 -B panel161.py
```

El paquete incluye el cambio de iOS en Capilar-156.patch y copias de las fuentes modificadas en iPhone. Las rutas relativas de documentación a otros ciclos se resuelven dentro del repositorio original.

## Reproducción desde el repositorio completo

Se necesitan los motores congelados de los ciclos anteriores, sus pesos y el entorno de Python con PyTorch, NumPy, OpenCV y las dependencias del simulador. La referencia del repositorio usa macOS, FFmpeg con libx264, libx264rgb y libx265, y Xcode para la prueba de cámara.

```sh
cd Capilar/Research/Ciclos156
. ./entorno.sh
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas160.py
"$P" -B pruebasContorno.py
"$P" -B lector160.py /ruta/al/video.mp4
bash captura/probar.sh
```

El lector es experimental y se ejecuta localmente. Para regenerar el banco, consultar [simulador](simulador/README.md) y [reto](reto/README.md). Para volver a entrenar, consultar [nube](nube/README.md). El banco de entrenamiento añade parejas generadas en 150. El archivo de pesos ya incluido permite omitir el entrenamiento.

La comprobación íntegra desde los MP4 se hace en una copia de trabajo aparte, conservando el sello y llevando a una carpeta separada las salidas de examen ya existentes. El lector impide sobrescribir lecturas. El sello inicial se creó con confirmar161.sh antes de abrir el examen. No se requiere volver a sellar para reproducirlo.

```sh
"$P" -B ejecutar161.py 161 deriva161 estres161 final
"$P" -B repetir161.py
"$P" -B estres160.py
(cd reto && . ./entorno.sh && cd .. && "$P" -B codec156.py)
"$P" -B extra156.py
"$P" -B fijo158.py
"$P" -B atlas158.py
"$P" -B ejecutar161.py rgb0
"$P" -B pares158.py
```

Para la auditoría de material externo se necesitan las fuentes públicas locales ya existentes, sin redistribuir. La carpeta work es hermana de Capilar. Ejecutar en este orden para revisar la entrada y guardar únicamente estadísticas.

```sh
"$P" -B entradas156.py
"$P" -B encuadre160.py
python3.12 -B intervalos160.py
"$P" -B silueta160.py public sim final
```

Los perfiles temporales y MP4 se encuentran en build/ciclos156 del repositorio original. El ZIP contiene trazas y resúmenes del laboratorio, pesos de 157 y los cambios de iOS. Los videos, los motores previos y el entorno de desarrollo quedan fuera del ZIP. La recomputación de los perfiles puede variar con la versión de FFmpeg. Las pruebas del panel se ejecutan con Playwright Core, Chrome y Node mediante `node comprobar.cjs`.

Para repetir la selección de desarrollo se necesitan los bancos heredados de las rondas hasta 143 y los pesos anteriores. En una copia separada se ejecutan preparar157.py, el entrenamiento documentado en nube, pesos157.py, inferir157.py y elegir159.py. Ese paso modifica archivos sujetos al sello. Una repetición de entrenamiento con GPU puede producir pesos distintos y requeriría un nuevo examen independiente.
