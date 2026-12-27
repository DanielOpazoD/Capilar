# Capilar 262 · ¿Qué pierde una señal al comprimirse o cambiar de lugar?

**No se encontraron registros pareados reales de Señales 256** en las ubicaciones locales accesibles revisadas. Se excluyeron las pruebas sintéticas conocidas, la reserva y los archivos que requerían descarga. Xcode enumeró un iPhone emparejado por red, sin túnel activo. No se instaló ni se activó la cámara. Tampoco se encontró referencia instrumental sincronizada para las tomas de desarrollo. La comparación real antes de la primera compresión sigue pendiente.

[Captura y referencia externa](Protocolo.md) · [Resumen numérico](Resultados.json) · [Auditoría](auditar262.py)

## Cambios en la aplicación

La opción voluntaria **Prueba de cámara · Laboratorio → Señales 256** calcula dos contrastes adicionales sin guardar imágenes. Uno compara el centro del pulpejo con su anillo de cuatro cuadros y el otro compara los dos testigos de la falange entre sí. Se conservan los contrastes anteriores y el formato JSON 256. No se resta una referencia de otra para decidir si hubo recuperación. Las zonas siguen fijas, por lo que deben permanecer sobre el mismo tejido.

Se comprobó la compilación Release para iPhone arm64 sin firma e integridad de las señales en Swift sobre macOS. Se repitieron los siete estímulos de 256, con 1.254 parejas sintéticas. Las pruebas adicionales aíslan los cambios del centro, la coincidencia entre zonas y el recorte en cada familia. La captura normal y el lector de T90 se mantienen.

## Banco de recompresión

Se usaron 18 videos públicos de desarrollo ya codificados, seleccionados en 230. Muestran superficies dorsales. Pueden compartir personas y no aportan una verdad de recuperación en el pulpejo. Para cada archivo se tomaron 60 cuadros consecutivos desde el 35 % de su duración en cuadros, a resolución nativa. Se usaron el centro, eje y diámetro de trabajo previos y siete zonas en las proporciones de Señales 256. No se reajustaron las marcas mirando el resultado.

* El archivo original se decodificó a BGR. Se cuantificó por separado la conversión de ida y vuelta a I420 de ocho bits.
* Desde I420, se generó en memoria una generación adicional de H.264 mediante FFmpeg y VideoToolbox a dos tasas objetivo. El reloj del codificador fue 30 fps, sin cuadros B y con grupo de 60. Se verificaron el número y las marcas de tiempo de cada secuencia recodificada antes de emparejar por índice. Para las ventanas de análisis se usó el reloj de la fuente.
* Se repitieron ambas tasas añadiendo una traslación rígida de hasta un 10 % del diámetro por eje. En el cuadro de índice i, el desplazamiento sigue senos de ángulos 0,41i y 0,27i, redondeados a píxeles pares para conservar la fase del croma. Los bordes se reflejaron. Se descartó cualquier región que necesitara el borde artificial.
* Una comparación mantiene las zonas fijas y otra las traslada exactamente por la cantidad introducida, conocida solo en el ensayo. Se comprobó que la corrección exacta sin nueva compresión recuperara los mismos valores en los puntos comunes. Esta corrección presupone conocer la transformación.
* La tasa nominal del contenedor incluye su cabecera. La conversión y la interfaz de VideoToolbox de FFmpeg pueden diferir del recorrido de iOS. Ningún archivo ya comprimido permite reconstruir por esta vía la señal que entregó la cámara al codificarlo por primera vez.

Cada contraste es 2,2 veces el logaritmo natural del cociente de los dos verdes. La medida principal es el error absoluto medio del **cambio de contraste en ventanas de unos 250 ms**, en unidades logarítmicas. Se conservan los tiempos en microsegundos y las reglas de recorte del [protocolo](Protocolo.md). Las ventanas se solapan. Un cambio puede reflejar luz, anatomía, desplazamiento, exposición y oclusión. No es un tiempo de relleno.

En total se midieron **1.080 cuadros originales y 4.320 cuadros tras cuatro recodificaciones**, en 954 ventanas centrales. Hubo 848 ventanas utilizables para comparar el centro con el testigo lejano o ambos testigos. Puede faltar una referencia por recorte de verde o por quedar fuera del campo. Las tasas medias medidas, con la cabecera del contenedor, fueron 10,035 y 2,025 Mb/s en las ramas sin desplazamiento añadido, y 10,684 y 2,033 Mb/s al añadirlo.

| Comparación | Centro–anillo | Centro–lejano | Cercano–lejano |
|---|---:|---:|---:|
| Solo conversión BGR a I420 y vuelta | 0,00140 | 0,00180 | 0,00197 |
| Solo H.264 adicional a objetivo 12 Mb/s | 0,00444 | 0,00546 | 0,00516 |
| Solo H.264 adicional a objetivo 2 Mb/s | 0,00813 | 0,00908 | 0,00924 |
| Traslación sin nueva compresión, zonas fijas desde I420 | 0,14397 | 0,21451 | 0,19101 |
| Traslación y 12 Mb/s, zonas fijas | 0,14407 | 0,21403 | 0,19106 |
| Traslación y 12 Mb/s, posición conocida | 0,00482 | 0,00570 | 0,00577 |

Sin movimiento añadido, la segunda compresión redujo el cambio de centro–anillo en al menos 25 % en **90 de 463 ventanas informativas** a 12 Mb/s y en **193 de 463** a 2 Mb/s. El umbral de cambio de 0,010 se aplica en la entrada del códec. Con los mismos videos, el efecto de mover regiones fijas puede superar ampliamente el de la compresión adicional. Estas magnitudes dependen del desplazamiento de prueba, el sitio elegido y la tasa de bits.

## ¿Puede estimarse el desplazamiento?

La segunda prueba trabaja sobre los videos originales decodificados. Cada rama estima por separado el movimiento desde el primer cuadro usando 35 puntos, flujo piramidal Lucas–Kanade sobre verde a un tercio de resolución y comprobación de ida y vuelta. Exige 12 puntos con error de retorno menor de un píxel reducido y 12 compatibles con una traslación mediana, dentro de 5 % del diámetro. Solo la evaluación conoce el desplazamiento aplicado. Se interpola la copia desplazada en la imagen reducida para el registro y se lee el verde en la rejilla original. Esta comparación separada no usa otra recompresión.

El seguimiento admitió 1.079/1.080 pares de cuadros. El percentil 90 del error del desplazamiento añadido fue 1 píxel nativo. En las 953 de 954 ventanas con soporte central completo, la discrepancia de cambio centro–anillo bajó de **0,14300 a 0,00188**, promediando primero en cada archivo. El descenso apareció en los 18 archivos. En 847 ventanas con ambos testigos válidos de 16 archivos, la discrepancia entre testigos bajó de 0,18990 a 0,00197.

Hay un coste que esta prueba no resuelve. Incluso sin la traslación añadida, la magnitud media de los cambios centro–anillo pasó de 0,02135 a 0,00837 al seguir las regiones. Puede haberse eliminado movimiento natural o perdido señal del tejido. La consistencia entre copias no identifica cuál es la explicación correcta. El flujo queda como herramienta experimental y no se integró al lector.

## Repetición y privacidad

Con Python 3.10 o posterior y NumPy, desde esta carpeta se pueden verificar los resultados sin cámara, archivos personales ni videos.

```sh
python3 -B pruebas262.py
python3 -B auditar262.py
```

La auditoría comprueba las matrices numéricas derivadas de los videos públicos, el número de regiones y cuadros, la identidad de las muestras de origen entre pruebas, el control de traslación exacta, las huellas SHA-256 y el resumen. Se incluyen solo datos numéricos del banco público, sin rutas, identificadores ni imágenes. La revisión de una toma privada se mantiene aparte, fuera de los resultados y de la distribución.

Para regenerar desde el repositorio completo se necesitan las fuentes locales de desarrollo aprobadas para 230, su entorno de Python con OpenCV, FFmpeg y ffprobe con VideoToolbox. El códec puede variar entre equipos y ejecuciones. Para repetir además las pruebas Swift y la compilación sin firma se necesita Xcode. Desde la raíz del repositorio, en Bash

```sh
P="$PWD/build/r63/verificar/.venv/bin/python"
W="$PWD/build/ciclos258/captura/repeticion"
M="$PWD/Research/Ciclos258/captura"
mkdir -p "$W"
bash "$M/probar.sh"
cd Research/Ciclos258
. ./entorno.sh
export PYTHONPATH="$PWD/../Ciclos228/tejido:$PWD/../Ciclos240/tejido:$PYTHONPATH"
"$P" -B "$M/recodificar262.py" "$W/Pruebas.npz"
"$P" -B "$M/seguir262.py" "$W/Seguimiento.npz"
"$P" -B "$M/auditar262.py" --ensayo "$W/Pruebas.npz"
```

Para un clip individual autorizado de 1080p a unos 30 fps y hasta 150 cuadros, sustituir la ruta de salida de cada uno de los dos programas de generación por `--local /ruta/al/video.mov`. El detector 228 inicializa centro y eje. El diámetro se fija en 3,7 radios del detector. La revisión individual omite los primeros 0,42 s tras la retirada estimada. El flujo se inicia al comienzo del segmento visible y el ensayo de recodificación al comienzo del video completo. La fase del movimiento añadido puede diferir entre ambos. La opción exploratoria `--textura` de seguimiento usa relieve local azul-verde en vez de niveles de verde. No se usa en la tabla del banco. Las herramientas individuales imprimen estadísticas locales sin exportar imágenes. No incorporar esas salidas al paquete.
