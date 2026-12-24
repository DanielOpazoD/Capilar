# 414–416 · Entrenamiento en Google Cloud

Se parte de 7.710 perfiles de entrenamiento hasta 408, más 764 perfiles de [415](../Formas415.md), con 660 observaciones separadas para elegir los pesos y 420 para calibrar las temperaturas. Cada red ve 38 ventanas con 124 señales de un solo video. El muestreo usa pares o tríos identificados en los objetivos, sin introducir esas etiquetas en las entradas. El examen no aporta imágenes de entrenamiento.

| Redes | Consistencia entre formas | Déficit fino |
|---|---|---|
| 0–3 | Sin penalización | Sin supervisión fina |
| 4–7 | Sí | Sin supervisión fina |
| 8–11 | Sin penalización | Sí |
| 12–15 | Sí | Sí |

Las semillas se repiten entre variantes. Se usan 40 parejas de recuperación y detención, 20 perfiles aleatorios, 12 parejas de igual T90 y 12 tríos de velocidad por actualización. Las comparaciones usan el mismo criterio de selección cada cien pasos. El nuevo reloj relativo estima diferencias en los tres intervalos de cada trío, con pérdida de orden y magnitud. La velocidad local aprende la reducción de déficit por cuarto de segundo. El reloj absoluto conserva su distribución sobre 38 instantes. La penalización de forma se aplica a la diferencia de medias y a la distancia entre las distribuciones acumuladas. No obliga a igualar el color ni sus derivadas.

En dos grupos hay una salida adicional para aprender cuántos puntos faltan para el cruce. El objetivo es cien veces el déficit menos diez puntos, con saturación a ±6 y más peso en la región sin saturación. Las cifras negativas indican una recuperación superior al 90 %. Para el conjunto solo se promedian las curvas de esa salida de las ocho redes que recibieron la supervisión. Las otras salidas usan las dieciséis. El modelo estima retrospectivamente toda la secuencia. Sus representaciones internas pueden utilizar fotogramas posteriores al instante descrito.

Cada una de las cuatro tareas de Cloud Run ejecuta una semilla de cada variante sobre una GPU L4. El máximo programado fue 2.400 pasos por red, con corte por tiempo a 170 s revisado cada cien pasos. Se enviaron los dos archivos de entrenamiento y una matriz de perfiles sintéticos. Se verificaron sus huellas y los pesos devueltos. Los archivos locales de la cuenta y las credenciales quedan fuera del paquete.

[Registro de ejecución](Nube.json) · [Huellas](matrices.json) · [Auditoría local de pesos](../verificar414.py). Los costes usan la tarifa estimada de la serie y el tiempo de espera del cliente. La factura efectiva puede diferir.
