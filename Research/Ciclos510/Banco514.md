# Capilar 514 · Banco de generalización y visibilidad temporal

La unidad de muestreo es la mano. Cada mano genera una recuperación completa, una detención en 89 o 89,5 % y una toma sin blanqueamiento. Cada desenlace se codifica tres veces a 30 cuadros por segundo desde la misma secuencia RGB. Se conserva el RGB sin pérdida y se compara con H.264 en CRF 18 y 28. Los archivos de una mano no pueden repartirse entre desarrollo y evaluación. Hay 10 segundos de imágenes tras la retirada.

| Serie | Semillas nuevas | <7 s | 7 a <8 s | 8 a 8,5 s | >8,5 s | Archivos |
|---|---|---:|---:|---:|---:|---:|
| Desarrollo | 31057001–31057008 | 1 | 3 | 3 | 1 | 72 |
| Examen | 31058001–31058016 | 2 | 6 | 6 | 2 | 144 |
| Réplica | 31059001–31059016 | 2 | 6 | 6 | 2 | 144 |
| Extra | 31060001–31060016 | 2 | 6 | 6 | 2 | 144 |
| Evaluación | 48 manos | 6 | 18 | 18 | 6 | 432 |

En evaluación dos manos llegan al T90 exactamente en 8 s y tres en 8,5 s. Nueve manos llegan entre 7,5 y menos de 8 s. Las 18 de 8 a 8,5 s se reparten en nueve por nivel de detención del control gemelo.

## Qué se modificó

* **Trayectoria local.** En 24 de las 48 manos de evaluación el déficit de las 13 zonas sigue una familia Weibull con latencia individual de 0,04 a 0,42 s, factor de escala de 0,75 a 1,25 y exponente de 0,85 a 1,70. Se resuelve una escala temporal común que sitúa el déficit ponderado en 10 % al T90 programado. Las otras 24 manos conservan la cinética de dos exponenciales para tener un punto de comparación.
* **Iluminación.** El examen usa iluminación estable o descendente, la réplica invierte o hace rebotar el cambio, y la serie extra combina iluminación estable y rebote. La réplica retrasa el inicio de la variación 0,33 s y amplifica en 10 % la variación de ganancia. Son modelos simulados de cámara.
* **Movimiento.** Se cruzan dos niveles de movimiento de cámara y la presencia o ausencia de traslación adicional con doce manos por combinación. La réplica amplifica la traslación adicional en 35 %. Dentro de cada serie, las columnas de ambos movimientos y su interacción son ortogonales a las de familia, iluminación, contraste y cambio de color del vecino. Una comparación entre series puede mezclar diferencias de manos, tiempos, luz y cámara.
* **Controles.** Cada zona del control detenido se congela cuando el conjunto alcanza su nivel límite. Hasta entonces su recuperación programada coincide cuadro a cuadro con la activa. Las etiquetas proceden de los tiempos simulados. Los tres códecs de una toma comparten la entrada RGB y el decodificado sin pérdida se verifica con SHA-256.

Los parámetros son retos de ingeniería. La novedad de las semillas y las familias de iluminación no garantiza que reproduzcan un iPhone real. Este banco comparte con los anteriores el generador anatómico y excluye los destellos intensos.

## Qué mide la auditoría

[Auditoria514.json](Auditoria514.json) recoge diseño, referencias y huellas. [Colisiones514.json](Colisiones514.json) compara las recuperaciones con sus gemelas detenidas. En cada prefijo se distingue cuántas alcanzaron el T90 y cuántas de ellas aún coinciden píxel por píxel con el control en todos los cuadros acumulados. Una diferencia observable puede pertenecer al fondo o al códec.

La persistencia local se puntúa en los cinco cuadros finales de cada ventana. En cada cuadro el signo del cambio de verde respecto al control tiene que conservarse en más píxeles de los que se invierte y superar la concordancia con el mapa desplazado un tercio de la imagen a ambos lados. Los prefijos programados en 8,25, 8,75, 9,25 y 9,75 s usan los cuadros 247, 262, 277 y 292, redondeados hacia atrás desde la retirada verdadera. Esta prueba usa información de ambas películas y de la referencia. Está separada del lector de una toma.

## Cuándo dejan de coincidir los píxeles

Los 432 archivos de examen son distintos por SHA-256. Ningún par difiere en imágenes antes de divergir las trayectorias programadas. Los 144 pares difieren al final del video. En la tabla, “idénticos” significa igualdad de todos los píxeles decodificados desde el inicio hasta el cuadro indicado. “Señal local” exige cinco cuadros consecutivos con conservación del signo en las coordenadas del RGB de referencia.

| Recuperaciones y codificación | Pares | Idénticos al T90 | Idénticos a T90 + 0,5 s | Señal local al T90 | Señal local a T90 + 0,5 s |
|---|---:|---:|---:|---:|---:|
| Todas · RGB sin pérdida | 48 | 0 | 0 | — | — |
| Todas · CRF 18 | 48 | 0 | 0 | 8 | 38 |
| Todas · CRF 28 | 48 | 15 | 4 | 9 | 25 |
| 7 a <8 s · CRF 18 | 18 | 0 | 0 | 5 | 14 |
| 7 a <8 s · CRF 28 | 18 | 6 | 1 | 3 | 11 |
| 8 a 8,5 s · CRF 18 | 18 | 0 | 0 | 3 | 14 |
| 8 a 8,5 s · CRF 28 | 18 | 5 | 1 | 3 | 7 |

Los dos casos más tardíos en CRF 28 son pertinentes para una lectura retrospectiva. La mano 31060016 cruza a 8,50 s y la primera diferencia aparece en el cuadro 296, a 9,87 s. La mano 31060004 cruza a 9,40 s y solo se distingue de su control en el último cuadro, a 10 s. Una decisión que solo acceda a los píxeles previos a ese cambio carece de evidencia para distinguir los dos desenlaces del par.

### Cuánto aporta esperar

| Tiempo desde retirada | Ya alcanzaron el T90 | Aún idénticos en CRF 28 entre quienes alcanzaron | Señal local en CRF 18 entre quienes alcanzaron | Señal local en CRF 28 entre quienes alcanzaron |
|---|---:|---:|---:|---:|
| 8,25 s | 34 | 3 | 24 | 19 |
| 8,75 s | 43 | 1 | 37 | 26 |
| 9,25 s | 46 | 1 | 43 | 33 |
| 9,75 s | 48 | 2 | 46 | 35 |

Los denominadores de cada fila cambian a medida que ocurren nuevas recuperaciones. Al seguir **las mismas 34 manos** que ya habían llegado a 8,25 s, el signo local en CRF 28 se mantiene en 19, se vuelve identificable en otras 10 y sigue ausente en 5 al llegar a 9,75 s. En CRF 18 las cantidades son 24, 9 y 1. Los dos extremos son ventanas distintas y la comparación no garantiza que la señal se mantuviera entre ambos.

En CRF 28 la cámara con el parámetro de movimiento en 2 hizo que las 24 parejas difirieran al T90, mientras que con el parámetro en 0 aún coincidían 15 de 24. Medio segundo después preservaron el signo local 12/24 y 13/24, respectivamente. La aparición de diferencias de imagen merece una comprobación espacial antes de usarla para fechar la recuperación. Toda esta auditoría trata de información disponible en las imágenes sintéticas. No usa predicciones, no mide el desempeño de Capilar y carece de validación clínica.

## Reproducción

Desde `Research/Ciclos510`, con los entornos y los bancos históricos del proyecto completo disponibles. Al regenerar manténgase la semilla, los parámetros de códec y las versiones de librerías.

```bash
source entorno.sh
mkdir -p "$Z19"
CAP_RENDER=10 OPENCV_FFMPEG_THREADS=1 bash simular514.sh render
CAP_AUDIT=2 "$P" -B auditar514.py
CAP_CPU=9 CAP_COLOR=4 bash simular514.sh capture
bash simular514.sh profiles > "$Z19/profiles.log"
"$P" -B -m unittest pruebasBanco514
```
