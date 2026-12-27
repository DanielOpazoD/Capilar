# Capilar 402–406 · ¿Cuánto sigue el reloj al pulpejo?

[Abrir el laboratorio](Capilar406.html) · [Comparar los cuadros](Cuadros406.html) · [Protocolo](Plan.md) · [Decisión previa](Decision406.md) · [Reproducir](Reproducir.md)

**Conservo 376 como base experimental.** El candidato 406 mejora de 15 a 25 aciertos frente a 400 entre 7 y menos de 8 s. Las tres falsas alarmas de 400 reaparecen en los mismos archivos. Una de ellas es nueva frente a 376. Al otro lado del límite, de 192 recuperaciones solo una se reconoce correctamente como prolongada. El candidato incumple el criterio de seguridad por archivo. La aplicación y la reserva 2.1.5 siguen intactas.

## Examen cerrado antes de puntuar

Desde el primer movimiento de retirada del operador se observan 9,90 s de forma retrospectiva. La referencia es el cruce del 90 % programado en el simulador. Por debajo de 8 s se exige cifra en el lado correcto y error absoluto estrictamente menor de 0,5 s. Desde 8 s se exige confirmar el cruce y reconocer la categoría prolongada. Una abstención nunca suma como acierto. La duración del video por sí sola no acredita recuperación.

| Resultado en los mismos 960 intentos | 376 | 400 | 406 |
|---|---:|---:|---:|
| Cifras entre 7 y menos de 8 s, de 192 | 27 (14,1 %) | 25 (13,0 %) | 29 (15,1 %) |
| Aciertos estrictos en ese tramo, de 192 | 22 (11,5 %) | 15 (7,8 %) | 25 (13,0 %) |
| Error absoluto medio en las cifras de ese tramo | 0,334 s | 0,415 s | 0,292 s |
| Prolongados correctos, de 192 | 1 | 1 | 1 |
| Prolongados clasificados por debajo de 8 s | 12 | 10 | 10 |
| Respuestas útiles entre las 384 recuperaciones | 23 (6,0 %) | 16 (4,2 %) | 26 (6,8 %) |
| Falsas alarmas en 576 controles | 7 | 3 | 3 |
| Confirmaciones antes del cruce | 0 | 0 | 0 |

Son 48 manos simuladas, en dos series de 24, con 20 intentos relacionados por mano y 952 archivos distintos por huella. Se conservaron las repeticiones y las abstenciones. Ninguna mano comparte semilla con las 9.704 observaciones de desarrollo. Las dos series usan el mismo generador. La distribución de guantes es desigual. No hay validación clínica ni comparación con observadores humanos.

En examen, los aciertos de 376, 400 y 406 fueron 12, 8 y 11. En réplica fueron 10, 7 y 14. Frente a 400 se ganaron cinco aciertos al cambiar la cifra y cinco al medir archivos antes rechazados. Se perdió una cifra fallida. En los 24 videos con cifra común el error bajó de 0,395 a 0,301 s. Las ganancias se concentraron en seis manos. Con 10.000 remuestreos por mano, serie y lado, el intervalo del 95 % para la diferencia de aciertos fue de +3 a +18 frente a 400 y de −5 a +11 frente a 376. La diferencia de cobertura frente a 400 osciló entre −1 y +10 cifras. El avance sobre 376 es incierto.

## Por qué se frena la promoción

- **Tres detenciones confundidas con recuperación.** Todas ocurrieron con curvas Hill, guante, sin movimiento añadido y compresión más fuerte. Las tres versiones menos comprimidas se rechazaron. En la detención al 88 % de la mano 30701015, 376 se abstuvo, 400 dio 6,87 s y 406 modificó la cifra a 7,10 s. El reloj corrigió el tiempo sin volver a descartar la hipótesis de detención. Las otras dos se detuvieron al 89 y 89,9 %. Ninguna alarma en los 192 casos sin evento.
- **Mismo total de confusiones, distintos videos.** Frente a 400 se evitó una subestimación y se agregó otra. En la mano 30702010 el rescate regional convirtió una abstención de 400 ante un cruce de 8,067 s en una cifra de 7,383 s. Tanto la estimación de separabilidad como el acuerdo regional eran altos. Reconocer que hay avance no basta para fecharlo.
- **Concentración hacia el centro.** En las 29 cifras elegidas por 406 entre 7 y menos de 8 s, decir siempre 7,5 s lograría 29 aciertos y 0,223 s de error medio. Ese control conoce el intervalo a posteriori y no resuelve la selección. El sesgo medio de 406 fue de −0,229 s. En desarrollo, fuera de 7 a 8,5 s, las respuestas útiles bajaron de 391 con 400 a 330 con 406. Estos resultados desaconsejan generalizar el peso del especialista.

[Contabilidad](Resultados406.json) · [Errores por archivo](Alertas406.csv) · [Selección y control constante](Balance406.json) · [Lecturas por video](Evaluacion406.csv) · [Decisiones por compresión](Pares406.json)

## Las cinco intervenciones

1. [402 · Reconstruir contraste](Compresion402.md). En 120 parejas históricas de verificación el error de contraste bajó de 2,574 a 2,560 unidades y se introdujo un cambio medio de 0,283 en la referencia de mejor calidad. Se conservaron las señales originales junto a las reconstruidas.
2. [403 · Examinar la evolución de 13 zonas](Optica403.md). Se añadieron pendientes antes y después del posible final, acuerdo entre centro y periferia y un testigo exterior. La pendiente aislada también aparece en detenciones. Los cuatro brazos recibieron estas variables, así que no se puede atribuir a 403 una ganancia aislada.
3. [404 · Entrenar por duración](nube/README.md). Se compararon cuatro semillas por combinación de reconstrucción y entrenamiento especializado. En los cuatro brazos, general, reconstrucción, especialista y ambos, hubo respectivamente 18, 19, 26 y 25 aciertos de 192. La decisión integrada se fijó antes de abrir el banco. Al retirar de esa decisión el reloj especializado quedaron 21 aciertos. Las variantes son diagnósticas.
4. [405 · Estimar qué se puede distinguir](Informacion405.md). En las 96 parejas de menor puntuación, 400 separó recuperación de detención en el 51,0 % según el margen prefijado. En las 96 de mayor puntuación lo hizo en el 87,5 %. El error de Brier fue 0,149 para esa tarea. Eliminar por separado la condición de separabilidad o el voto regional dejó iguales los recuentos principales de 406. No se demostró un beneficio de esos filtros en esta prueba.
5. [406 · Comparar la señal directa con el MOV](Camara406i.md). Se procesaron 128 películas sintéticas a través de la ruta Swift en Mac y se alinearon 46.592 pares de cuadros. Desplazar ocho cuadros la retirada conservó el perfil directo, pero en el MOV la media de tres cambios tardíos pasó de dar señal en 30/32 recuperaciones y 6/32 controles a 0/32 y 0/32. Es una prueba del codificador con textura fija y un indicador simple, separada del T90. Falta una toma sincronizada de un iPhone físico.

En el [banco de H.264](Diseno406b.md) las 192 parejas originales de llegada y detención ya diferían en algún píxel hasta el T90. En CRF 18 quedaban 11 parejas indistinguibles y en CRF 28 quedaban 60. Ocho parejas de dos manos continuaron idénticas hasta el final en CRF 28. El lector se abstuvo en ambas películas de las ocho parejas. En esos archivos ningún análisis de sus píxeles puede distinguir los dos desenlaces. En 96 llegadas de menos de 8 s por calidad, 406 logró 15 aciertos con CRF 18 y 10 con CRF 28. Hay seis aciertos compartidos.

## Comprobación adicional después de abrir el examen

La prueba del valor constante motivó una intervención nueva. Se mantuvo fijo el lector y se reprodujo cada escena con T90 de 6,5, 7,5 y 8,5 s. Son seis manos simuladas adicionales con ocho configuraciones cada una y 144 lecturas. Se verificó la identidad de las entradas sin evento para los tres tiempos. Las manos de esta prueba no figuran en el examen principal. Es un diagnóstico exploratorio sin ajuste posterior. [Gráfico](Capilar406.html#speed) · [Resumen](Respuesta406.json) · [Decisiones](Desafio406.json) · [Distribuciones](Continuo406.json)

| T90 programado | Mediana temporal media antes de elegir lado | Reloj interno condicionado a menos de 8 s | Respuestas de 406 | Útiles 376 / 400 / 406 |
|---|---:|---:|---:|---:|
| 6,5 s | 6,95 s | 6,84 s | 18/48 | 17 / 16 / 14 |
| 7,5 s | 7,54 s | 7,22 s | 10/48 | 8 / 5 / 8 |
| 8,5 s | 8,02 s | 7,39 s | 1/48 | 1 / 1 / 1 |

La mediana de la distribución temporal ordenó correctamente las tres velocidades en 43/48 escenas. Aumentó de 6,5 a 8,5 s en 47/48. Sin embargo, al añadir dos segundos al T90 la estimación interna cambió solo 1,07 s en promedio, con medias por mano de 0,56 a 1,59 s. El reloj condicionado a menos de 8 s se desplazó 0,55 s, como cabe esperar por su restricción. Ambas columnas incluyen abstenciones y ninguna representa lo que aparecería en pantalla. En conjunto fueron 23 respuestas útiles para 406, 22 para 400 y 26 para 376.

**Prioridad para la siguiente ronda.** Entrenar con tríos de velocidades en la misma mano y penalizar tanto el orden incorrecto como el error en la diferencia temporal. Estimar la distribución completa antes de condicionar por lado. Hacer competir cada confirmación heredada con una detención ópticamente compatible. Conservar la abstención si la compresión borró la diferencia. Evaluar en manos nuevas y tiempos amplios, con controles emparejados, luz y movimiento cruzados, y reconfirmar con captura dual del iPhone antes de trasladar conclusiones al uso real.

## Ejecución y trazabilidad

Cuatro GPU NVIDIA L4 de Google Cloud entrenaron 16 redes en 51.200 pasos, con 8.192.000 presentaciones de perfiles simulados. La [estimación](nube/Nube.json) es de 0,49 USD en esta ronda y de 34,41 USD acumulados, pendiente de factura. Se eliminaron los trabajos, el depósito y la cuenta temporal. Se verificaron los permisos y servicios al terminar. Ningún video personal entró en el entrenamiento o en el paquete.

Se comprobaron las huellas del [lector](Sello406.json), 56 pruebas automatizadas y 67 [relecturas desde los píxeles](Paridad406.json) con diferencias inferiores a 0,000001. El laboratorio y el comparador funcionan sin conexión. El paquete incluye las tablas, el código, los pesos de esta ronda y ejemplos visuales. La ejecución desde videos requiere también los ciclos anteriores del repositorio.
