**Diagnóstico:** Repetir el tracking por códec mezcla distorsión óptica con deriva geométrica; además, reportar la peor de 13 zonas y evaluar parejas con registro en común introduce sesgo de selección.

**Prueba 1 (óptico vs. geométrico):** Sin retocar la política, reevaluar los mismos videos codificados (96 pares y nulo, más un nulo con fondo estático) fijando la geometría sintética exacta o la del crudo sin pérdidas. La diferencia frente al crudo con geometría fija, comparando fondo dinámico y estático, aísla el **error óptico puro del códec** (cuantización, submuestreo cromático y control de tasa). La brecha entre tracking independiente y geometría fija sobre el mismo archivo aísla la **inestabilidad geométrica**.

**Prueba 2 (sesgo de selección):** Auditar contra la verdad sintética las tomas excluidas de parejas comunes: verificar si concentran mayor error con geometría fija o asimetría entre recuperación y detención, y reportar cotas de peor caso sobre los 96 pares. Partir los 1200 fotogramas del nulo en mitades distingue sesgo zonal persistente de selección extrema.

**Interpretación prohibida:** Concluir que H.264 o el códec ganador en parejas comunes es inocuo o clínicamente equivalente: 0,605 niveles mezclan compresión y tracking, la submuestra común oculta censura diferencial y lo sintético no acota el error clínico.
