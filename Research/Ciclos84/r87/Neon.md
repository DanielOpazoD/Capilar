En 86, los 3 rescates fueron rápidos (2/3 aciertos, MAE marginal ~0,38 s), empeorando precisión (90,9%→89,7%) y MAE (0,234→0,242 s) sin avanzar en lentos (6/64; pares [2,2]). Para aprobar, cada rescate exige precisión marginal ≥91%, MAE ≤0,23 s y cero falsos.

Tu propuesta de cambio de pendiente con transiciones supervisadas y pérdidas asimétricas encaja para lentos y casos sin rebote, con un riesgo crítico: una detención justo antes de 90% también aplana la pendiente.

Prioridad para 87:
1. Unir persistencia de pendiente (3-4 ventanas) con nivel de déficit y RGB de centro y 13 parches relativos a falange y anillo, bloqueando frenos <90%, luz, destellos y actividad.
2. Desacoplar compuerta asimétrica (castigando cruces tempranos y controles) de una regresión continua subventana de T90 para proteger el MAE.
3. Calibrar en 1308 perfiles (ensamble temporal en 6 L4) umbrales separados rápido/lento, priorizando ≥6 s y pares con/sin rebote agrupados por fecha.
