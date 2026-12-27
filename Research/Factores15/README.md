# Laboratorio del pulpejo · Ronda 15

El simulador permite comparar grabaciones de la misma maniobra y saber cuánto cambió el resultado por la cámara o la luz. Capilar 2.1.14 mantiene el T90 observado desde el primer movimiento de retirada. **La prueba para recuperar cifras con color repetido falló y queda fuera de la app.** Se conservan sus resultados para investigación.

Los 3.764 vídeos son simulados. Hay 2.400 escenas independientes en las cuatro series principales, 136 bases adicionales con variantes y 36 repeticiones de 12 escenas ya estudiadas. No se usaron grabaciones privadas, respuestas de observadores ni la reserva 2.1.5. Este trabajo no mide el rendimiento en personas ni constituye una validación clínica.

## Cómo leer los resultados

Una lectura puede ser una cifra o un intervalo. El margen técnico es el mayor de 0,15 s y el 5 % del tiempo de referencia. Se exige que el valor interno y el mostrado estén en margen. La referencia resta del cruce continuo programado el instante del primer cuadro de retirada. Por eso puede ser hasta un cuadro más corta que el T90 programado. El error medio absoluto se calcula sobre las cifras mostradas. Un falso positivo incluye cualquier intervalo o cifra en un control sin una maniobra válida.

| Resultado de la app | Serie general, 0,5 a 10 s | Serie específica, 5 a 10 s |
|---|---:|---:|
| Recuperaciones completas | 960 | 480 |
| Con alguna lectura | 336 (35,0 %) | 328 (68,3 %) |
| Con cifra puntual | 23 (2,4 %) | 51 (10,6 %) |
| Cifras dentro del margen | 21/23 (91,3 %) | 45/51 (88,2 %) |
| Cifras acertadas por vídeo completo | 21/960 (2,2 %) | 45/480 (9,4 %) |
| Error medio absoluto de las cifras | 0,127 s | 0,189 s |
| Con intervalo solamente | 313 | 277 |
| Intervalos que contienen la referencia | 294/313 (93,9 %) | 276/277 (99,6 %) |
| Sin lectura | 624 | 152 |
| Falsos positivos | 1/480 (0,21 %) | 1/240 (0,42 %) |
| Cifras en vídeos cortados antes del T90 | 0/160 | 0/80 |
| Solo intervalo en vídeos cortados | 50/160 | 50/80 |

Los dos falsos positivos fueron intervalos con reflejo fijo y retirada real del operador simulado. Las series tienen distintas mezclas de luz, contraste, curvas y retención de imágenes. Sus porcentajes no permiten atribuir las diferencias únicamente a la duración. Si se compara con el T90 continuo en lugar del primer cuadro, quedan 2 errores en las 23 cifras generales y 3 en las 51 específicas.

## Distribución por tiempo de recuperación

Cada tramo de la serie general tiene 96 vídeos completos. La duración indicada corresponde al T90 programado. Las escenas de 3 s o más ocupan el 70 % de esta serie.

| T90 en segundos | Lecturas | Cifras | Cifras dentro del margen |
|---|---:|---:|---:|
| 0,5 a <1 | 21 | 6 | 6 |
| 1 a <2 | 25 | 3 | 3 |
| 2 a <3 | 31 | 0 | 0 |
| 3 a <4 | 42 | 1 | 0 |
| 4 a <5 | 38 | 2 | 2 |
| 5 a <6 | 42 | 0 | 0 |
| 6 a <7 | 37 | 2 | 1 |
| 7 a <8 | 34 | 4 | 4 |
| 8 a <9 | 36 | 4 | 4 |
| 9 a 10 | 30 | 1 | 1 |

De las 23 cifras generales, 20 proceden de la curva simple, dos de la lognormal y una de potencia. No hubo cifras en las 240 recuperaciones mixtas. El rendimiento condicionado a emitir una cifra describe sobre todo curvas simples.

| Subgrupo de 480 recuperaciones | Lecturas | Cifras | Cifras dentro del margen |
|---|---:|---:|---:|
| Con guante | 157 | 15 | 14 |
| Sin guante | 179 | 8 | 7 |
| Con dedos vecinos | 169 | 12 | 11 |
| Sin dedos vecinos | 167 | 11 | 10 |

## Qué cambió en el simulador

* Se pueden variar compresión H.264, contraste, textura, ruido, luz, balance de blancos, movimiento y reflejos. La compresión ya puede cambiar sin alterar el color original, la curva o la anatomía. La curva lognormal sirve para probar una forma que la app no ajusta.
* El banco incluye 40 bases con diez variantes y 32 bases con once variantes. En las 40 bases, aumentar la compresión de CRF 8 a 22 redujo las cifras de cinco correctas a una errónea. Con ruido débil hubo siete cifras, seis correctas. El ruido puede alterar la detección de repeticiones.
* La comprobación de 2.310.187 marcas de presentación encontró cero desviaciones respecto al reloj previsto. El simulador registró 182.212 copias deliberadas. Las 2.127.975 exposiciones restantes son instantes de generación y pueden tener colores idénticos tras la codificación.
* En seis rondas alternadas de doce vídeos, con dos procesos, el tiempo mediano bajó de 5,19 a 3,04 s al reutilizar el RGB para dos compresiones. Se verificó la igualdad byte a byte de los MP4 y la igualdad de sus etiquetas. El ahorro del 41,4 % corresponde a este ensayo de generación local. La velocidad de análisis de Capilar permanece sin cambios.

## Prueba de las pausas de color

La sonda solo reconsidera intervalos limitados exclusivamente por color repetido. Compara el cruce reteniendo la primera o la última muestra por racha RGB y exige coincidencia con controles temporales, espaciales y ópticos. Nunca sustituye el tiempo medido. La regla se fijó antes de mirar los lotes nuevos. En desarrollo recuperaba cinco de los 21 intervalos históricos, todos dentro del margen.

| Series nuevas | Cifras sin sonda | Con sonda | Errores sin sonda | Con sonda |
|---|---:|---:|---:|---:|
| Generales | 23 | 23 | 2 | 2 |
| Largas | 51 | 63 | 6 | 8 |

Se pedían al menos 14 propuestas, una o más por serie, sin errores adicionales ni aumento del error medio. Hubo 12, todas en las series largas. Dos llegaron aproximadamente 0,58 s tarde. El error medio en las largas subió de 0,189 a 0,202 s. El programa conserva las decisiones originales.

Se repitieron las doce escenas sin retención y con retenciones de 0,12 y 0,40 s. Se reprodujeron los doce MP4 originales byte por byte. El inicio coincidió con el primer cuadro de retirada en ambos errores. En la primera escena, aun sin retención inducida, el cruce interno llegó 0,57 s tarde. En la segunda, sin retención la app rechazó la escena por discrepancia entre las mitades. Al retener 0,12 s emitió una cifra tardía. El retraso no se explica solo por la espera de una exposición nueva.

## Prueba de luz con 64 bases nuevas

| Con recuperación programada | Lecturas | Cifras | Aciertos |
|---|---:|---:|---:|
| Sin reflejo | 43/64 | 5 | 5 |
| Reflejo fijo | 19/64 | 2 | 0 |
| Reflejo móvil | 1/64 | 0 | 0 |

Las dos cifras con reflejo fijo se adelantaron 0,35 y 1,20 s. En los controles emparejados sin respuesta, con o sin movimiento de retirada, hubo cero lecturas en 384 variantes de esas mismas 64 bases. No son 384 ensayos independientes. El ensayo aporta casos concretos para estudiar el sesgo del final de la recuperación cuando hay una señal verdadera y un reflejo superpuesto.

## Uso local

Abre **Simulador.html** junto a su carpeta **Videos**. Se muestran primero escenas con error para facilitar la revisión. «Al azar» selecciona otra escena, oculta el reloj y admite un conteo mental en segundos. Se puede dejar el campo vacío. El visor no guarda ni envía respuestas. El T90 de referencia usa el primer cuadro de retirada y se aplica solo a las variantes con recuperación. Los controles sin retirada carecen de un inicio que contar.

Para crear una toma y su pareja con otra compresión, desde la raíz del proyecto, usa una carpeta nueva.

```bash
python3 Research/Factores15/crear.py mi-prueba --t90 5.5 --escena tres_dedos \
  --operador azul --curva lognormal --brillo fijo --fps 30 --crf 8 --comparar-crf 22
python3 Research/Factores15/crear.py control --control --escena vecino --brillo movil
python3 Research/Factores15/crear.py --help
```

Los vídeos se escriben en `build/muestra/` dentro de la carpeta elegida y las referencias en `build/muestra.csv`. Si la grabación acaba antes de la recuperación se etiqueta como corte. Se simula la superficie del pulpejo y la retirada de un operador. Se usan formas, colores, texturas y movimientos sintéticos simplificados.

Se usaron macOS con Swift, FFmpeg 9.1, Python 3.12, NumPy 2.5.5, OpenCV 5.1 y PyAV 19.1. Para reconstruir el banco hacen falta el historial de Git con d96c64c y espacio para vídeos y copias del visor. La repetición compara los binarios sobre los únicos casos elegibles. En los demás se conserva la decisión original por construcción.

```bash
PYTHON=python3 THREADS=6 bash Research/Factores15/reproducir.sh banco-nuevo
```

Consulta el [plan inicial](Plan.md), los [contrastes posteriores](Contrastes.md), los [resultados desglosados](resultados/resumen.json), los [controles del reloj y de luz](resultados/contrastes.json) y los [tiempos de generación](resultados/tiempos.json). En `casos.csv`, `segundos` contiene solo las cifras de la app. `valor_prueba` identifica propuestas experimentales sin activar. El archivo `contrastes.csv` contiene las repeticiones y las pruebas de iluminación.
