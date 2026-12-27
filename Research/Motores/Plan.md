# Elección del análisis complementario por vídeo

Comparador congelado en b516bfe, rama capilar/estabilidad. El modo Pulpejo conserva la decisión, el sitio, el inicio y la presentación del T90. El contraste se calcula después de los vetos. Ningún motor recupera un rechazo. Se conserva el CSV previo y se añaden los datos de auditoría de los motores.

## Regla fijada antes de evaluar las nuevas predicciones

- Se descarta la selección si hubo segunda referencia, discrepancia espacial, variación del control de luz, diferencia con el reposo o seguimiento insuficiente. Se utiliza el horizonte de 2.1.6, comprobado también para el ajuste adicional. El reposo y el control vecino nunca determinan la asíntota.
- Se usa el cruce si ya estaba autorizado como cifra puntual. Una divergencia de los dos ajustes superior al mayor entre 0,15 s y 10 % del ajuste libre impide elegir.
- Se prueba un ajuste de meseta fija con la mediana del último cuarto visible, hasta dos segundos. Exige estabilidad de dos pendientes, amplitud, ruido, acuerdo entre inicializaciones y estabilidad frente a recortes, exclusión de sectores y remuestreo. Si falta el ajuste libre, se exige además concordancia aproximada con el cruce.
- En ausencia de una referencia final apta se puede comparar el ajuste libre si está identificado, queda dentro del registro y supera los límites de deriva. Se permite abstenerse de elegir.
- La inspección de los lotes de 2.1.6 se utiliza solo para desarrollo y pruebas de regresión. Se conserva como referencia el modelo de tres parámetros con nivel final medido. Se descartan la resta automática de la piel vecina y el uso de un modelo de dos exponentes como solución universal.

## Comprobaciones

1. Reproducir las 3.280 predicciones del desarrollo, comparar todos los campos anteriores y exigir igualdad, incluidos los motivos de rechazo, las coordenadas, el nivel de incertidumbre y el permiso para mostrar una cifra.
2. Evaluar 880 vídeos habituales con semilla 407033279 y 1.200 de desafío. Este segundo lote incluye 450 pares corto y completo de 90 escenas y 300 controles de 60 escenas. Cambian la iluminación, el operador, el movimiento, el número de dedos y la forma de la recuperación. La curva racional es una familia de evaluación adicional. Se agrupan las apariencias por escena.
3. Contar las lecturas originales, las selecciones, las abstenciones y cualquier selección en controles o grabaciones deliberadamente truncadas. Evaluar los errores absolutos y mayores de 0,5 s en los mismos casos, y separar las comparaciones nuevas cuando falta el ajuste libre. La referencia es el T90 programado descontando la demora hasta el primer cuadro de retirada observable.
4. Si la selección no mejora al mejor motor fijo en los mismos vídeos, se conservará como comparación de sensibilidad. No se sustituirá el resultado principal. La dispersión del nuevo ajuste no tiene calibración clínica.
