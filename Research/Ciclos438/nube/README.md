# Entrenamiento 438 · Google Cloud

Se ejecutaron dos trabajos de dos tareas cada uno, con una NVIDIA L4 por tarea, cuatro CPU, 16 GiB, 900 s de tiempo máximo y sin reintentos. Cada tarea entrenó cuatro variantes omitiendo el mismo banco histórico. Se exportaron 3.200 perfiles para entrenar y 640 para verificar, agrupados por mano y procedentes exclusivamente de simulaciones. Cada red descarta además el banco omitido y entradas inválidas. Las cantidades efectivas constan en las trazas individuales.

| Redes | Entradas y supervisión |
|---|---|
| 0–3 | 20 resúmenes de 430 y dos tiempos de referencia estimados |
| 4–7 | También las 14 ventanas finales de dos representaciones de 13 puntos |
| 8–11 | Añaden los residuos frente a dos reconstrucciones a partir de las primeras 24 ventanas y sus márgenes |
| 12–15 | Añaden penalización de coactivación y de orden incorrecto entre llegada y detención |

El generador opera sobre 124 canales temporales del prefijo. Sus salidas se contrastan con las 26 señales de la cola de ambos miembros del par durante el entrenamiento. Para clasificar se corta el gradiente a través de las dos predicciones. Solo una toma entra en inferencia. Los brazos 0 y 1 no emplean las reconstrucciones y se les asigna margen nulo en la auditoría. Las cuatro variantes participan en el promedio de logits, y solo las ocho redes que entrenaron el generador aportan al margen combinado.

Cada red completó 1.800 pasos con lotes de 160. Son 28.800 pasos y 4.608.000 presentaciones reutilizando ejemplos. Se conserva la mínima pérdida de verificación observada cada 50 pasos. La calibración de las nueve puntuaciones usa predicciones de bancos omitidos por la red. La puntuación tardía se calibra solo en llegadas y daño y beneficio en llegadas previas a 8 s.

Coste de cómputo con espera estimado en USD 0,135. No incluye conciliación de factura. Los dos trabajos, el depósito temporal y la cuenta de ejecución fueron eliminados. La comprobación posterior encontró los mismos servicios y roles del proyecto.

[Registro](Nube.json) · [Matrices](matrices.json) · [Entrenamiento](entrenar438.py) · [Pesos y trazas](pesos)
