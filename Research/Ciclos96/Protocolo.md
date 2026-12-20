# Capilar 96–100 · Protocolo anterior a los exámenes

**Objetivo.** Aumentar la cobertura de tiempos T90 en el pulpejo desde el inicio de la retirada y hasta 10 s. Se pide que un algoritmo pueda estimar el cambio del color difuso con luz constante a partir de un solo video. Esa variable del simulador no es una medida directa del flujo sanguíneo. No hay pacientes, video personal ni reserva 2.1.5 en el entrenamiento o en la selección.

## Separación de datos

- Aprendizaje con 84–87 y el banco simétrico de 96 manos de la serie 90. Se podrá ampliar con 89–92. Se excluyen observaciones idénticas con etiquetas opuestas. Todos los enlaces son entre variantes de una misma mano y solo se usan para supervisión.
- Verificación de pesos con 88. Calibración independiente por mano con 93–95. Todos los lotes históricos utilizados pasan a ser desarrollo.
- Una decisión por ronda en 48 manos nuevas (192 cruces, 288 controles). El examen puede orientar la hipótesis siguiente. No se reentrena la propuesta sobre su propio examen. El siguiente ciclo parte del último lector admitido, comenzando en 85.
- Se congela el lector antes de la confirmación 101 en 96 manos nuevas. Un segundo examen cambia luz y movimiento en un diseño factorial de 96 manos adicionales. No se usa ninguno para elegir otro ganador.

## Decisión

Una cifra prematura o emitida ante un control es falsa. Un tiempo válido con error absoluto igual o mayor que 0,50 s cuenta como fallo. Se incluyen las abstenciones y las tomas sin perfil en el denominador de cobertura. Se preserva la auditoría de 90–94. Ningún falso nuevo por identidad frente a la versión precedente, 85 y 82B. No reducir cifras válidas, aciertos, proporción de aciertos sobre válidas o pares acertados con y sin rebote, ni subir el error absoluto medio. Se comprueba tanto en global como en T90 de 6 s o más. Al menos una mejora estricta global. Los intervalos descriptivos remuestrean manos. Para declarar el objetivo cumplido se exige además ganar cobertura en la confirmación y ningún falso nuevo en el reto adicional. No se cambia la app.

## Color

Se mide el error absoluto del cambio RGB respecto al reposo en 38 ventanas y 13 regiones frente a la referencia de luz constante que genera el simulador. Se compara contra el cambio RGB observado tras restar el movimiento de color de anillo y falange. Se añade una referencia trivial de cambio cero para detectar la ventaja artificial de ignorar la recuperación en una cola larga. Se informa también el tramo con déficit residual superior al 10 %. Una predicción más estable puede borrar la señal. Se comprueban la separación entre gemelos con distinto estado y el T90 por separado.
