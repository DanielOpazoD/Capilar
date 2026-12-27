# Entrenamiento de 420–422

Se conservan las matrices de 414 con sus huellas. Incluyen 8.474 perfiles de entrenamiento, 2.425 pares de recuperación y detención, 381 tríos de velocidad y 286 parejas de dos formas con igual T90. Hay 660 perfiles de verificación y 420 de calibración separados. El lote de 160 incluye 40 recuperaciones y sus detenciones, 20 ejemplos aleatorios, 12 parejas para comparar forma y 12 tríos de velocidad. Solo se transfieren perfiles sintéticos de entrenamiento y verificación y dos programas.

La referencia de siete segundos es un origen numérico. Entrenamos la salida relativa con un término de error absoluto suavizado sobre su valor más siete. El desplazamiento queda calibrado en segundos mediante la supervisión de tiempos, no por sumar una constante a los pesos antiguos. Continúa la supervisión de diferencias entre velocidades. La distribución absoluta aprende también esas diferencias y a limitar la discrepancia cuando cambia la forma con T90 fijo. Se conserva la reconstrucción fina de déficit para los dieciséis modelos.

| Redes | Orden temporal del déficit | Observador de zonas |
|---|---|---|
| 0–3 | Sin penalización adicional | Inactivo |
| 4–7 | Activo | Inactivo |
| 8–11 | Sin penalización adicional | Activo |
| 12–15 | Activo | Activo |

La rama temporal exige que la detención retenga más déficit que el cruce. Solo se ponderan las ventanas posteriores a la separación programada. El observador local aplica el mismo modelo en los 13 puntos del atlas. Lee seis periodos de dos señales ópticas por punto. Pondera la comparación por el contraste respecto de la variación de las cuatro últimas ventanas. Las diferencias observadas se usan como evidencia de fiabilidad cuando tienen el sentido esperado en el par. Las etiquetas son de la trayectoria general. No hay verdad fisiológica independiente por punto. Los votos no se tratan como 13 observaciones independientes ni como probabilidades clínicas.

Se programan 2.400 pasos por modelo con evaluación de la misma pérdida de verificación cada cien pasos y corte de 170 s por modelo. Cada trabajador procesa la misma semilla de cuatro brazos. Se comprueban procedencia, forma, finitud, huellas y mínimo de verificación antes de incorporar los pesos. El coste es una estimación de cómputo de la serie, que incluye espera, y puede diferir de la factura.

[Registro](Nube.json) · [Matrices](matrices.json) · [Programa](entrenar420.py)
