# Comprobación de Capilar 150–154

## Informe y paquete independiente

Abrir [Panel.html](Panel.html) en un navegador. La página funciona sin red. El botón de ejemplo elige la primera pareja con registro común en la que el RGB recupera una medición que H.264 CRF 27 pierde. Es una selección ilustrativa. Las cifras proceden del conjunto completo.

Desde esta carpeta, con Python 3.12 y sin la opción de desactivar aserciones, se pueden ejecutar los siguientes controles sin los videos.

```sh
python3.12 -B auditoria/pruebas.py
python3.12 -B pruebas155.py
python3.12 -B verificar155.py
python3.12 -B relectura155.py
python3.12 -B auditar150.py
python3.12 -B nube/auditar.py
```

La última línea de verificar155.py indica si pasó la regla de promoción. El resultado esperado es «Cumple False». Una discrepancia de datos interrumpe la ejecución. Los siguientes programas reconstruyen los documentos y los intervalos derivados.

```sh
python3.12 -B contraste155.py
python3.12 -B fallos155.py
python3.12 -B tablas155.py
python3.12 -B panel155.py
```

El paquete incluye el cambio de iOS en Capilar-151.patch y copias de las fuentes modificadas en iPhone. Las rutas relativas de documentación a otros ciclos se resuelven dentro del repositorio original.

## Reproducción desde el repositorio completo

Se necesitan los motores congelados de los ciclos anteriores, sus pesos y el entorno de Python con PyTorch, NumPy, OpenCV y las dependencias del simulador. La referencia del repositorio usa macOS, FFmpeg con libx264, libx264rgb y libx265, y Xcode para la prueba de cámara.

```sh
cd Capilar/Research/Ciclos150
. ./entorno.sh
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas154.py
"$P" -B lector154.py /ruta/al/video.mp4
bash captura/probar.sh
```

El lector es experimental y se ejecuta localmente. Para regenerar el banco, consultar [simulador](simulador/README.md) y [reto](reto/README.md). Para volver a entrenar, consultar [nube](nube/README.md). Se reutilizó el banco de 146 byte a byte. El archivo de pesos ya incluido permite omitir el entrenamiento.

La comprobación íntegra desde los MP4 se hace en una copia de trabajo aparte, conservando el sello y llevando a una carpeta separada las salidas de examen ya existentes. El lector impide sobrescribir lecturas. El sello inicial se creó con confirmar155.sh antes de abrir el examen. No se requiere volver a sellar para reproducirlo.

```sh
"$P" -B ejecutar155.py 155 deriva155 estres155 final
"$P" -B repetir155.py
"$P" -B estres154.py
"$P" -B optica155.py
(cd reto && . ./entorno.sh && cd .. && "$P" -B codec150.py)
"$P" -B extra150.py
"$P" -B fijo150.py
for variant in crf18 hevc10 rgb0; do "$P" -B ejecutar155.py "$variant"; done
"$P" -B parejas150.py
"$P" -B ausencias154.py
"$P" -B ruta150.py
"$P" -B panel155.py --preparar
```

Los perfiles temporales y MP4 se encuentran en build/ciclos150 del repositorio original. El ZIP contiene las trazas y los resúmenes que usa el panel. Los videos sintéticos y el entorno de desarrollo quedan fuera del ZIP. La recomputación de los perfiles puede variar con la versión de FFmpeg. Las pruebas del panel usan Playwright Core y Chrome.
