# Capilar 426–430 · La diferencia entre estimar el tiempo y confirmar el cruce

**Resultado.** En las mismas 192 recuperaciones de 6 a menos de 8 s, el error absoluto medio de las cifras bajó de 0,418 a 0,399 s frente a 424. Hubo un acierto lento más. La cobertura lenta quedó igual. Las tres falsas alarmas de 424 persistieron. La mayor parte del beneficio apareció por debajo de 6 s.

**Decisión.** Se conserva 376 como base experimental. 430 no alcanzó la cobertura requerida y registró una confusión de lado nueva frente a 376 y una falsa alarma nueva frente a 334R. La app de iPhone sigue sin cambios. Estos son resultados en simulaciones, sin validación clínica.

[Abrir laboratorio sin conexión](Capilar430.html) · [Criterios](Plan.md) · [Decisión previa al examen](Decision430.md) · [Reproducir](Reproducir.md)

## Rendimiento en manos nuevas

Se estudiaron 960 videos de 48 manos simuladas. Hubo 384 recuperaciones, 384 detenciones antes del cruce y 192 controles sin evento. Cada fila representa una variante del simulador. Las 20 variantes de cada mano son dependientes. Hay 25 manos con guante en el operador. El examen y la réplica tienen 24 manos distintas cada uno. El muestreo concentra casos alrededor de ocho segundos, por lo que estos porcentajes no estiman prevalencia ni rendimiento en pacientes.

El origen del T90 es el inicio de la retirada del dedo del operador. La lectura revisa hasta 9,90 s tras esa retirada. Se exige error absoluto estrictamente menor de 0,5 s y lado correcto. A partir de 8 s solo cuenta reconocer una recuperación prolongada tras el cruce. Se computan las abstenciones en la cobertura y se calcula el error únicamente en las cifras emitidas.

| Lector | Cifras de 192 lentos | Aciertos lentos | Error absoluto medio | Útiles de 384 recuperaciones | Falsas alarmas de 576 controles |
|---|---:|---:|---:|---:|---:|
|376|37|24|0,548 s|57|26|
|400|31|19|0,472 s|48|10|
|406|28|21|0,469 s|49|6|
|412|33|24|0,478 s|53|4|
|418|33|24|0,478 s|52|3|
|424|34|25|0,418 s|53|3|
|**430**|**34**|**26**|**0,399 s**|**58**|**3**|

En los lentos, la cobertura fue 17,7 % para ambos modelos recientes. De las 34 cifras de 430 acertaron 26, equivalentes al 76,5 % de las cifras y al 13,5 % de todos los intentos lentos. Se midieron exactamente los mismos 34 videos que con 424. En las 384 recuperaciones, se pasó de 78 a 81 respuestas y de 53 a 58 útiles. No se perdió ningún acierto anterior de 424. En las 26 cifras lentas comunes con 376 el error bajó de 0,565 a 0,416 s.

| Tiempo simulado | Casos | Cifras 424 → 430 | Útiles 424 → 430 | Error medio de las cifras |
|---|---:|---:|---:|---:|
|2 a <6 s|96|35 → 38|27 → 31|0,394 → 0,384 s|
|6 a <7 s|96|18 → 18|12 → 13|0,345 → 0,298 s|
|7 a <8 s|96|16 → 16|13 → 13|0,502 → 0,512 s|
|8 a 8,5 s|96|8 → 8 por debajo del corte|1 → 1 prolongado|Se evalúa la categoría|

Entre 7,8 y 8,2 s solo hubo cinco respuestas útiles en 104 casos para ambos lectores. De las 56 recuperaciones en [8,0, 8,2], seis se informaron por debajo de ocho y 50 quedaron sin respuesta. En toda la banda de 8 a 8,5 s hubo 87 abstenciones, ocho cifras por debajo del corte y un prolongado correcto.

**Estabilidad.** En el examen, los aciertos lentos pasaron de 8 a 9 y las respuestas útiles totales de 20 a 24. En la réplica se mantuvieron 17 aciertos lentos y las útiles aumentaron de 33 a 34. En 10.000 remuestreos estratificados por serie y banda, tomando manos completas, los intervalos descriptivos del 95 % frente a 424 fueron de 0 a +3 aciertos lentos, de −0,064 a +0,025 s de cambio de error y de +1 a +10 respuestas útiles totales. La diferencia de error lento sigue siendo incierta.

## Falsas alarmas y oportunidades perdidas

Las tres falsas alarmas se concentraron en la réplica y en CRF 28, dos detenciones al 89 % y una al 89,9 %. Son las mismas que en 424. No hubo alarmas sin evento ni confirmaciones anteriores al cruce. Se eliminaron 23 alarmas de 376 sin añadir otras frente a ese lector. Hubo una nueva subestimación de un prolongado frente a 376, aun cuando el total de esas confusiones bajó de doce a ocho. [Alertas por archivo](Alertas430.csv).

En las tres alarmas, la red dio puntuación mayor al video de la pareja que sí cruzó. La política aceptó ambos desenlaces. Solo una de las tres cifras de las recuperaciones correspondientes resultó útil.

**Análisis exploratorio posterior al examen.** De las 158 abstenciones lentas, 102 se explican por posible detención, 22 por contradicción óptica, 20 por incertidumbre sobre el lado y 14 por evidencia insuficiente. En 63 la mediana interna se encontraba bajo ocho y a menos de medio segundo de la referencia. Solo es posible identificar esos 63 con el desenlace conocido. En 41 de esas parejas el umbral interno 0,5 separaba ambos desenlaces, en 15 aceptaba ambos y en siete omitía la recuperación.

Aceptar sin más, en las abstenciones, una puntuación de evento ≥0,5 y una mediana inferior a ocho habría añadido 84 falsas alarmas y 37 subestimaciones de prolongados. El diagnóstico no modificó la política. [Omisiones](Omisiones430.json) · [Parejas](Pares430.csv).

## Por qué importa separar velocidad y tiempo

En las 12 manos de velocidad, se probaron 96 tríos con T90 de 6,5, 7,5 y 8,5 s, y 144 parejas con un T90 igual pero formas diferentes. Son lecturas internas para todos los casos, incluidas las abstenciones. La separación ideal es 2 s y el cambio ideal al variar la forma es cero.

| Reloj interno | Separación media (s) | Error individual medio (s) | Cambio absoluto con la forma (s) |
|---|---:|---:|---:|
| Mediana 418 | 0,831 | 0,507 | 0,307 |
| Mediana 424 | 1,002 | 0,498 | 0,353 |
| Reloj anclado 424 | 1,308 | 0,525 | 0,535 |
| Reloj congelado con origen 426 | 1,687 | 0,769 | 0,844 |
| Mediana de las redes nuevas | 1,053 | 0,530 | 0,412 |
| Reloj anclado de las redes nuevas | 1,398 | 0,560 | 0,573 |

El reloj relativo de 418, antes de asignarle un origen, captó 1,851 s de la diferencia real. El origen independiente de 426 conservó buena parte de esa sensibilidad. A cambio, su error individual aumentó frente a la mediana de 418. El intervalo del 95 % para ese aumento fue de 0,155 a 0,388 s remuestreando las 12 manos. La dependencia de la forma también aumentó. Esta es la razón para mantener limitado el peso del auxiliar. [Estimación del origen](Ancla426.md) · [Diseño](Velocidad430.md) · [Resultados](Velocidad430.json).

## Qué se pierde al comprimir

Cada recuperación tiene una escena equivalente que se detiene antes del 90 %. En 67 de 384 pares las imágenes seguían indistinguibles hasta el cruce programado, en 14 hasta medio segundo después y en siete hasta un segundo después. Un par fue idéntico hasta el final, con etiquetas de 5,867 s y detención al 89 %. En ese par ningún algoritmo que use solo los píxeles puede acertar los dos desenlaces. Se mantuvieron ambos registros.

Otra comparación mira exclusivamente los 15 cuadros desde el cruce. Son 192 escenas, cada una codificada dos veces. Con compresión más intensa, la fracción mediana de muestras de luminancia distintas entre recuperación y detención cayó del 33,0 % al 6,0 %. La de crominancia cayó del 21,9 % al 3,8 %. El pico mediano de diferencia aumentó de 8 a 13 niveles de código. En 16 escenas, los 15 cuadros resultaron indistinguibles en CRF 28. En CRF 18 eso no ocurrió en ninguna. Es una medida de la imagen completa. Los píxeles diferentes pueden corresponder también al códec y no identifican por sí solos el tejido que se recupera. [Protocolo de imagen](Diseno430b.md) · [Datos por par](Pixeles430b.json).

## Qué aportó cada cambio

El ensayo de 427 y 428 comparó cuatro combinaciones de entrenamiento con cuatro semillas por combinación. Cada efecto es la diferencia media entre las dos combinaciones con el cambio y las dos sin él. Los intervalos reflejan el remuestreo de manos del simulador. No incluyen la variación de volver a entrenar con otras semillas. Estas métricas internas se calcularon sobre recuperaciones y detenciones emparejadas, antes de aplicar la regla final.

- **427, separar los desenlaces.** La pérdida de frontera redujo en 10,9 puntos porcentuales las parejas donde las dos puntuaciones alcanzaban 0,5. El intervalo fue de −15,4 a −6,9 puntos. El error Brier bajó 0,0084. La proporción de parejas bien separadas solo subió 1,4 puntos, con un intervalo de −2,2 a +5,2. Parte de la reducción puede corresponder a rechazar también al positivo.
- **428, compensar la compresión.** El cambio absoluto de puntuación entre las dos codificaciones se redujo en 0,0156. El error Brier global subió 0,0048 y la proporción de parejas bien separadas cayó 3,0 puntos. El error Brier en CRF 28 cambió −0,0022, con intervalo de −0,0075 a +0,0029. Que las dos versiones concuerden más no demuestra que se haya recuperado información útil.
- **429, seleccionar por contexto.** Sin el especialista quedaron 55 respuestas útiles frente a 58 con él. La diferencia provino de los rápidos. Al excluir el reloj fijo se mantuvieron los 26 aciertos lentos y el error pasó de 0,3987 a 0,3989 s. La contribución del ancla fue pequeña. [Especialista](Especialista429.md).
- **430, decisión final.** Los brazos de referencia y de compresión aislados alcanzaron 27 aciertos lentos cada uno. El conjunto obtuvo 26. Se mantuvo el conjunto previsto. En el lector completo, 39 de las 192 recuperaciones menos comprimidas tuvieron respuesta útil, frente a 19 de las 192 más comprimidas. Solo 14 escenas fueron útiles en ambas versiones.

[Contrastes por componente](Factorial430.json) · [Auditoría](Auditoria430.json) · [Todos los lectores](Resultados430.json) · [Predicciones por video](Evaluacion430.csv)

## Próxima serie propuesta

1. **432.** Estimar la probabilidad de que la cifra esté a menos de 0,5 s de la referencia y corresponda al lado correcto. Separarla de la probabilidad de que exista recuperación. Construir las etiquetas con predicciones de manos excluidas del ajuste.
2. **433.** Comprobar si el área del cambio persistente en el pulpejo aporta evidencia adicional al pico de intensidad. Usar regiones no comprimidas como controles ópticos y separar brillo local de cambio distribuido.
3. **434.** Investigar cuándo abstenerse por falta de información después de la compresión. Comparar con captura directa bajo la misma luz en cuanto se disponga de grabaciones reales emparejadas.
4. **435.** Comparar por separado la recuperación entre 7 y 8 s y el estado prolongado. Penalizar los casos que se adelantan al cruce, especialmente entre 7,8 y 8,2 s.
5. **436.** Medir en manos nuevas las alarmas adicionales por cada cifra rescatada. Contrastar contra 376, 424 y 430, con desglose por compresión y velocidad. Conservar una evaluación real independiente.

## Ejecución y límites

Cuatro GPU NVIDIA L4 de Google Cloud entrenaron 16 redes con 38.400 actualizaciones y 7.372.800 presentaciones sobre 10.010 perfiles de entrenamiento sintéticos. Se reservaron 660 perfiles de verificación y 420 de calibración. El coste de cómputo y espera estimado fue USD 0,53 en la ronda y USD 36,24 acumulados según el registro del piloto. No es una factura. Se retiraron las dos tareas, el depósito y la cuenta temporal. Los servicios y permisos revisados volvieron al estado inicial. [Método de entrenamiento](nube/README.md) · [Registro](nube/Nube.json).

El [sello](Sello430.json) identifica el modelo y la evaluación principal. El diagnóstico de omisiones se hizo después. La reserva 2.1.5 permaneció excluida. El ZIP contiene los pesos nuevos, los análisis y la reproducción de las métricas. Leer videos desde los píxeles requiere las dependencias y los lectores históricos del repositorio.

Pasaron 55 pruebas automáticas. Se repitió la lectura desde los píxeles en [164 MP4 seleccionados](Paridad430.json), incluidas todas las respuestas de 430, para contrastar la inferencia por archivo con la de lotes. El laboratorio se probó sin conexión a anchuras de 320, 390, 768 y 1.200 píxeles.
