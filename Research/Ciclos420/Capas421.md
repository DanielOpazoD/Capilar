# 421 · Buscar el origen de la inversión

Se estudió exclusivamente la generación 418 sobre su banco ya abierto. En cada una de las 16 redes se tomaron las representaciones estandarizadas, la proyección y las salidas de cinco bloques temporales. Se ajustó una lectura lineal regularizada por etapa sobre los perfiles válidos de 400, 406 y 412. Se comparó la diferencia de puntuaciones entre recuperación y detención en las 380 parejas de 418 con dos perfiles válidos.

De las 380 parejas se ordenaron bien 350 a la entrada, 349 en la proyección y 349, 348, 348, 349 y 350 tras los bloques. Hay dos empates en cada etapa. Las sondas tienen parámetros distintos. Que las cuentas globales sean similares no garantiza que los mismos pares se hayan interpretado igual.

## Falsa alarma del 88 % en la mano 30901017

En este caso la mediana de las zonas normalizadas ya estudiada en 418 daba el signo correcto. La sonda sobre la entrada completa de 124 señales ya favorecía erróneamente la detención. La misma inversión se observa en todos los bloques. No hay fundamento para señalar una única capa dañada.

Como segunda prueba se intercambiaron ventanas entre los dos registros. La medida fue el margen de la clase de recuperación frente a las dos alternativas en la salida de la red, restando el margen del control al de la recuperación y promediando las 16 redes. El signo positivo conserva el orden. El resultado original fue −4,063 y el intercambio completo dio +4,063, como se esperaba. Al intercambiar solo las primeras 22 ventanas de entrada se obtuvo −2,691. Al intercambiar las 16 finales, de 6 a 9,75 s, se obtuvo +2,691. El signo del efecto se mantuvo en las cinco capas. La arquitectura es retrospectiva, por lo que las representaciones tardías también contienen información previa.

| Señales intercambiadas desde el segundo 6 | Margen |
|---|---:|
| Reloj previo y resúmenes de esa lectura | −0,873 |
| Gradientes y continuidad regional | −1,350 |
| Color | −2,763 |
| Reloj y gradientes | +2,109 |
| Reloj, gradientes y color | +3,465 |

La combinación de canales se eligió después de observar las sustituciones individuales. Es una explicación exploratoria de sensibilidad. Esas combinaciones artificiales podrían no producirse en una grabación real. Tampoco prueban interacción estadística. En la inferencia de 424 se mueve únicamente el reloj inicial medio segundo hacia cada lado, sin cambiar la retirada ni tomar información de otro video.

[Sondas e intercambios por etapa](Capas421.json) · [Cambios por grupo de canales](Canales421.json)
