# 33B · Respuesta local al cambio tardío

Prueba adicional, posterior al resultado de las 96 familias de la prueba fina. No usar ni estas ni los resultados de los exámenes E0 para estimar parámetros. Las decisiones de 33 y sus métricas permanecen congeladas en 80d8f4c.

- Nuevas familias 570001 y siguientes para ajustar, 580001 para elegir y 590001 para una única confirmación independiente. En la última se replican 96 familias con inicios idénticos y finales separados, el control inverso de comienzo y una repetición del mismo fenómeno con ruido distinto. Se incluye una señal de 6 a 8 s. La longitud del archivo varía.
- Tras fijar la trayectoria, entrenar una corrección usando diferencias de duración entre miembros de la misma familia y penalizar la respuesta al ruido y al cambio de inicio sin modificar la cola. La inferencia se hace sobre un archivo aislado. No cambiar la admisión ni ajustar la calibración de intervalos original. Esta rama es exploratoria y no suministra un intervalo propio.
- Informar error, orden, pendiente, diferencia por ruido y por inicio. Solo considerar avance si la pendiente sube, el error medio de los lentos no crece, el de 6 a <8 no crece más de 0,03 s y el p95 de ruido y de cambio de inicio no crecen más de 0,05 s. Mantener el objetivo exigente de límite inferior 0,70. Si falla alguna condición, no incorporarlo.
