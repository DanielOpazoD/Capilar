# Capilar 324 · Prueba de cuatro codificaciones

La comparación usa 96 manos simuladas inéditas de la serie 27300001–27300096. Cada mano aporta una recuperación y una detención bajo la misma cámara, luz y movimiento. En cada una de las cuatro bandas de medio segundo de 6 a menos de 8 s hay seis manos por condición ambiental. Las condiciones son escena sin perturbación añadida, iluminación, movimiento de cámara y ambas perturbaciones juntas. Las versiones de video comparten exactamente los mismos bytes RGB24 de entrada. Los cuatro formatos se guardan en MP4.

| Etiqueta | Codificador | Color | Compresión |
|---|---|---|---|
| mp4 | x264 | YUV 4:2:0 | Ajuste nativo del simulador |
| rgb | x264 RGB | RGB de 8 bits | Sin pérdida, CRF 0 |
| hevc | x265 | YUV 4:2:0 | Mismo número CRF que el ajuste nativo |
| yuv444 | x264 | YUV 4:4:4 | Mismo número CRF que el ajuste nativo |

El valor de CRF del manifiesto corresponde al archivo nativo. Usar el mismo CRF en dos codificadores diferentes no garantiza igualdad de tasa de bits o calidad. El RGB de referencia es el que entrega el simulador al codificador después de simular la cámara y cuantizar a ocho bits. Las pruebas con un iPhone físico quedan separadas de esta comparación.

La unidad de comparación es la mano. Cada archivo representa una vista de una de las 192 escenas y el lector nunca ve la otra versión al decidir. Las 768 filas se conservan, incluidas las que no produjeron geometría apta. Condicionar simultáneamente por tramo de duración y condición ambiental también selecciona la cámara y el contraste en esta cuadrícula. La comparación de formatos dentro de cada escena permanece emparejada. Las diferencias entre condiciones ambientales por sí solas no identifican un efecto causal aislado.

## Reproducción

Dentro de la carpeta de investigación del repositorio completo y con el entorno histórico instalado se puede ejecutar lo siguiente. Se admiten la generación y la extracción geométrica en paralelo. La preparación de la matriz espera a que ambas etapas terminen.

```sh
set -e
bash codec324.sh generar --workers 5
bash codec324.sh perfiles
bash codec324.sh matriz
source ./entorno.sh
"$P" -B codecSenal.py --exportar
```

Se necesita FFmpeg con libx264, libx264rgb y libx265. El destino local es `build/ciclos324/codec`. El manifiesto `reto.json` enlaza cada película mediante su clave a `reto/clips`. Se verifica el SHA-256 del RGB decodificado sin pérdida frente al original y la identidad del flujo RGB de origen en cada grupo de cuatro. Los metadatos y los lectores de referencia se guardan en `entradas/Aestres.json`. El índice apunta a la fila del perfil en `entradas/Aestres.npz` o queda vacío si falta. La matriz no contiene las claves, la etiqueta de recuperación, el formato ni la semilla de la mano.

Para repetir solo el análisis de diferencias desde [CodecSenal.csv](CodecSenal.csv) con la biblioteca estándar de Python se puede ejecutar `python3 -B codecSenal.py`. Los [resultados](CodecSenal.json) distinguen igualdad de archivo, igualdad de todos los fotogramas decodificados y ausencia de diferencias desde la retirada programada hasta 9,9 s inclusive. El primer fotograma diferente se expresa en fotogramas respecto a esa retirada. Se contrasta con el primer fotograma posible del T90 programado, redondeado hacia arriba a 30 fotogramas por segundo. La comparación se realiza en toda la imagen y una diferencia puede proceder del codificador. Una diferencia de un nivel en un píxel no garantiza que el lector pueda atribuir el cambio al tejido. Las parejas idénticas se contabilizan incluso cuando no admiten un tiempo de primera diferencia.
