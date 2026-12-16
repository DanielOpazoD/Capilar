# Segunda iteración · Comparación fijada antes de abrir las dos réplicas

La 28 bajó el error medio frente a 27 en el primer factorial. Su diferencia frente a la mezcla fija fue pequeña. La rama con falange conservó un peso medio de 0,64 incluso con ritmos diferentes. La prueba de cambio de cámara mostró que no bastaba con aprender un único peso en todos los ambientes. Los tres exámenes se cierran aquí. Sus etiquetas y predicciones quedan fuera de los nuevos entrenamientos.

## Hipótesis

Estimar dos cantidades por separado a partir de la imagen. La primera es la presencia de un foco localizado sobre la yema (q). La segunda es la concordancia entre las variaciones de luz en yema y falange (c). Usar (1−q)×27 + q×[(1−c)×P + c×S]. P estima la duración desde el pulpejo y S utiliza también la falange. El mecanismo de admisión previo y 27 mantienen sus propias referencias. Cuando falta más de la mitad de las observaciones de algún canal de la referencia por recorte, usar P. No recuperar los rechazos anteriores.

* Entrenar q con los campos de color de 27 y los contrastes de 28. Usar únicamente los seis conjuntos de desarrollo del veto. Conservar congelados P, S, 27 y c. Comparar con el mismo procedimiento con c fijo en 0,5, y también con 27, 28, P, S y el promedio fijo optimizado de 28. Evaluar controles con los dos vetos anteriores sin cambiar umbrales.
* Usar recalibrar (144 escenas, 864 videos) sólo para la anchura del intervalo exploratorio al 90 %. Informar la fracción observada y la mediana del ancho. Calibración marginal por video, con variantes dependientes. No asumir cobertura garantizada en otro entorno.
* Contraste, 240 escenas, 1.920 videos, de ellos 480 sin relleno. La mitad con transformación adicional del sensor y movimiento del foco. La forma temporal de la luz se sortea por separado salvo en una cuarta parte de las escenas. Comparación principal de error absoluto medio entre 28B y la referencia con c fijo en 0,5, intervalo emparejado remuestreando 10.000 veces por escena. Comparar asimismo la ganancia frente a 27, los aciertos por debajo de 0,50 s sobre el total de señales, controles y los subgrupos por sensor.
* Habitual, 144 escenas nuevas de la familia de 27, 1.008 videos. Comprobar el efecto en condiciones distintas. Evaluar ambos conjuntos aunque no haya mejora en el primero. Sin uso en la aplicación.
