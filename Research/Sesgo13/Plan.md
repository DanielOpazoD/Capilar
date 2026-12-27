# Capilar 2.1.13 · Plan de evaluación del retraso

## Qué se compara

La referencia es 2.1.12, commit `d83b8c7`. Los resultados anteriores de Cruce12 se consideran desarrollo. Se usan las 131 cifras de sus dos series para contrastar ideas y comprobar la implementación. Se excluyen las respuestas humanas, las grabaciones privadas y la reserva 2.1.5. Se considera una unidad por escena. La misma maniobra con otra compresión sigue siendo una observación pareada.

Las dos series nuevas se fijaron en `3351dbb`. Cada una contiene 240 recuperaciones generales, 160 con contraste desigual, 40 cortes y 200 controles, la mitad con luz coloreada. En cada grupo el 50 % de los operadores lleva guante. La serie general incluye 120 recuperaciones rápidas y 120 lentas. Los originales sintéticos ya están codificados. Cada uno se recodifica desde su original en H.264 CRF 18 y CRF 26 con los mismos tiempos de cuadro. Se generan las imágenes y se ejecuta la referencia sin consultar sus resultados para diseñar la corrección. Se congela el candidato antes de examinar el rendimiento de las series nuevas. Se analiza prueba y luego réplica con el mismo código y los mismos umbrales.

## Hipótesis y decisión

Un píxel repetido puede retrasar el descenso del color registrado. Comparar el cruce actual con un segundo cruce al 90 % en el mismo pulpejo. Enlazar dos cambios RGB observados solo si el píxel conserva su posición en la imagen y su cuadrante durante toda la pausa y cambian al menos dos de los otros tres cuadrantes antes del salto final. No se reconstruye el tiempo tapado. Se conserva el primer movimiento de retirada. El candidato usa la misma proyección, filtrado, mediana final y regresión isotónica. La asíntota ajustada nunca fija el tiempo del cruce.

El margen interno es el mayor entre 0,15 s y el 5 % del cruce original. Se exige que la pausa completa dure como máximo el menor de un segundo y tres márgenes. Se interpola en la ventana de un margen alrededor del cruce, con 0,10 s de extensión por el filtro. El pico y la referencia final se excluyen. Al menos dos sectores deben contribuir. Se exige que el cruce alternativo esté tras T80, dentro de la banda original, a una distancia entre medio cuadro y un margen del cruce original. Se excluyen los intervalos, alertas RGB, discrepancias extremas y vías de color compensado o cociente local. Las dos medidas son dependientes.

Se mantiene el valor observado principal. La nueva estimación se evalúa en paralelo y se muestra identificada como experimental. Para comparar el uso de esta opción en la serie completa, si se abstiene se utiliza el tiempo original. Ninguna corrección reactiva un rechazo, cambia la región, estrecha el intervalo ni transforma una banda en cifra. Nunca se escoge el método por su cercanía a la etiqueta.

## Criterios y límites

- Comparar por archivo todos los campos preexistentes de ambos motores. Exigir las mismas lecturas, cifras, rechazos, coordenadas, retiradas, bandas y FP. Una banda en un control también cuenta como FP. Contar por separado cada corrección, error residual y error nuevo, sin compensarlos entre sí.
- La referencia es el tiempo programado después de descontar el desfase hasta el primer fotograma de retirada. Un tiempo queda fuera si su valor interno o su presentación en centésimas difieren en más de 0,15 s o el 5 % de la referencia, el mayor. Medir sesgo firmado, error absoluto medio y cambios de sentido por calidad. Medir también guante, vecinos, duración y tipo de escena.
- Para recomendar estudiar un cambio de presentación principal se exige cero errores añadidos, cero pérdidas y cero aumentos de FP en ambas series. Exigir además disminución de error medio y del valor absoluto del sesgo en los originales de cada serie, sin empeorar el error medio en cada tipo de copia. Si falla, informar el fallo y conservar el cruce principal sin modificación. No cambiar umbrales con la réplica. La decisión sobre el valor principal sigue reservada.
- Comprobar por separado señales continuas, pausas comunes verdaderas, muestreo irregular, cambios de zona y retenciones artificiales. Las simulaciones no validan resultados en personas.

## Enmienda tras la primera prueba y antes de consultar la réplica

La compilación 32 mejoró el error en la primera serie de vídeos. Sin embargo, en un ensayo adverso de redondeo digital empeoró 130 de 240 señales actualizadas en cada fotograma. Por eso se estudia una única protección adicional. Exigir que al menos un canal del píxel salte más de una unidad digital al final de la pausa. El número procede de la resolución entera de los fotogramas RGB. Los demás criterios se mantienen. Se exige que la variante protegida deje intactas las 240 señales de actualización continua y que conserve una reducción del error medio en los originales de la primera serie.

Las dos versiones se compararán en la réplica, conservando la comparación fijada para la compilación 32. La primera serie pasa a considerarse de desarrollo para la variante protegida. Se fija además una confirmación con 320 escenas nuevas para la compilación 33, con 200 completas, 20 cortes y 100 controles, cada una en tres calidades. Se registrarán la proporción de cifras revisadas, el error medio y el sesgo con signo, incluso si la protección reduce la ventaja. Se mantienen los criterios estrictos anteriores para cualquier propuesta de uso principal. No se modificarán más los umbrales y el cálculo se entrega solo como contraste experimental.
