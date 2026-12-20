# Efecto de la compresión en la pareja 6900052

En el [caso de dos desenlaces con el mismo MP4](Colisiones.md) se repitió la codificación de las dos señales RGB originales con tres configuraciones. La pareja se eligió después de comprobar que ambas versiones del examen eran idénticas. Esta prueba describe una pareja extrema y se mantiene separada de la evaluación del lector.

## ¿Queda información para distinguir las dos escenas?

Cada secuencia tiene 444 cuadros de 144 × 256 píxeles a 30 Hz. Se contó un cuadro como distinto cuando cambió cualquier canal de algún píxel entre la recuperación y la detención. Los tiempos se miden respecto a la retirada verdadera del operador.

| Versión | Cuadros distintos | Cuadros con diferencias en el pulpejo | Primera diferencia | Diferencia máxima de un canal |
|---|---:|---:|---:|---:|
| RGB de entrada | 185/444 | 183/444 | 3,833 s | 1 |
| H.264 YUV 4:2:0, CRF 27 | 0/444 | 0/444 | Ninguna | 0 |
| H.264 YUV 4:2:0, CRF 18 | 181/444 | 180/444 | 4,000 s | 17 |
| H.264 RGB sin pérdida, CRF 0 | 185/444 | 183/444 | 3,833 s | 1 |

CRF 27 reprodujo las dos huellas SHA-256 del examen y eliminó la diferencia entre los videos. CRF 18 dejó diferencias visibles cinco cuadros más tarde que el RGB original. La diferencia máxima de canal llegó a 17 niveles sobre 255 pese a que en la entrada era solo de un nivel. Por ello, contar cuadros distintos no basta para demostrar una recuperación fiel del color. La versión RGB sin pérdida reprodujo exactamente cada píxel de cada video.

## ¿Se conserva el color previo al contacto?

En los 40 cuadros anteriores al comienzo de la aproximación del operador, los dos miembros de la pareja fueron idénticos entre sí para todas las configuraciones. Se usó el intervalo desde el inicio hasta antes de 1,306667 s, definido por el campo `pre` del simulador. Antes de la retirada tampoco hubo divergencias entre los dos miembros.

Para medir cuánto alteró el códec el reposo de cada video, se comparó cada cuadro decodificado con su propio RGB de entrada. La región de tejido reúne 227 píxeles de la máscara del dedo dentro de trece discos centrados en los puntos materiales del simulador. El radio fue de 2,4 píxeles. Las cifras siguientes son errores absolutos medios en niveles sobre 255, promediados entre píxeles, canales, cuadros y ambos miembros.

| Configuración | Imagen completa | Región del pulpejo |
|---|---:|---:|
| CRF 27 | 2,664 | 2,414 |
| CRF 18 | 2,428 | 2,134 |
| RGB sin pérdida | 0 | 0 |

Las variantes con pérdida preservaron la igualdad del reposo entre los dos miembros y alteraron los valores respecto al RGB de entrada. La reconstrucción sin pérdida conservó ambas propiedades.

## Reproducción y límites

Desde la carpeta de este documento, con el entorno de investigación local y P como ruta absoluta del intérprete Python, ejecutar los siguientes comandos.

```sh
. ./entorno.sh
"$P" -B compresion144.py
```

El [script](compresion144.py) captura la entrada del codificador durante la reproducción temporal de las dos escenas. Mantiene la secuencia, las dimensiones, el tiempo y el ajuste de baja latencia. Solo cambia el CRF entre las primeras dos versiones H.264. Para el control sin pérdida se utiliza libx264rgb con formato RGB de 24 bits. FFmpeg decodifica todas las versiones a RGB de 24 bits. Se comprueban los SHA-256 de ambos MP4 del examen antes y después de la prueba.

Los [datos por configuración](Compresion.json) incluyen las huellas, los recuentos y los errores de reposo. Los seis archivos derivados quedan en `build/ciclos144/compresion/6900052/{crf27,crf18,rgb0}/`. El análisis no estima el T90, no utiliza predicciones y no permite inferir el comportamiento en videos de pacientes ni en otros códecs.
