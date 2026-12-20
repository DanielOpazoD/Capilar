# Gemelos con desenlaces distintos y archivos idénticos

El análisis conserva las dos películas de cada pareja. Se comprobó la igualdad directa de sus bytes y se reprodujeron ambas huellas a partir de los cuadros originales con el [verificador de gemelos](gemelos162.py). El [informe conjunto](../simulador/IntegridadGlobal.json) contiene las claves y las referencias originales.

## Mano 8000076, índices 0 y 1

La primera película `9cfaf87083382316e913641c` tuvo un T90 de 7,9125 s y la segunda `e6a414f7817b60d6f3812409` no alcanzó el cruce. A los diez segundos se recuperó un 93,2439 % y un 88,8127 % respectivamente. La huella SHA-256 de ambas fue `bf6839cb3cca34b4ba1a0fd80962a41216a5e21b537e4466e966e9c7d6ea2e43`.

En el RGB previo al codificador, la primera diferencia apareció en el cuadro 330 con índice de base cero. La retirada comenzó en el 109. La diferencia apareció a los 7,3667 s de la retirada. En 80 de los 410 cuadros cambiaron los píxeles. La mayor diferencia fue de 1 sobre 255.

Un lector determinista que solo observa el MP4 debe tomar la misma decisión en los dos casos. Al exigir cero falsos positivos, la cobertura máxima posible en este reto queda acotada por 383/384 (99,74 %). El límite se refiere solo a este banco sintético.

## Comprobación RGB sin pérdidas de la mano 8000076

El [programa de reproducción](paresRGB162.py) recuperó los cuadros originales, repitió las codificaciones de la pareja 0–1 y comprobó la igualdad de las dos películas iniciales. La compresión H.264 original de esta mano usó CRF 24. La [auditoría de cabeceras](CompresionOriginal.json) permite consultar cada valor de CRF por banco.

A continuación se exportaron dos películas independientes con libx264rgb, RGB24 y CRF 0, en `build/ciclos162/gemelos/0.mp4` y `1.mp4`. Se decodificaron y comprobaron todos sus píxeles contra los cuadros previos al codificador. El error fue cero en ambas. Esta prueba se realiza fuera de la evaluación del lector. Los dos archivos originales idénticos permanecen en el examen.

La [serie por cuadro](ParesRGB.json) contiene 410 valores en `changedPixelsPerFrame`. Se cuenta una ubicación una sola vez por cuadro si cambia al menos uno de sus tres canales entre las dos películas. Cada cuadro mide 108 por 192 píxeles. Los índices comienzan en cero y el tiempo desde la retirada es (índice − 109) / 30 segundos.

| Magnitud | Resultado |
|---|---:|
| Máximo de píxeles distintos por cuadro hasta el T90 incluido | 119 |
| Máximo en toda la secuencia | 362 de 20.736 (1,746 %) |
| Cuadro del máximo | 403, a los 9,80 s |
| Ubicaciones espaciales con alguna diferencia | 1.074 |
| Suma de los recuentos en los 410 cuadros | 17.115 |
| Máxima diferencia absoluta en un canal | 1 de 255 |

Para repetir la prueba desde `reto/` con el mismo entorno, ejecutar `"$P" -B paresRGB162.py`. Si ya existen los archivos RGB0, el procedimiento comprueba sus huellas y los conserva.
