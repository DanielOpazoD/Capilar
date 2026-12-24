# Decisión elegida con las cuatro series históricas

Se conserva 436R como comparación inmediata. Si daba un prolongado, se mantiene. Si daba una cifra, se pide al observador una puntuación de recuperación de al menos 0,25. Si la cifra es de al menos 6,6 s y la red estima más riesgo que beneficio al acercar la lectura de origen al reloj condicionado a menos de ocho, se prefiere una corrección hacia el reloj completo. Se limita al 75 % de una discrepancia de ±0,45 s sin cambiar de lado. Las predicciones de riesgo corresponden al cambio de la cifra de 430 (o el reloj corto de 430 cuando falta) hacia el reloj corto de 435. No son una probabilidad calibrada del beneficio del cambio final de 436R.

Las aperturas exigen calidad ≥0,15 y pérdida estimada inferior a 0,20. Si las tres alertas tardías superan 0,75, 0,65 y 0,70, con mediana de al menos 8,10 s y corroboración espacial y temporal, se autoriza la categoría prolongada. Para una nueva cifra lenta se pide acuerdo entre el observador y el reloj corto a menos de 0,35 s, evidencia de cruce de ambas redes, apoyo espacial y un margen favorable a recuperación en la cola completa y en su último segmento. Las condiciones exactas y estrictas se fijan en politica442.py.

| Desarrollo sobre cuatro bancos | Cifras 6–<8 | Aciertos | Error medio | Prolongados correctos | FP | Prolongados subestimados |
|---|---:|---:|---:|---:|---:|---:|
| 436R | 193 | 149 | 0,3704 s | 10 | 23 | 29 |
| 442 sin observador | 197 | 153 | 0,3677 s | 14 | 25 | 30 |
| 442 sin ajuste temporal | 197 | 152 | 0,3724 s | 14 | 22 | 29 |
| 442 completo | 197 | 153 | 0,3677 s | 14 | 22 | 29 |

Se exploraron umbrales, mezclas, concordancia y correcciones en desarrollo. El reloj corto de 438 aplicado como sustituto general acertó 131 de las 193 cifras lentas. El observador sin reloj acertó 103, contando sus omisiones como fallos. Las redes no se usan como sustituto general. Los resultados de desarrollo dependen de la selección. El examen independiente no se usa para cambiar de política. Los cuatro brazos comparan la misma regla de decisión cambiando la red de 438. Las redes sin decodificación no emiten margen, por lo que se informa también su puntuación de cruce por separado.
