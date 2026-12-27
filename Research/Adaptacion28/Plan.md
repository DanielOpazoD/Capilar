# Ronda 28 · Plan fijado antes de puntuar los tres exámenes

Objetivo principal de ingeniería. En el factorial ciego, comparar el error absoluto medio de 28 con el de la mezcla fija de los mismos cinco lectores. Mantener la admisión de 27 y usar las mismas observaciones. Se registran también la comparación con 27, el número de aciertos con error estrictamente inferior a 0,50 s, cobertura, percentil 90, errores mayores de 1,5 s y falsos positivos. Los controles no tienen recuperación. Las abstenciones en señales no cuentan como aciertos.

El T90 de referencia se cuenta desde la retirada del operador, según la recuperación del 90 % de la fracción de sangre simulada. El estimador recibe parches obtenidos del MP4. No tiene acceso a la escena, el momento verdadero, la cámara, la variante, el tono de piel ni los tiempos del simulador.

## Desarrollo

* Aprende aporta 300 escenas de seis variantes. AA, AB, BA y BB cruzan los ritmos A y B en yema y falange manteniendo la anatomía y la recuperación. En la mitad de las escenas A coincide con el relleno. Hay una versión adicional con uno o ambos focos apagados y otra sin relleno. Hay ruido independiente en cada video. La curva de color terminal y el seguimiento son los de 27.
* Se afinan dos redes de duración por representación. Se suman cuatro redes para estimar el tiempo de la luz, independientemente en cada zona. La coincidencia se estima con un clasificador de relaciones espaciales y temporales y los dos relojes auxiliares. La calibración de la coincidencia usa ajuste, con 108 escenas de cinco variantes. La primera mezcla que se probó en desarrollo antes de añadir los relojes no superó el error de la combinación fija.
* Para aprender el peso se usan ajuste y los antiguos bancos cruzados, auditoría, reto y visibilidad. Se agrupa por escena al excluir datos de cada pliegue. Todos los bancos de 26 y 27 pasan a ser desarrollo. No usar la reserva 2.1.5. La serie escala, con 96 escenas de tres variantes, sólo determina la escala del intervalo exploratorio del 90 % y los cortes del ensayo secundario de abstención.
* No ajustar parámetros con los exámenes siguientes. Guardar las huellas de las redes, detectores, mezcla y escala antes de la evaluación.

## Exámenes

1. Ciego, 240 escenas nuevas y ocho variantes por escena. El mismo pulpejo recibe A, A, B y B mientras la falange recibe A, B, A y B. Se añaden iluminación local A0, imagen sin foco 00 y dos nulos AA y AB. Se contrasta AA con AB y BB con BA, sin cambiar el reloj de la luz de la yema. La amplitud de la falange puede diferir. Se incluye un análisis de los casos en que A coincide con la recuperación.
2. Cambio, 120 escenas con el mismo diseño, foco que se desplaza, distribución asimétrica, gama de colores ampliada, otra transformación de cámara y mayor compresión.
3. General, 180 escenas con las siete condiciones de 27 y nuevas semillas, cuatro recuperaciones y tres controles. Se mantiene la iluminación especular del simulador de 3D. Aquí no se etiqueta artificialmente la coincidencia. Se informa por separado.

Medir la clasificación de coincidencia sólo en las cuatro versiones factoriales con seguimiento válido. Comparar el área ROC, la puntuación de Brier y las decisiones por pareja. Medir también las diferencias en el peso aplicado, que no equivale a la probabilidad de coincidencia. Se reagrupan 10.000 veces las escenas completas para calcular intervalos emparejados del 95 %. Se informan por separado las diferencias al cambiar de fuente de video. No interpretar los resultados como validación clínica.

El análisis secundario compara 27B, el nuevo veto y la intersección de ambos. Se exige un máximo del 5 % de aciertos perdidos a cambio de reducir como mínimo a la mitad los falsos positivos respecto a 28. El corte principal es el percentil 2 de la puntuación entre las señales leídas de escala. El percentil 10 es una comparación secundaria. Mantener fuera de la app cualquier método sin suficiente evidencia en videos independientes.
