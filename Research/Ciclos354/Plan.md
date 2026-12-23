# Capilar 354–358 · Plan antes de conocer las decisiones del examen

La referencia es 334R. La mezcla protegida 352 también se puntúa, pues ya se había demostrado que corregir el tiempo puede empeorar las buenas lecturas. La pregunta principal es cuántas de las recuperaciones con T90 de al menos 6 s acierta el lector y a cuántas llega, sin generar nuevos positivos ni errores de categoría. Se informa aparte el tramo 6 a menos de 8 s y la categoría ≥8 s. La aplicación de iPhone y la reserva 2.1.5 quedan fuera de este trabajo.

## Intervenciones y separación

Por cada mano sintética se renderizan dos duraciones con separación de al menos 0,7 s, una detención y un control nulo. La primera duración pertenece a uno de cinco tramos entre 1,35 y 9,65 s. La segunda se concentra entre 6 y menos de 9,6 s. La detención parte de una de las dos curvas y mantiene el déficit desde el punto de interrupción. Cada escena se recodifica desde los mismos fotogramas originales con cuatro ganancias. La versión estable conserva el movimiento y la cámara propios de la escena. Los cambios ascendente y descendente invierten la misma rampa. En el rebote la ganancia cambia de sentido.

| Banco | Semilla inicial | Manos | Videos | Función |
|---|---:|---:|---:|---|
| Ajuste | 28401001 | 40 | 640 | Aprender a separar la señal del cambio de luz |
| Calibración | 28402001 | 20 | 320 | Control de época y límites de admisión |
| Examen | 28403001 | 40 | 640 | Histórico y Hill con nuevos ajustes de H.264 |
| Réplica | 28404001 | 20 | 320 | Dos exponentes por zona, rampa retardada con gradiente lateral y movimiento amplificado |

Los cambios de la réplica se prueban en conjunto. No se podrá atribuir una pérdida a un único factor. Se comprobarán las huellas de los archivos y del RGB común, los prefijos decodificados y la separación de las identidades. Si aparecen colisiones en entrenamiento se excluyen las dos entradas de la pérdida supervisada. En las pruebas se conserva cada intento, aun con colisión, rechazo de seguimiento o abstención.

Se reutilizan las 240 manos de ajuste y 60 de calibración de 348 en sus mismas funciones. Los 700 casos de prueba ya abiertos de 352, sus 112 versiones sin deriva y el archivo de desarrollo de 850 videos pueden usarse para el selector y los límites. Los 660 videos de regresión de 352 se informan por separado. No constituyen una confirmación nueva.

## Pruebas

1. Comparar el reloj condicionado a que se alcanzó el T90 en los cuartetos que tuvieron seguimiento completo. Cuantificar el cambio absoluto respecto de la versión estable, el error temporal y la respuesta cuando varía la duración. Un reloj constante proporciona un control negativo. Informar exclusiones y ablar la dinámica tardía para detectar atajos.
2. Aprender el beneficio de corregir frente a conservar 334R usando solo desarrollo y separación por mano. Evaluar mejoras y pérdidas de aciertos en las mismas lecturas. Conservar la categoría previa en la corrección de tiempo. Estudiar por separado la admisión de lecturas adicionales y una alternativa que permita vetar.
3. Aprender la categoría prolongada independientemente de redondear un tiempo. Evaluar falsas categorías en controles y recuperaciones anteriores a 8 s. Distinguir acertar la categoría censurada de acertar también el tiempo interno. No inferir que una detención llegó al T90 por el mero paso del tiempo.
4. Congelar el lector, sus pesos y sus límites antes de juntar las etiquetas de examen y réplica con sus decisiones. Las imágenes, los perfiles y las referencias anteriores pueden precalcularse. El lector solo recibe un video y desconoce mano, ganancia programada, categoría, tiempo físico y contrapartes.
5. Un acierto útil exige haber alcanzado el T90 en la marca de auditoría, error absoluto <0,5 s y lado correcto de 8 s. Mantener la marca original de las admisiones de 334R. Para nuevas lecturas usar la retirada estimada más 9,9 s. El lector es retrospectivo. Contar como falsos positivos las lecturas en controles y las anticipaciones, y separar los errores de lado. Cada identidad de video nueva cuenta aunque se elimine otra alarma.

## Decisión

Para reemplazar la referencia pedir cero nuevas alarmas o confusiones de lado frente a 334R en examen, réplica y regresión histórica. Exigir más aciertos útiles, mayor cobertura y menor error absoluto medio en lentos en los dos bancos nuevos por separado, sin perder aciertos globales respecto a 334R ni a la mezcla 352 en el total de ambos bancos. Presentar los cambios dentro del mismo grupo de lecturas y los resultados por iluminación. Se cuantifica la variabilidad con 10.000 remuestreos por mano dentro de cada banco y franja primaria, conservando juntas sus 16 versiones. Los resultados son técnicos y no acreditan rendimiento clínico.
