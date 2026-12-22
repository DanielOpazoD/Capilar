# Cómo reproducir Capilar 324–328

## Desde el ZIP de resultados

Basta con abrir **Capilar328.html** en un navegador. Funciona localmente y no envía datos. Para reconstruir los resultados desde las tablas, usar Python 3.12 y NumPy en el directorio extraído, con las aserciones activadas.

```sh
set -e
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for script in informe329.py codecSenal.py efecto329.py pares329.py confianza329.py extra329.py panel329.py
do
    python3 -B "$script"
done
```

* [Tomas329.csv](Tomas329.csv) incluye todas las decisiones de 244, 316 y 328, con los tiempos internos sin recortar. Cada fila se identifica por serie, clave y variante. Las columnas T y start indican los segundos programados de recuperación y retirada. Una T vacía representa un control. El instante de decisión at, el origen onset y la duración t90 se conservan por motor. Se cuenta una falsa alarma si al decidir aún no ocurrió el cruce o si era un control.
* [Resultado329.json](Resultado329.json) incluye las condiciones de promoción y los cambios por mano con 30.000 reponderaciones de Dirichlet en examen y RGB. El error medio se calcula sobre cifras válidas. El acierto exige error absoluto inferior a 0,5 s. En la cobertura, las abstenciones permanecen en el denominador.
* [Efecto329.json](Efecto329.json) compara cada alternativa con H.264 4:2:0 para la misma escena y el mismo lector. El primer cambio es la fracción de recuperaciones acertadas, el segundo la fracción medida. Los intervalos percentiles usan 20.000 remuestreos de 96 manos. Se incluyen ganancias y pérdidas y el error de las escenas medidas por ambas vías.
* [Pares329.csv](Pares329.csv) contiene los primeros fotogramas distintos y la coincidencia de las matrices de entrada en las dos series nativas. [CodecSenal.csv](CodecSenal.csv) detalla la prueba de los cuatro formatos. Estos diagnósticos usan etiquetas después de la simulación, fuera del lector.
* [Guía Directa 328](Directa328.md) describe la prueba de captura en el iPhone. El ZIP permite auditar los resultados tabulados. La aplicación y la cadena histórica completa de lectores se construyen en el repositorio.

## Desde el repositorio de investigación

Desde la raíz, `bash iPhone/directa328.sh --completa` genera el ensayo del MOV de 40 segundos en macOS. El proyecto de Xcode contiene la app y sus pruebas. El archivo local del repositorio para la guía es `iPhone/Directa328.md`.

Desde `Research/Ciclos324` en una copia con los datos intermedios de las campañas anteriores y su entorno Python instalado, usar

```sh
set -e
source ./entorno.sh
"$P" -B sello328.py
"$P" -B pruebas328.py
"$P" -B lector328.py /ruta/local/video.mp4
```

Los pesos verificados están en `nube/pesos`. Para auditar el desarrollo, `desarrollo327.py` lee observaciones de 149, 155, 161 y 167. En una copia de trabajo, `calibrar328.py` regenera Desarrollo328.json. La inferencia puede variar entre arquitecturas. No sustituir la configuración congelada para evaluar resultados.

Para repetir la generación se necesitan los módulos, dependencias, matrices y videos sintéticos históricos de la instalación de investigación. En una copia con directorios de salida vacíos, usar `bash generar.sh`, `bash preparar.sh`, `"$P" -B entradas329.py` y las instrucciones de [codec324.md](codec324.md) para las otras representaciones. Con las cachés históricas y los pesos originales verificados, ejecutar

```sh
"$P" -B archivo329.py
"$P" -B evaluar329.py examen codec frontera archivo
"$P" -B releer329.py
"$P" -B informe329.py --exportar
"$P" -B pares329.py --exportar
"$P" -B efecto329.py
bash posterior.sh
```

El análisis posterior de seis pares reproduce el H.264 original para auditar el efecto del RGB. El banco adicional 27500001–27500096 se genera y mide con 11 procesos sin cambiar los pesos ni la decisión. Los videos del visor son sintéticos. La referencia de posición proviene de la geometría programada y la posición mostrada se actualiza con la ventana de 250 ms más cercana.

El ejemplo del visor procede del ensayo local de Swift. Para generar otro resumen en un archivo nuevo, define `CAPILAR_328_RESUMEN_SINTETICO` con su ruta absoluta al ejecutar `bash iPhone/directa328.sh --completa` desde la raíz. La codificación puede variar entre equipos. Los archivos reales del iPhone deben permanecer fuera del repositorio.

El entrenamiento es independiente de esta reproducción. `rgb324.py` prepara las matrices de entrenamiento y selección. Las huellas de las entradas, la imagen de entrenamiento y los resúmenes de las réplicas se incluyen en la carpeta nube. Los videos de desarrollo y examen y las credenciales de la infraestructura quedan fuera del paquete. La reserva 2.1.5 permanece intacta.
