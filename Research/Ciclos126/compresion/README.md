# Qué conserva el códec cuando la señal es débil

En el [reto de 6 a menos de 8 segundos](../reto/Intervalo.md), cinco parejas tenían todos sus píxeles decodificados idénticos hasta medio segundo después del T90 de la recuperación. Se estudian esas cinco manos por ser casos extremos. Cada pareja tiene una recuperación y una detención con la misma escena, sin intervención óptica añadida. El ensayo mide la conservación de la señal al codificar. No evalúa ningún lector.

## Resultado en las cinco parejas seleccionadas

En las cinco parejas, reducir el factor de calidad constante (CRF) de H.264 a 18 o a 12 hizo que las diferencias aparecieran antes. Aun así, en las cinco aumentó el error al reproducir la pequeña diferencia RGB original de los tejidos durante el primer medio segundo tras el T90.

| Versión | Primer píxel distinto respecto al T90 | Primera región distinta | Parejas con regiones distintas antes de +0,5 s | Píxeles distintos en 15 cuadros | Intensidad de la señal RGB | Error de señal RGB | Tamaño relativo |
|---|---:|---:|---:|---:|---:|---:|---:|
| RGB antes de codificar | −0,527 s | −0,494 s | 5/5 | 6.492 | 0,169 | 0 | — |
| H.264 original, CRF 23–27 | +1,673 s | +1,900 s | 0/5 | 0 | 0 | 0,169 | 1,0× |
| H.264 CRF 18 | −0,427 s | −0,361 s | 5/5 | 273.412 | 0,620 | 0,663 | 34,8× |
| H.264 CRF 12 | −0,494 s | −0,494 s | 5/5 | 333.254 | 0,770 | 0,751 | 99,9× |
| H.264 CRF 0, YUV 4:2:0 | −0,527 s | −0,527 s | 5/5 | 4.974 | 0,257 | 0,163 | 254,4× |
| H.264 RGB sin pérdida | −0,527 s | −0,494 s | 5/5 | 6.492 | 0,169 | 0 | 701,7× |

Salvo el recuento de parejas, cada columna resume la mediana entre las cinco manos. Los intervalos negativos indican diferencias anteriores al T90. Se cuentan las posiciones de píxel por cuadro y se suman durante los 15 cuadros desde el T90 hasta antes de +0,5 s. El tamaño relativo es el cociente por pareja frente a sus dos MP4 originales. El tamaño original de una pareja varió entre 25.474 y 818.555 bytes. Estos cocientes dependen de la simulación y de su ruido.

## Cómo se midió la señal

1. Se repitieron las cinco escenas y se guardó el RGB exacto a la entrada del codificador. Se comprobaron los diez SHA-256 de los MP4 originales.
2. Se mantuvieron las mismas imágenes, el orden temporal, 30 Hz, la resolución y las opciones del codificador. En las variantes YUV 4:2:0 solo cambia el CRF. La versión de control usa libx264rgb con RGB de 24 bits y CRF 0. Su decodificación recuperó todos los píxeles originales de cada cuadro.
3. Se usaron los trece centros materiales del simulador, fijos en esta rama de cámara inmóvil. En cada centro se promedió el RGB de los píxeles de la máscara del dedo situados a un radio de 1,5 píxeles por cada 90 píxeles de ancho del video.
4. Para cada cuadro, centro y canal, la señal es la diferencia entre el promedio de la recuperación y el de su detención gemela. La intensidad resume la raíz de la media de los cuadrados de esa diferencia. El error resume la misma operación sobre la desviación respecto a la señal RGB previa a codificar. Ambos se expresan en niveles sobre 255.

La versión original no conservó la señal diferencial temprana. Las calidades intermedias produjeron diferencias incluso mayores que las de entrada. Una diferencia temprana puede incluir artefactos de compresión. El CRF 0 de YUV 4:2:0 todavía implica cambiar el espacio de color y reducir la resolución cromática. La comprobación RGB sin pérdida permite aislar esa limitación. Por la selección de cinco casos extremos, estos resultados no estiman el rendimiento medio de otra grabación ni justifican elegir un CRF para uso clínico.

## Reproducción local

Desde esta carpeta, con el entorno de investigación y el banco de estrés cerrado, definir P como ruta absoluta al intérprete Python y ejecutar lo siguiente.

```sh
. ./entorno.sh
"$P" -B repetir.py
"$P" -B tabla.py
```

Se usaron FFmpeg 9.1 y OpenCV 5.1.0. Los [resultados por mano](Comparacion.json) incluyen también la ventana de +0,5 a +2 s y el error de la diferencia rojo menos verde. Las 50 películas permanecen fuera de Git en `build/ciclos126/compresion/{original,crf18,crf12,crf0,rgb0}/clips`. Cada variante dispone de su propio `reto.json`. Las claves se mantienen iguales para emparejar las tomas. Para identificar una versión concreta hay que combinar la variante con la clave y verificar la huella del MP4.
