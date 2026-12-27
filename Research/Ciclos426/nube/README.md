# Entrenamiento 427–428

Se conservan los 8.474 perfiles de 420. Se agregan 1.536 perfiles de 406 y 412. Son 384 escenas con recuperación y control codificados en CRF 18 y 28, emparejadas por mano, familia, iluminación y movimiento. Se excluyó 400 de esta ampliación porque en su diseño el cambio de compresión se acompañaba de un cambio de movimiento. Los 660 perfiles de verificación y los 420 de calibración permanecen separados. No se entrenó con las manos de 430 ni con datos de pacientes.

El modelo ve 38 ventanas temporales de 124 variables. Los índices de emparejamiento, el momento verdadero y el tipo de control solo se utilizan para el muestreo y la pérdida. El lote de 192 contiene 40 parejas de llegada y detención, 16 parejas de compresión, 20 perfiles aleatorios, 12 parejas de forma y 12 tríos de velocidad. Pueden repetirse ejemplos. Cada semilla recorre los cuatro brazos. La pérdida de verificación usada para guardar pesos es la misma en los cuatro y se evalúa cada 100 pasos.

| Redes | Señal adicional |
|---|---|
| 0–3 | Referencia con orden del déficit y trece zonas |
| 4–7 | Penalización por no separar cruce y detención |
| 8–11 | Reconstrucción con dos niveles de compresión |
| 12–15 | Ambas |

**Frontera.** Se exige margen positivo de recuperación, margen negativo de detención y se penaliza el producto de sus puntuaciones de cruce. Se incorpora el signo del déficit en las dos últimas ventanas. En 424, el orden era a menudo correcto incluso cuando se aceptaban ambos desenlaces.

**Compresión.** La red de una toma con CRF 28 aprende de la misma escena en CRF 18. La rama de referencia queda sin gradiente en esta pérdida. Se reduce su peso cuando asigna poca probabilidad a la clase correcta y cuando su reconstrucción del déficit se desvía de la del simulador. Las pérdidas miden discrepancia de distribución de clase, distribución acumulada de tiempo en llegadas y trayectoria tardía del déficit. Se intenta reconstruir el déficit latente. Las imágenes comprimidas pueden carecer de información suficiente para conseguirlo.

Se planificaron 2.400 pasos por red y un máximo de 170 s de entrenamiento por modelo. Dos tareas en regiones distintas ejecutan dos trabajadores cada una. Los trabajos tienen límite de 900 segundos y cero reintentos. Solo se transfieren a la nube matrices sintéticas y los dos programas de entrenamiento. La facturación puede diferir de la estimación de cómputo y espera.

[Registro](Nube.json) · [Matrices](matrices.json) · [Programa](entrenar426.py)
