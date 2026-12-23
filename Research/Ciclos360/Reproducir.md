# Reproducir los ciclos 360–364

## Auditoría portátil

El ZIP contiene los programas de esta serie, parámetros entrenados, decisiones por archivo, trazas del simulador y laboratorio HTML autónomo. Se puede abrir [Capilar364.html](Capilar364.html) sin instalar nada. Los videos, el MOV personal y las librerías de rondas anteriores quedan fuera del ZIP.

Para verificar y reconstruir los resultados en la carpeta descomprimida, usar Python 3.12 con NumPy.

```bash
python3 -B pruebas364.py
python3 -B panel364.py
```

La primera orden comprueba los archivos del sello contenidos en el ZIP, las identidades, la aritmética, las categorías, los casos límite y los informes de relectura guardados. Vuelve a generar [Resultados364.json](Resultados364.json) y [Alarmas364.csv](Alarmas364.csv). La segunda reconstruye la página. Para probar su interfaz, ejecutar `node navegador364.cjs` en esa carpeta con Playwright disponible para Node y Chrome instalado. Las capturas de prueba se guardan en la carpeta temporal o en el directorio indicado por `SCREENSHOTS`.

## Inferencia y simulación en el repositorio completo

Entorno de ejecución original en Apple M5 Max con Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, OpenCV 5.1.0, PyTorch 2.15.0 en CPU y FFmpeg 9.1. Cambiar de codificador, versión o plataforma puede alterar los bytes y las predicciones. El entorno acepta `CAPILAR_PYTHON` para seleccionar otro ejecutable.

Primero se requieren los modelos y los archivos de trabajo que describe la [reproducción de 354–358R](../Ciclos354/Reproducir.md). Conservar los MP4 y perfiles de las 660 regresiones en `build/ciclos342`, los perfiles de desarrollo y los directorios de películas, metadatos y observaciones de `build/ciclos354` y de su subdirectorio `reserva`. Para reproducir el experimento con los parámetros distribuidos, usar una copia de trabajo desde `Research/Ciclos360`. Los comandos regeneran salidas en esa copia.

```bash
set -e
source ./entorno.sh
"$P" -B -c 'from lector364 import verify; verify()'
bash escena.sh examen replica factor estres
"$P" -Bu auditar362.py
"$P" -Bu capturar360.py 11 examen replica factor estres
"$P" -Bu observabilidad360.py anterior examen replica factor estres
"$P" -Bu historia361.py
"$P" -Bu desarrollo361.py
"$P" -Bu pruebas361.py
"$P" -Bu examinar364.py
"$P" -Bu paridad364.py
bash extremos364.sh crear
"$P" -Bu extremos364.py leer
"$P" -Bu pruebas364.py
"$P" -Bu panel364.py
```

La ejecución original solapó generación, extracción y análisis de bancos independientes. Los resultados se guardan con huellas por archivo. La prueba de compresión extrema usa una carpeta separada de las pruebas de rendimiento. Para repetir el ajuste de los cuatro modelos, ejecutar `"$P" -Bu experto361.py` en otra copia después de reconstruir los perfiles de desarrollo. Reescribe [Modelos361.json](Modelos361.json). Comprobar la coincidencia mediante `"$P" -B -c 'from lector364 import verify; verify()'`. El comando `--sellar` solo crea un sello nuevo si el archivo está ausente. Los resultados abiertos no pueden servir de confirmación independiente de otra política ajustada a ellos.

Para comparar un video autorizado, fijar `MOV` con la ruta local y ejecutar `"$P" -Bu lector364.py --video "$MOV"` después de cargar el entorno. El lector es retrospectivo. Las mediciones nuevas requieren una retirada identificable, seguimiento, señal y la prueba de detalle visual. El detector entrenado aquí solo admite dimensiones entre 96 y 384 píxeles por eje y al menos 10 fps. En un video de mayor resolución se desactiva la apertura de lecturas nuevas. Pueden conservarse o revisarse las del lector anterior. Ninguna cifra obtenida en este laboratorio está validada para decisiones clínicas.

## Diccionario y controles de interpretación

- [Examen](Examen364.csv) y [Réplica](Replica364.csv) forman la prueba principal. [Factor](Factor364.csv), [Estrés](Estres364.csv) y [Previo](Previo364.csv) se puntúan por separado. En Previo se incluyen 960 videos de ajuste, 640 de selección y 660 regresiones. [Extremos](Extremos364.csv) tiene una fila por pareja de películas, incluidas versiones de CRF 18 y 28 ya presentes en el banco factorial.
- `key` identifica un intento, `sha` el contenido de un archivo y `seed` la mano. `start` corresponde al inicio real de la retirada, `m_start` al detectado. `T` es el T90 programado, vacío si el evento se interrumpió o era nulo. `limit` es la fracción final de las detenciones. `motion` solo identifica el desplazamiento añadido en las pruebas factorial y de estrés.
- `m_valid` indica que se pudo extraer el perfil. `m_eligible` exige además señal y registro fiables para abrir una nueva lectura. `m_clock` es el tiempo condicional del reloj 355. `m_before8` y `m_after8` son el menor déficit estimado a los 8 s y el mayor entre las últimas tres ventanas en las tres correcciones. `codec` estima riesgo de compresión alta. `loss` combina esa señal con la falta de detalle temporal y espacial. `finish` y `long` son puntuaciones de clasificación, sin calibración clínica.
- Los prefijos `base`, `mezcla`, `revision` y `principal` identifican 334R, 352, 358R y 364. Las variantes están descritas en [Decision.md](Decision.md). En cada una, el sufijo `_side` vacío implica abstención. −1 indica menos de 8 s, 0 indica duda y 1 indica 8 s o más. Si `_side` es 1 y `_t` está vacío, solo se emitió categoría. Cuando existe, `_t` conserva los segundos internos de auditoría aunque el visor limite el tiempo mostrado. `_at` es la marca absoluta de control, heredada de 334R o igual a la retirada detectada más 9,9 s. No acredita disponibilidad en directo.
- `valid` cuenta tiempos internos de eventos ya alcanzados. `joint` exige además error absoluto <0,5 s y lado correcto. `long` en los resúmenes cuenta prolongados correctamente clasificados y `only` cuenta respuestas sin cifra en recuperaciones alcanzadas. `useful` sustituye la exigencia temporal por la categoría correcta en los prolongados. `fp` suma controles aceptados y anticipaciones. Los errores de lado se auditan aparte. `new_` y `lost_` cuentan diferencias individuales contra 334R.
- En `Resultados364.json`, las bandas siguen los límites 0, 3, 6, 7,5, 8 y 10 s. En `factor` las tres cifras por contraste son el cambio absoluto medio del reloj 355 y su error medio en cada condición. En `ordering` se contrasta la finalización, la evidencia anterior y la velocidad normalizada, en ese orden. Los empates no suman aciertos. `bootstrap` conserva los percentiles 2,5 y 97,5 de 10.000 diferencias por remuestreo de manos completas, dentro de banco y franja primaria.
- Las curvas comparan el déficit programado desde la retirada real y la estimación auxiliar de la red desde la retirada detectada. Se usan 38 ventanas, de 0,5 a 9,75 s con paso 0,25 s. [Paridad364.json](Paridad364.json) registra la repetición individual desde MP4, con tolerancia temporal de 0,0001 s y concordancia de admisión y categoría.
