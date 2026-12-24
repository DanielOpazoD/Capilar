# Capilar 438–442 · Reconocer la recuperación antes de detener el reloj

**Decisión. Mantener 376 como base experimental.** El candidato 442 identificó dos prolongados que 436R omitía. También clasificó como prolongado un T90 de 7,967 s. En rellenos de 6 a menos de 8 s conservó las mismas 37 cifras y los mismos 30 aciertos. No hay evidencia de una mejora general del tiempo ni de la cobertura puntual. La aplicación del iPhone permanece sin cambios.

[Laboratorio de 960 tomas](Capilar442.html) · [Prueba humana de 12 videos](Observador.html) · [Mapa del problema](Mapa.md) · [Reproducción](Reproducir.md)

## Primera pregunta · ¿Cómo se reconoce el final?

El observador experimental 441 examina lo que cambia antes, durante y después de cada momento posible. Compara puntos del centro y la periferia y busca una transición que explique la secuencia completa. La posición se traduce a segundos después de localizar el cambio. La red 438 formula una pregunta distinta. Dado el inicio visible, ¿se parece más el resto de la señal a una continuación de la recuperación o a una detención? Dos predicciones del mismo prefijo permiten inspeccionar esa diferencia.

Ambos mecanismos son hipótesis. Una persona podría usar la desaparición de una mancha, el contraste con el entorno, el cese del cambio o una combinación. El cronómetro registra la elección. No sabemos en qué porcentaje de recuperación se detendría cada persona. El piloto permite comprobarlo indirectamente frente al T90 simulado y explorar la diferencia entre contar mentalmente y usar un cronómetro visible. No hubo respuestas humanas nuevas en esta ronda.

## Examen sellado

Dos series de 24 manos simuladas inéditas. Cada una de las 48 manos aporta 20 variantes dependientes. Se comparan 384 recuperaciones, 384 detenciones y 192 controles sin evento. Los resultados de desarrollo de los [cuatro bancos anteriores](Decision442.md) no se suman a este examen.

| Lector | Cifras 6–<8 s / 192 | Aciertos en esas 192 | Error absoluto medio | Prolongados correctos / 96 | Útiles / 384 | FP / 576 |
|---|---:|---:|---:|---:|---:|---:|
| 376 | 27 | 14 | 0,5601 s | 1 | 38 | 20 |
| 424 | 35 | 21 | 0,4596 s | 0 | 46 | 7 |
| 430 | 36 | 28 | 0,4057 s | 0 | 55 | 7 |
| 436 | 36 | 30 | 0,3768 s | 0 | 57 | 7 |
| 436R | 37 | 30 | 0,3930 s | 0 | 57 | 7 |
| **442** | **37** | **30** | **0,3927 s** | **2** | **59** | **7** |

La cobertura de cifras lentas fue 19,3 %. Entre las cifras emitidas acertó el 81,1 %. Contando las abstenciones, solo 15,6 % de los rellenos lentos obtuvo una cifra correcta. El error se mide sobre las cifras emitidas. Frente a 436R la diferencia de error fue −0,0003 s. El intervalo percentil del 95 % por remuestreo de manos fue de −0,0141 a +0,0122 s. En el examen el error aumentó y en la réplica disminuyó. La diferencia total de respuestas útiles fue +2, con intervalo de 0 a +5. No se debe interpretar el cambio como una ganancia demostrada en pacientes.

| T90 simulado | Referencia 436R | 442 | Qué ocurrió |
|---|---:|---:|---|
| Menos de 6 s | 27/96 | 27/96 | 44 cifras en ambos lectores |
| 6 a menos de 7 s | 23/96 | 23/96 | Error de 0,399 a 0,404 s |
| 7 a menos de 8 s | 7/96 | 7/96 | Error de 0,372 a 0,351 s, solo ocho cifras |
| 8 a 8,5 s | 0/96 | 2/96 | Dos prolongados reconocidos, tres subestimados y 91 abstenciones |

En 7,8–8,2 s se pasó de 2 a 4 respuestas útiles entre 104. Los tres casos nuevos fueron T90 de 8,000, 8,100 y 7,967 s. El último se encuentra un cuadro antes del límite a 30 fps. Sigue contando como fallo. Se conservaron las siete falsas alarmas en controles de 436R. Hubo una alarma que 376 evitaba y un error nuevo de categoría frente a 436R. La regla de promoción falla aunque el total de respuestas útiles mejore. No hubo confirmaciones anteriores al cruce.

## Segunda pregunta · ¿Dónde se pierde la señal?

En 384 escenas históricas se pudo reconstruir el RGB original y comprobar su identidad antes de codificar. El índice de rojo respecto al verde en la huella fue mayor en la llegada que en el control en las 384. En las 192 escenas lentas con compresión alta se mantuvo ese orden en 110 cerca del T90 y 156 al observar un segundo después. Usamos la máscara, la pareja y el tiempo verdaderos del simulador exclusivamente en este diagnóstico. No se conoce ese instante en una toma real. [Datos y límites de 439–440](Tejido439.md).

En el banco nuevo, el resultado de 442 cambió al codificar de dos maneras exactamente la misma entrada.

| Codificación de 442 | Cifras lentas / 96 | Aciertos lentos / 96 | Útiles / 192 | FP / 288 |
|---|---:|---:|---:|---:|
| CRF 18, menor compresión | 26 | 21 | 41 | 0 |
| CRF 28, mayor compresión | 11 | 9 | 18 | 7 |

Ocho escenas lentas acertaron con ambas codificaciones, 13 solo con menor compresión y una solo con mayor compresión. La diferencia neta fue de 12 aciertos, con intervalo de 6 a 19 al remuestrear manos. Las siete falsas alarmas fueron detenciones en cinco manos. La prueba de codificación fue un diagnóstico posterior. No implica que cambiar un ajuste del iPhone reproduzca estas magnitudes. [Comparación emparejada](Codificacion442.json).

## Tercera pregunta · ¿Qué separa los desenlaces y qué cambia la decisión?

- **Ordenar no basta.** En 384 pares, el margen de reconstrucción ordenó 351 correctamente, empató dos e invirtió 31. La red conjunta ordenó 355 y el observador 349. Pueden distinguir cuál es más probable al ver ambas puntuaciones y aun así aceptar o rechazar los dos videos por separado. En dos pares los píxeles no diferían dentro de la ventana disponible.
- **La complejidad no dio una ventaja clara.** Para cruce, Brier de 0,1203 en el conjunto, 0,1194 con resúmenes, 0,1198 con la cola temporal y 0,1235 con reconstrucciones. Menor es mejor. En la ablación temporal hubo dos prolongados correctos sin el nuevo error de lado. Elegirla después de observar el examen introduciría sesgo. No fue promovida.
- **Riesgo de corrección.** La cabeza de daño tuvo Brier 0,0830 frente a 0,0850 constante. Predijo 12,6 % de beneficios frente a 21,5 % observados entre llegadas anteriores al corte. La calibración de beneficio requiere trabajo. La política final corrigió cuatro cifras lentas sin cambiar los aciertos.
- **El observador fue demasiado conservador en este banco.** Al retirarlo se consiguió una cifra lenta acertada adicional y otro prolongado correcto, con las mismas siete falsas alarmas y el mismo caso de lado incorrecto. En desarrollo sí evitó errores. La discrepancia aconseja medirlo de nuevo.
- **Movimiento.** En 96 comparaciones de llegadas donde se intervino el movimiento, 25 cambiaron de respuesta o categoría. Se perdieron 16 respuestas útiles y se ganaron tres. Al intervenir la iluminación en otras 96 comparaciones hubo nueve cambios, cero pérdidas y seis ganancias útiles. Las manos intervenidas en cada eje difieren. [Diseño](Diseno442.md) · [Auditoría de decisiones](Auditoria442.json).

## Señales exploratorias tras el examen

Se extrajeron 35 imágenes por video, desde 1 hasta 9,5 s tras la retirada detectada. La pérdida de luminosidad global fue mayor en la versión con atenuación en 192 de 192 comparaciones de llegada o detención. En movimiento, la mediana del cambio de signos opuestos fue mayor con desplazamiento añadido en solo 100 de 192. Al comparar con una referencia inicial de cuatro muestras el conteo subió a 116 y con el percentil 95 de los cambios entre muestras llegó a 138. Son ordenaciones de puntuaciones de dos versiones de la misma escena. La extracción opera en una toma, pero esta prueba no proporciona un umbral de clasificación individual. No se usaron estas señales para elegir el resultado de 442. [Medidas de movimiento](Movimiento442.json).

## Qué probar después

1. **444.** Conservar las ramas temporal y sin observador como candidatas de prueba antes de generar el nuevo banco. Registrar los fallos que solo evita cada una.
2. **445.** Estimar un instante candidato y verificar la dirección del contraste de la misma zona entre 0,5 y 1,5 s después. Comparar contra un testigo exterior y una detención reconstruida. La confirmación posterior no debe desplazar el tiempo de cruce registrado.
3. **446.** Medir desplazamiento de textura y cambio local tras registrar cada zona. Mantener separadas las estimaciones de movimiento global y deformación.
4. **447.** Estimar la incertidumbre del lado del corte. Mantener el umbral de 8 s y evaluar una salida de intervalo cuando el desplazamiento de un cuadro cambia la categoría. No contar intervalos como cifras correctas.
5. **448.** Contrastar la misma escena antes y después de la compresión, con nuevas manos y una reserva separada de capturas reales de iPhone cuando existan. Incluir repetición humana ciega para comprobar reproducibilidad.

## Alcance

El programa observa el pulpejo y cuenta desde el inicio estimado de la retirada. Se evalúa retrospectivamente hasta 9,90 s. Se exige error estricto menor de 0,5 s y lado correcto para las cifras. Cada decisión utiliza una única toma. Los controles emparejados se emplean para entrenar o auditar. No se abrió la reserva 2.1.5 ni se modificó la aplicación móvil. No se realizó una validación clínica, una prueba de superioridad humana ni una comparación directa con la cámara de un iPhone.

Cuatro GPU NVIDIA L4 en Google Cloud ejecutaron 16 redes y 28.800 pasos. El coste estimado de cómputo con espera fue de USD 0,135, acumulado estimado USD 36,60, sujeto a la factura. Se eliminaron los dos trabajos, el almacenamiento y la cuenta temporal y se comprobaron los servicios y roles iniciales.

Pasaron 59 pruebas automáticas. Las 151 relecturas individuales coincidieron con las decisiones por lotes, con discrepancia temporal máxima inferior a 0,000001 s. Se comprobaron ambos paneles en Chrome local. Safari queda pendiente.

[Protocolo](Plan.md) · [Datos por archivo](Evaluacion442.csv) · [Alarmas por referencia](Alertas442.csv) · [Entrenamiento](nube/README.md) · [Resultados completos](Resultados442.json)
