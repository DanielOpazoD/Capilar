# Reproducir Capilar 354–358 y 358R

## Auditar el ZIP sin videos

Se puede abrir [Capilar358.html](Capilar358.html) directamente sin conexión. Para reconstruir las tablas, los registros de alarmas y el laboratorio desde las decisiones por archivo, usar Python 3.12 con NumPy en la carpeta descomprimida.

```bash
python3 -B pruebas358.py
python3 -B panel358.py
```

La auditoría comprueba los archivos locales de los sellos, las colisiones, los registros de paridad y la aritmética de ambos exámenes. Recalcula las decisiones de 358R a partir de las columnas de entrada y de las salidas de los otros lectores. No ejecuta la inferencia con los videos. El entorno completo comprueba también las dependencias históricas. Para la comprobación opcional de interfaz se requiere Node, Playwright y Chrome. Ejecutar `node navegador358.cjs` en la misma carpeta. Prueba 390 y 1.250 píxeles de ancho, recorre los bancos, lectores y curvas, y guarda las capturas en la carpeta temporal del sistema.

## Cómo leer los archivos

- [Plan inicial](Plan.md), [política original](Decision.md) y [revisión posterior](Revision.md) documentan la secuencia de decisiones. [Sello358](Sello358.json) identifica el lector original. [Sello358R](Sello358R.json) incluye la revisión y las evaluaciones anteriores abiertas. Son huellas de integridad locales.
- `Examen358.csv` y `Replica358.csv` son los 960 videos evaluados por primera vez en 358. `Regresion358.csv` y `Adicional358.csv` son 660 históricos. Las tablas con el sufijo 358R incorporan la nueva política. [Control358R.csv](Control358R.csv) y [Transferencia358R.csv](Transferencia358R.csv) son los únicos 640 intentos de confirmación de la revisión. El primer nombre identifica un banco de confirmación que incluye tanto controles como recuperaciones.
- `key` sigue un intento, `sha` identifica los bytes del archivo y `seed` identifica la mano sintética. `T` es el T90 programado, vacío en controles. `start` es el inicio real de la retirada y `obs_start` su estimación. `slot` identifica la primera recuperación (0), la segunda (1), la detención (2) o el control nulo (3). `match` identifica cuál de las recuperaciones se interrumpió. `light` identifica la condición óptica. `inversa` es la rampa ascendente.
- En los CSV `valid` indica que se pudo extraer el perfil. `obs_t` y `obs_clock` son tiempos internos de 350 y 355 condicionados a que hubo cruce. Las puntuaciones de confianza se usan como características del modelo. Carecen de calibración clínica.
- Los prefijos `base`, `mezcla`, `principal` y `revision` corresponden a 334R, 352, 358 y 358R. Las columnas `selector`, `filtro` y `amplia` contienen políticas alternativas. El sufijo `_t` contiene los segundos internos o queda vacío ante abstención. El sufijo `_side` toma −1 por debajo de 8 s, 0 si hay duda y 1 a partir de 8 s.
- El sufijo `_at` es la marca absoluta para auditar anticipaciones. Se conserva la de 334R en sus admisiones y se usa la retirada estimada más 9,9 s en las nuevas. El análisis es retrospectivo. Esa marca no acredita que la predicción estuviera disponible en vivo.
- En los resúmenes JSON, `valid` cuenta lecturas sobre recuperaciones que ya alcanzaron el T90 en la marca. `hit` requiere además error absoluto <0,5 s y `joint` exige también categoría correcta. `false` suma `controlFP` y `early`. `under` y `over` recogen confusiones a uno y otro lado de 8 s. Los percentiles 2,5 y 97,5 se calculan sobre 10.000 remuestreos de manos dentro de banco y franja de la primera recuperación, conservando las versiones de cada identidad.
- En `*Curvas358.json` cada traza tiene 38 ventanas centradas de 0,5 a 9,75 s. `target` es el déficit óptico programado desde la retirada física. `pred`, `light` y `observed` son déficit estimado, variación cromática exterior y contraste con la corrección previa, desde la retirada detectada. El visor superpone ambos orígenes y muestra su diferencia. La representación de contraste es logarítmica y relativa al reposo.
- Los [22 casos originales](Paridad358.json) y [114 casos de revisión](Paridad358R.json) se volvieron a decodificar por separado sin reutilizar las predicciones guardadas. La segunda comprobación incluye todas las admisiones de 334R, 358 y 358R en las manos nuevas, además de abstenciones y los casos de archivos idénticos. Se exige concordancia de admisión y categoría, con diferencia temporal <0,0001 s.

## Regenerar las películas y ejecutar el lector

Para esta parte se necesita el repositorio completo. El ZIP contiene el código y los pesos de la serie, las trazas y los resultados. Los MP4, las capturas privadas y los modelos de rondas anteriores quedan fuera.

Se usaron Apple M5 Max, Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, OpenCV 5.1.0, PyTorch 2.15.0 en CPU y FFmpeg 9.1. Otras versiones del codificador pueden producir archivos y decisiones distintos. El entorno admite `CAPILAR_PYTHON` para seleccionar Python. Se necesitan los perfiles históricos de `build/ciclos342/fotos` y los metadatos y perfiles de `build/ciclos348`, incluida la serie `sinrampa`. Seguir la [reproducción de 348–352](../Ciclos348/Reproducir.md), que enlaza los pasos anteriores.

Desde `Research/Ciclos354` en una copia de trabajo con las dependencias anteriores y un directorio de compilación nuevo para esta serie, ejecutar los comandos en orden. Se puede verificar el sello completo antes de empezar. Los archivos de salida locales se regeneran. Los resultados congelados dependen de la reproducción exacta del entorno.

```bash
set -e
source ./entorno.sh
"$P" -B -c 'from lector358r import verify; verify()'
bash escena.sh examen ajuste cal replica
"$P" -Bu capturar354.py base 10 examen replica
"$P" -Bu capturar354.py fotos 5 examen ajuste cal replica
"$P" -Bu auditar354.py
"$P" -Bu preparar355.py previo prevcal ensayo original plana archivo regresion adicional ajuste cal examen replica
"$P" -Bu pruebas355.py
"$P" -Bu examinar358.py
"$P" -Bu paridad358.py
"$P" -Bu evaluar358.py
bash reserva358.sh crear
"$P" -Bu reserva358.py leer
"$P" -Bu confirmar358.py
"$P" -Bu paridad358r.py
bash compresion358.sh
cp "$B/reserva/ExamenCurvas358.json" ControlCurvas358.json
cp "$B/reserva/ReplicaCurvas358.json" TransferenciaCurvas358.json
"$P" -Bu pruebas358.py
"$P" -Bu panel358.py
```

Para entrenar otra vez, hacer una copia aparte tras preparar los perfiles. Estos comandos reescriben los parámetros de esa copia. La verificación final detecta posibles divergencias de los archivos originales.

```bash
set -e
source ./entorno.sh
"$P" -Bu luz355.py
"$P" -Bu entrenar355.py
"$P" -Bu medir355.py
"$P" -Bu selector356.py
"$P" -Bu politica357.py
"$P" -B -c 'from lector358 import verify; verify()'
```

La opción `--sellar` de los lectores 358 y 358R crea una sola vez el sello de un experimento nuevo. Cualquier ajuste inspirado en estos resultados necesita nuevas manos para contrastarlo.

Para comparar un video local autorizado en el repositorio completo, definir `MOV` con su ruta, ejecutar `source ./entorno.sh` y luego `"$P" -Bu lector358r.py --video "$MOV"`. Se muestran las decisiones de 334R, 358 y 358R en modo de investigación.
