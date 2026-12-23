# Reproducción de Capilar 348–352

## Auditoría sin videos

En el directorio del ZIP, con Python 3.12 y NumPy, ejecutar los dos comandos siguientes. La primera orden vuelve a calcular [las métricas](Resultados352.json) y [las alarmas individuales](Alarmas352.csv). La segunda reconstruye [el laboratorio](Capilar352.html), que también se puede abrir sin instalar nada y sin conexión.

```bash
python3 -B pruebas352.py
python3 -B panel352.py
```

La prueba portátil comprueba las huellas locales del [sello](Sello352.json), los límites de tiempo, los tamaños de los bancos, la colisión de imágenes, la paridad y la aritmética de las tablas. Usa las predicciones ya obtenidas. Para ejecutar la inferencia y comprobar los sellos de las generaciones anteriores se necesita el repositorio completo.

## Identificadores y tiempos

- Cada fila de [Examen](Examen352.csv) y [Réplica](Replica352.csv) representa un archivo. `seed` identifica la mano sintética. `key` es su identificador opaco de video y `sha` la huella del archivo. `slot` recorre la primera duración, la segunda, la detención y el control sin respuesta. Las primeras tres condiciones se repiten a dos intensidades. Los pares comparten mano y cámara.
- `start` es el tiempo absoluto de retirada programado, `T` los segundos desde allí hasta que el déficit latente cae a 0,10 o menos. Un campo vacío en `T` representa ausencia de cruce. `limit` es la fracción recuperada en la detención. `stratum` es el estrato de la primera duración. Los análisis por tiempo se reagrupan por el valor de `T` de cada recuperación.
- `valid` en la tabla indica si se consiguió el perfil óptico. `supported` indica respaldo suficiente para considerar la mezcla. `eligible` agrega exigencias para una posible admisión. La columna `weight` mide cuánto aporta el reloj 350 a la corrección de una lectura de 334R. Un peso de cero preserva el tiempo anterior.
- Las columnas `obs_` describen el seguimiento, la amplitud, el ruido y la evidencia. `obs_start` es el inicio detectado. Las columnas `net_` corresponden a relojes internos condicionados a que el evento ocurra. Por sí solos estos tiempos no constituyen lecturas válidas. La evidencia y la dispersión de las redes carecen de calibración clínica.
- Los prefijos `base`, `mezcla`, `filtro` y `amplio` identifican los lectores. `_t` vacío significa abstención. `_side` toma −1 por debajo de 8 s, 0 si hay duda y 1 a partir de 8 s. Se conservan segundos completos para medir el error en simulación, incluso donde la presentación se limita a ≥8 s.
- `_at` es una marca absoluta de auditoría. Para una lectura heredada se conserva la marca histórica de 334R, para una incorporación se usa la retirada estimada más 9,9 s. Si precede al cruce programado se cuenta una anticipación. Este lector requiere el video terminado. Las marcas de auditoría no acreditan disponibilidad en vivo.
- En los resúmenes, `valid` cuenta lecturas sobre recuperaciones ya alcanzadas en la marca de auditoría. `hit` exige además error absoluto <0,5 s y `joint` exige también lado correcto. `false` suma controles admitidos y anticipaciones. Los errores de lado se evalúan aparte. El remuestreo conserva las siete variantes de cada identidad y estratifica por familia y duración primaria.
- En [curvas del examen](ExamenCurvas352.json) y [de la réplica](ReplicaCurvas352.json) cada serie se ordena de 0,5 a 9,75 s con paso 0,25 s. `zona` tiene 13 trayectorias. `verdad` se realinea al inicio detectado para el gráfico. `perfil` representa el coste de cada posible T90. El [control óptico](Optica348.csv) se calcula sin cámara. El [caso de compresión](Caso348.json) se repite a partir de RGB idéntico para cada nivel de calidad, cambiando solo CRF.

## Reproducir desde los videos simulados

Se usó un Mac con Apple M5 Max, Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, PyTorch 2.15.0 en CPU, OpenCV 5.1.0 y FFmpeg 9.1. Cambiar de codificador o versión puede cambiar las huellas y los resultados. El entorno admite `CAPILAR_PYTHON` para indicar el ejecutable. Se requieren los modelos históricos de Capilar y los perfiles de `build/ciclos342/fotos` del archivo, examen y réplica. La [reproducción de 342–346](../Ciclos342/Reproducir.md) describe cómo generarlos, incluida la serie adicional de 160 videos.

Desde `Research/Ciclos348` en el repositorio con los modelos suministrados y un directorio de compilación independiente para esta serie, se pueden ejecutar los pasos secuencialmente. En la ejecución original se solaparon generación y extracción.

```bash
set -e
source ./entorno.sh
"$P" -B -c 'from lector352 import verify; verify()'
bash escena.sh examen ajuste cal replica
"$P" -Bu capturar348.py base 10 examen replica
"$P" -Bu capturar348.py fotos 5 ajuste cal examen replica
"$P" -Bu auditar348.py
bash optica348.sh
bash caso348.sh
"$P" -Bu perfiles349.py desarrollo regresion adicional ajuste cal examen replica
"$P" -Bu lineal350.py
"$P" -Bu pruebas350.py
"$P" -Bu pruebas351.py
"$P" -Bu examinar352.py
"$P" -Bu paridad352.py
bash inversa352.sh
"$P" -Bu repetir352.py
"$P" -Bu pruebas352.py
"$P" -Bu panel352.py
```

Las dos órdenes que siguen a la paridad corresponden a la repetición exploratoria de 112 videos. [SinRampa352.csv](SinRampa352.csv) conserva las huellas antes y después y distingue las rutas de decisión. Los números con el sufijo `Original` provienen de la réplica. En [Diagnostico352.json](Diagnostico352.json) se incluyen los motivos de rechazo por etapa, la prueba de luz y los diagnósticos de pendiente del reloj. Para las series de tres valores, la estimación puntual precede a los percentiles 2,5 y 97,5 del remuestreo por mano dentro de cada banco, familia y franja primaria.

Para volver a entrenar, en otra copia con los perfiles extraídos, conservar aparte los pesos, la configuración y el sello originales. Estos comandos reescriben los pesos de esa copia. La verificación final informa si la nueva ejecución coincide con la identificada en el sello.

```bash
source ./entorno.sh
"$P" -Bu entrenar350.py
"$P" -Bu ajustar351.py
"$P" -B -c 'from lector352 import verify; verify()'
```

El comando `"$P" -Bu lector352.py --sellar` se reserva para un nuevo experimento sin sello previo. El archivo se crea una sola vez. Una hipótesis que use estos resultados para ajustarse necesita nuevas manos para su confirmación.

Para el comparador experimental de un video local autorizado, definir `MOV` con la ruta del video y ejecutar `"$P" -Bu lector352.py --video "$MOV"` en el entorno completo. El prototipo necesita reposo, una retirada identificable y seguimiento suficiente. Los archivos privados quedan fuera del paquete.
