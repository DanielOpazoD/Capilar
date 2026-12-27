Crítica con datos sintéticos (sin afirmaciones clínicas): 32 fallos simultáneos (≥0,5 s) en 124 acuerdos (<0,25 s) delatan sesgo compartido entre TCN y GRU; con 32 casos, corregir fechas arriesga sobreajuste y falsos nuevos. Valida fuera de muestra por identidad, no solo por mano.

**Objetivo:** Maximizar precisión y cobertura del T90 en 10 s frente a 85, sujeto a cero falsos nuevos por identidad frente a 85 y 82B. Para riesgo, usa Brier calibrado sobre fallo de T90 o falso nuevo (no un corte arbitrario de 0,5 s); para fechas, regresión Huber regularizada del residuo con signo y desplazamiento acotado.

**Control falsador:** Permutación de riesgo, abstención aleatoria por identidad a igual cobertura y un basal simple (desacuerdo crudo o calidad sintética). No superarlos fuera de muestra falsa el uso del riesgo.

**Precisión frente a selección:** Evalúa la corrección sin filtrar (cobertura total emparejada), compara precisión a cobertura fija frente a 85 y exige menor error dentro de cada estrato de dificultad sintética; mejorar solo descartando casos difíciles es sesgo de selección.
