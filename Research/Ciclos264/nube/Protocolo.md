# Capilar 265 · ¿Qué evidencia queda después de un comienzo idéntico?

Hipótesis de investigación. Dos videos que comparten el inicio pueden diferenciarse al final si el tejido continúa recuperándose en uno y se detiene en el otro. La pregunta es cuánto ayuda enseñar explícitamente esos pares y cuánto cuesta en aciertos refutar un cruce aparente.

## Diseño de las redes

Todas las familias combinan un reloj bidireccional y un segundo clasificador de tres desenlaces. El segundo consume las 18 ventanas finales y usa las cuatro inmediatamente anteriores como referencia local. La representación por zona incluye cromaticidad respecto a cada testigo, cambios de cromaticidad, diferencias centro y periferia, brillo, calidad y gradientes. Una primera red proyecta las 19 variables de cada zona. Una segunda combina núcleo, periferia, dispersión y evolución de los testigos. Conserva el orden de seis intervalos consecutivos de 0,75 s. El verificador no recibe el reloj, su fecha, las etiquetas ni el otro miembro del par. Las redes comparten observaciones y datos de entrenamiento. La separación de los gradientes no implica independencia estadística de sus errores.

| Familia | Pares adicionales por paso | Perturbación óptica adicional | Redes |
|---|---|---|---|
| 0 · General | Generales | Ausente | 0 y 1 |
| 1 · Prefijo | De inicio idéntico | Ausente | 2 y 3 |
| 2 · Óptica | Generales | Presente | 4 y 5 |
| 3 · Combinada | De inicio idéntico | Presente | 6 y 7 |

Cada paso muestrea 24 pares positivos y controles, además de 48 perfiles libres. El reloj recibe también 24 vistas desplazadas del atlas. Su pérdida incluye la fecha y la separación entre cruce y control. El verificador recibe los mismos 96 perfiles principales y 12 pares adicionales. Usa entropía cruzada para cruce, detención y otro control, más una penalización suave cuando el miembro positivo de cada par adicional tiene poca ventaja en la escala logarítmica de probabilidades. Los brazos 2 y 3 alteran en promedio el 75 % de los pares adicionales. Ambas tomas comparten el mismo reflejo móvil o sombra y la misma deriva cromática, aplicados desde la ventana 21 en adelante.

La regla de combinación está fijada antes de revisar el resultado. Por red se pondera el logaritmo de las razones de probabilidad de cruce con 75 % del reloj y 25 % del verificador. Se usa la misma mezcla para detención condicionada a no cruzar. Se conserva la distribución temporal condicionada al cruce de cada red. Al promediar semillas, el peso relativo de sus fechas puede cambiar debido a la probabilidad que cada una asigna al evento. También se evalúa un veto más sencillo que descarta un cruce alto si el verificador otorga menos de 0,50 al cruce, sin cambiar la fecha basal.

## Muestra y separación

[Las matrices](matrices.json) se limitaron a perfiles sintéticos de 125, 131 y 137 para entrenamiento y de 143 para elegir el paso de menor pérdida del reloj basal. El verificador del mismo paso se conserva sin una selección adicional. [El control de identidad](pares265.py) coteja cada bloque con los campos históricos y comprueba la separación de las manos. Quedan excluidos los videos reales, los conjuntos de evaluación posteriores y la reserva clínica.

Un par difícil debe compartir exactamente las primeras 20 de 38 ventanas de 92 características, con diferencia absoluta del déficit simulado menor de 0,00001 en esas ventanas. El control debe tener una detención conocida y un déficit final entre 0,1001 y 0,12. Esto equivale a una recuperación de 88 a 89,99 %. Se exige que quede al menos un dato observable distinto en las ventanas posteriores. El criterio de emparejamiento solo interviene al entrenar y evaluar. Cada toma se interpreta de forma aislada.

| Bloque | Perfiles | Manos | Pares generales | Detención en el rango | Prefijo idéntico | Diferencia observable al final | Manos de esos pares |
|---|---:|---:|---:|---:|---:|---:|---:|
| Entrenamiento | 5.709 | 716 | 1.432 | 764 | 595 | 593 | 173 |
| Selección | 1.915 | 240 | 480 | 238 | 212 | 212 | 60 |

Dos parejas de entrenamiento resultaron indistinguibles en toda la matriz. Permanecen en el muestreo general con etiquetas opuestas. Se excluyen del muestreo adicional de prefijo idéntico. La presencia de estos casos limita la precisión alcanzable con los perfiles disponibles.

## Criterios fijados para 143

- Se estudia el orden de los 212 pares de selección. Si la probabilidad de cruce difiere en como máximo 0,000001 se cuenta empate. Interesan la ventaja media de probabilidad del positivo frente al control, el orden correcto y la puntuación de Brier, tanto para el verificador solo como para la mezcla.
- El contraste factorial remuestrea 4.096 veces las 60 manos completas, usando la misma extracción para todas las familias. Los intervalos son percentiles del 95 %. Se conservan todos los pares de cada mano seleccionada. Esto cuantifica variación por mano en esta muestra, sin incluir la variabilidad de volver a entrenar ni la transferencia al uso real.
- Para el balance entre detección y rechazo se usan los 1.915 perfiles. El umbral bruto de probabilidad de cruce es mayor de 0,90. El acierto requiere error absoluto menor de 0,5 s. Se cuentan las identidades que se pierden y se ganan frente al reloj basal y frente a la familia general. El 90 % de recuperación que define el T90 es una magnitud distinta del umbral de probabilidad.
- Los 212 pares se examinan también bajo cuatro perturbaciones sintéticas fijadas por ventana. Se incrementa o disminuye el verde en el núcleo, se desvían los dos testigos en sentidos opuestos o se inyecta un reflejo periférico de tres ventanas. En la prueba nula se congela el último valor del prefijo. Las dos tomas se vuelven idénticas y deben producir empates. Las pruebas alteran perfiles ya extraídos y no reproducen el procesamiento integral de una cámara.

Esta es una evaluación interna porque 143 se emplea también en seleccionar el paso. Los recuentos de controles altos no equivalen a falsos positivos de la aplicación completa. Una política que combine estos indicadores requiere su propia evaluación en manos independientes.
