# Auditoría de Capilar 264–268

## Paquete portátil

El [panel](Panel.html) contiene sus datos y funciona sin servidor ni red. El paquete incluye predicciones, pesos de esta ronda, controles y cambios del código de iPhone. Para recalcular las tablas a partir de las decisiones registradas se necesita Python 3.12 y NumPy. Desde la raíz de la copia extraída ejecutar

```sh
python3 -B sello268.py
python3 -B comparar269.py
python3 -B auditoria269.py
python3 -B contraste269.py
python3 -B reconstruir269.py
python3 -B codificacion269.py
python3 -B curvas269.py
python3 -B continuidad/auditar.py
python3 -B continuidad/comprobar_deformacion.py
python3 -B captura/auditar268.py
python3 -B nube/auditar.py
python3 -B informe269.py
```

El sello comprueba la integridad del código, parámetros y pesos cerrados en el estudio. El repositorio completo comprueba además el sello anterior. Es una comparación por contenido. No certifica el origen de los archivos. El control del panel con Chrome y Playwright Core se ejecuta mediante `node comprobar.cjs`.

## Lector de investigación en el repositorio completo

La inferencia requiere los módulos y pesos previos, NumPy, SciPy, scikit-learn, PyTorch, OpenCV y FFmpeg disponibles en el entorno de Capilar. El paquete portátil omite las películas, la caché de perfiles, la configuración de nube y las versiones anteriores. Desde Research/Ciclos264 usar

```sh
. ./entorno.sh
python3 -B pruebas268.py
python3 -B lector268.py /ruta/a/video.mp4
```

La versión experimental rechaza una observación corta. Una salida sin cifra no asigna duración al relleno. Las pruebas de cámara del iPhone son una herramienta de investigación independiente y no incorporan el reloj 268 al uso habitual.

## Reproducción desde los bancos

La regeneración requiere en el equipo las campañas y perfiles históricos. Trabajar en una copia para conservar sello, lecturas y pesos originales.

1. Generar las retículas con `reticula264.py`. Reproducir el comparador de desarrollo con `desarrollo264.py`. El registro de entrenamiento de las ocho redes está en [nube](nube/README.md).
2. Entrenar las referencias en orden con `zonas266.py` y `cola266.py`. Evaluar las redes ya entrenadas con `evidencia268.py`. El ajuste elegido se obtiene con `calibrar268.py conservadora`. Las decisiones y sus límites están en [Selección](Seleccion.md). Reentrenar puede producir otros pesos. No reemplazar los originales ni abrir el examen para ajustarlos.
3. Seguir las [instrucciones del banco 269](banco/README.md) para crear examen y confirmación. Ejecutar `preparar269.py nuevo`. Con el sello intacto y una carpeta de salida vacía ejecutar `evaluar269.py archivo nuevo`. El programa coteja la identidad de los resultados previos y evita sobrescribir lecturas. Después se pueden ejecutar `comparar269.py`, `releer269.py`, `auditoria269.py` y `contraste269.py`.
4. Las ilustraciones y los contrastes posteriores se generan con `curvas269.py --generar`, `reconstruir269.py --generar` y `codificacion269.py --generar`. Este último requiere las cuatro variantes de menor compresión generadas con el programa [recodificar269.py](banco/recodificar269.py).
5. Para repetir los experimentos geométricos desde el repositorio usar `continuidad/probar.py exam /tmp/examen.npy`, `continuidad/comprobar_enlace.py /tmp/enlace.npy` y `continuidad/deformar.py /tmp/deformar.npy`. La serie original de desarrollo se obtuvo con la clase de inicial.py. Para correrla con el código actual se debe usar esa clase en lugar de la de identidad.py. La opción `continuidad/transferir.py --local /ruta/al/clip.mov` devuelve agregados de seguimiento. El protocolo del dispositivo se detalla en [Instrumento](captura/Instrumento.md).

En [Tomas.csv](Tomas.csv), un T90 programado vacío identifica un control. Cada columna de lector queda vacía cuando se abstiene. Los indicadores internos pueden existir aunque el lector se abstenga. Se comunica el primer motivo de rechazo según el orden de la regla, aunque puedan coincidir varios. El campo de residuo corresponde a la mediana de las medias del último segundo. La dispersión es la desviación absoluta mediana escalada. En zonas266.py el soporte de píxeles interviene como variable de entrada. Las tres salidas corresponden a cambio cromático relativo a la referencia, cambio sin restarla y residuo estimado.
