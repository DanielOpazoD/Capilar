# Capilar 406 · Cuánto cambia la imagen al comprimir

En las 192 parejas de recuperación y detención se detecta alguna diferencia RGB antes del cruce o en el mismo cuadro del T90 de referencia. Al codificar **los mismos originales** en H.264, hasta ese instante siguen siendo idénticas 11 parejas con CRF 18 y 60 con CRF 28. A los 9,90 s quedan ocho parejas idénticas con CRF 28. Estos ocho casos proceden de solo dos manos simuladas. Se conservaron todos los intentos en la evaluación.

Estos conteos describen píxeles y límites de observación en un simulador. Detectar una diferencia entre dos películas conocidas no demuestra que un lector pueda reconocer un cruce en una sola. El examen del lector está separado de este trabajo. Las parejas de referencia y los datos originales se reservan para la auditoría.

## Diseño

Se generaron dos series nuevas de 24 manos. Se comprobaron semillas, identificadores de escena y huellas de archivos frente a los 9.704 intentos históricos de 370 a 400. Ninguna coincidió. Ambas series emplean el mismo generador y la misma familia de perturbaciones de cámara. El objetivo es evaluar en manos nuevas y poner a prueba la frontera de 8 s. La generalización a personas y cámaras reales queda pendiente.

| Serie y T90 | Manos | Con guante | Recuperaciones | Detenciones | Sin evento |
|---|---:|---:|---:|---:|---:|
| Examen, 7 a menos de 8 s | 12 | 5 | 96 | 96 | 48 |
| Examen, 8 a 8,5 s | 12 | 11 | 96 | 96 | 48 |
| Réplica, 7 a menos de 8 s | 12 | 6 | 96 | 96 | 48 |
| Réplica, 8 a 8,5 s | 12 | 5 | 96 | 96 | 48 |
| Total | 48 | 27 | 384 | 384 | 192 |

El guante lo asignó el simulador. Su distribución desigual en examen puede confundir las comparaciones por duración y por guante. Las 48 manos cubren 40 duraciones distintas con resolución de 1/30 s, desde 7 hasta 8,5 s inclusive, entre ellas 7,967, 8,000 y 8,033 s. Las ocho recuperaciones de 8 s exactos proceden de una mano. Las repeticiones de una mano son observaciones dependientes.

Por mano se eligió una duración y se generaron dos recuperaciones, de Hill y de dos velocidades, junto con sus respectivas detenciones y una escena sin evento. El primer cuadro con déficit de color igual o inferior al 10 % corresponde al T90 programado desde la retirada. Los controles detenidos alcanzan el 88 %, 89 %, 89,5 % o 89,9 %. Cada grupo de 12 manos incluye tres de cada tope y seis de cada intensidad de contraste.

Para cada trayectoria se crearon dos escenas, una de luz estable y otra descendente. Una de ellas incorpora movimiento adicional. Se alternó cuál recibe el movimiento, equilibrando esa asignación dentro de cada grupo y nivel de contraste. Con dos escenas por trayectoria, los efectos de iluminación y movimiento no se pueden separar dentro de una misma mano. Cada escena se codificó a CRF 18 y 28 sin ningún otro cambio.

Se comprobaron las huellas SHA-256 de las **240 trayectorias, 480 flujos RGB y 960 MP4**. Cada flujo alimentó ambos codificadores. Quedaron 952 MP4 distintos y ocho parejas de archivos idénticos. [Auditoría de archivos y calendario](Banco406b.json).

## Instante de la primera diferencia

Se compararon directamente Y, U y V en formato yuv420p con las huellas de los archivos, el número de cuadros y sus marcas temporales verificados. [Resultados por película](Pixeles406b.json).

| T90 | CRF | Parejas | Idénticas hasta el T90 | Hasta T90 + 0,5 s | Hasta 8,0 s | Hasta 9,9 s | Toda la película |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7 a menos de 8 s | 18 | 96 | 6 | 0 | 1 | 0 | 0 |
| 7 a menos de 8 s | 28 | 96 | 31 | 1 | 7 | 0 | 0 |
| 8 a 8,5 s | 18 | 96 | 5 | 0 | 40 | 0 | 0 |
| 8 a 8,5 s | 28 | 96 | 29 | 17 | 56 | 8 | 8 |
| Total | Ambos | 384 | 71 | 18 | 104 | 8 | 8 |

Cada plazo incluye el cuadro indicado desde la retirada programada y todos los cuadros anteriores, incluida la fase previa a la retirada. Las 384 parejas conservan idénticos todos los cuadros previos a la retirada. En 313 se distinguen los píxeles al llegar al T90 o antes, en 53 durante el medio segundo siguiente, en diez más tarde y en ocho nunca. Los prefijos se obtuvieron al decodificar la película completa.

Para que un lector determinista de píxeles evite responder en las detenciones, el máximo teórico de cruces que ya ocurrieron y se distinguen de su control a 8 s es de 192 de 200. A 9,9 s es de 376 de 384. Las dos manos todavía indistinguibles son 30701016, con T90 de 8,033 s y tope del 89 %, y 30701018, con T90 de 8,467 s y tope del 89,9 %. En cada una ocurre en las cuatro parejas de CRF 28. Los topes son optimistas porque basta una sola muestra distinta para considerar separable una pareja.

## ¿Sobrevive la dirección del cambio de color?

Se reprodujeron las 48 manos en un directorio temporal con el mismo generador. Se exigió igualdad de todas las huellas de entrada de la simulación original. Se registró la primera diferencia por cuadro RGB y se compararon los campos de color de las películas decodificadas con los originales. [Auditoría de transferencia](Transferencia406b.json).

Para cada pareja, X es la diferencia RGB original entre la recuperación y su detención. Y es la diferencia RGB después de H.264 y su conversión de vuelta a RGB. Se comparan todos los píxeles y canales entre el mayor de 8 s y el T90 de referencia y los 9,90 s inclusive. El análisis mide toda la imagen en coordenadas de cámara, incluyendo fondo, posibles artefactos y respuesta de la exposición. La referencia requiere conocer dos películas y sus tiempos verdaderos, por lo que sirve solo para estudiar el simulador.

- La ganancia es el producto escalar de X e Y dividido por el cuadrado de la norma de X. Puede ser negativa o superar uno. No es un porcentaje de información, sensibilidad ni probabilidad de acierto.
- La similitud es el coseno entre X e Y. Si Y carece de energía se registra cero por convenio. La media temporal reemplaza cada cuadro de Y por la media de Y en toda la ventana y conserva X original como referencia. Es una comparación retrospectiva.

| Representación de Y | Ganancia media | Coseno medio | Ganancia nula o negativa |
|---|---:|---:|---:|
| CRF 18, cuadros | 0,467 | 0,069 | 0 de 192 |
| CRF 28, cuadros | 0,398 | 0,094 | 13 de 192 |
| CRF 18, media temporal | 0,392 | 0,116 | 1 de 192 |
| CRF 28, media temporal | 0,340 | 0,125 | 14 de 192 |

Pasar de CRF 18 a 28 disminuyó la ganancia por cuadro en 0,069 de media, con intervalo percentil del 95 % de −0,095 a −0,043. El coseno aumentó en 0,025 [0,009 a 0,041]. Un coseno mayor es compatible con atenuar ruido y señal a la vez. A CRF 28, promediar en el tiempo mejoró el coseno en 0,031 [0,024 a 0,039] y redujo la ganancia en 0,058 [0,047 a 0,070]. La diferencia de contraste también es importante. A CRF 18, la ganancia media por cuadro fue de 0,345 con contraste bajo y 0,589 con contraste alto. El contraste se asignó entre manos, a diferencia del CRF que se varió en los mismos originales.

Los intervalos se calcularon con 10.000 remuestreos de manos completas dentro de cada serie y lado de 8 s. Estas comparaciones son descriptivas y exploratorias. La pérdida exacta de diferencias es solo una parte del problema. Otra parte es que las diferencias que sobreviven pueden estar muy alejadas de la dirección RGB original.

## Reproducción

Desde Research/Ciclos402 con los entornos históricos del repositorio y una carpeta de trabajo nueva, se puede ejecutar la siguiente secuencia. Los MP4 y perfiles quedan en build/ciclos402/banco. La segunda generación descarta cada entrada RGB tras comparar sus proyecciones y guarda estadísticas por mano en build/ciclos402/apoyo406b.

```bash
source ./entorno.sh
"$P" -Bu pruebas406b.py
bash simular406.sh render
"$P" -Bu pruebas406b.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pixeles406b.py
bash original406b.sh
"$P" -Bu transferencia406b.py
"$P" -B -m unittest pruebas406b prueba_pares406b prueba_transferencia406b
CAP_CPU=9 CAP_COLOR=2 bash simular406.sh capture
bash simular406.sh profiles
```

La captura puede iniciarse junto con la generación porque cada mano publica su manifiesto de forma atómica. Se separan los procesos de color y de referencia histórica. La auditoría de píxeles no lee las salidas del modelo. Las pruebas de parejas usan respuestas ficticias. El script pares406.py se ejecuta tras el sello y la evaluación. En Pares406.json, porCompresion compara respuestas ante el mismo original y separa los cambios de lado, aciertos y alarmas. Las columnas only18 y only28 cuentan en cuál de las dos codificaciones se observó cada desenlace. Las métricas de error común abarcan únicamente cifras emitidas en ambas versiones de una misma escena.
