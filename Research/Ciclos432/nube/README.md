# Entrenamiento 432

Cuatro GPU NVIDIA L4 en dos trabajos de Google Cloud Run con dos tareas cada uno. Cada tarea excluyó un banco y entrenó cuatro redes durante 1.600 pasos con lotes de 160. Se conservaron los pesos de menor pérdida de verificación por red. Son 25.600 pasos y 4.096.000 presentaciones con reutilización de perfiles. Se exportaron 3.200 perfiles de entrenamiento y 640 de verificación de 192 manos sintéticas. Cada red omite el banco asignado y perfiles inválidos. Los conteos efectivos figuran en sus archivos de trazas.

| Redes | Información que recibe el clasificador |
|---|---|
| 0–3 | Veinte resúmenes de 430 |
| 4–7 | También 38 ventanas de 124 señales |
| 8–11 | También descriptores compartidos de 13 puntos, con media y máximo |
| 12–15 | Mismas entradas con pérdida adicional de ordenación y coactivación entre recuperación y control al entrenar |

La entrada se normaliza con el entrenamiento. El lector de una toma entrega nueve puntuaciones calibradas y dos estimaciones de tiempo por brazo y para el conjunto. Las comparaciones entre pares se reservan al desarrollo y a la auditoría. La calibración de cada salida se ajusta con logits de bancos omitidos por la red. La evaluación definitiva emplea el promedio de logits de las 16 redes antes de la transformación logística.

El cálculo con espera de USD 0,204 es una estimación de cómputo, sujeta a conciliación con la factura. Se verificó la retirada de los dos trabajos, el depósito y la cuenta temporal y la restauración de servicios y roles. La nube recibió solo las matrices sintéticas y los programas de entrenamiento.

[Registro de ejecución](Nube.json) · [Matrices](matrices.json) · [Programa](entrenar432.py) · [Pesos](pesos)
