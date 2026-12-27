**Propuesta 1 (selección probabilística):** Factorice P(cruce) y P(T90|cruce). Pondere las 8 redes por régimen: especialistas rápidos dominan tiempos breves y lentos, 6–8 s, evitando borrar aciertos rápidos. Estime T90 por mediana condicional causal; limite la evidencia hacia atrás a retardo acotado para afinar P(cruce) e incertidumbre, sin adelantar T90 ni exigir >99%.

**Propuesta 2 (confirmación secuencial):** Como 42/64 pares (90% y 89,8%) coinciden hasta T90 (dos hasta +0,5 s), desacople fecha estimada e instante de confirmación (≥T90+0,5 s). Acumule razón de verosimilitud (SPRT/proceso-e) en bloques posteriores a T90 (≥90% frente a 89,8% y control), penalizando desacuerdo entre redes y calibrando solo en sintéticos MP4, sin usar esos exámenes. Confirma por persistencia o se abstiene en ambigüedad, sin anticipar ni castigar rápidos.

**Prueba de falsación:** Evalúe controles y gemelos sintéticos (90% y 89,8%, rápidos y 6–8 s) idénticos hasta T90 o +0,5 s bajo distintos MP4 (GOP, B-frames, CRF). Se falsan si los separan antes de bifurcarse, pierden sensibilidad en rápidos o violan la cota de falsos positivos.

**Principal sesgo:** Desplazamiento sintético–MP4 y correlación intercuadro: al calibrar sin exámenes reales, cuantización y B-frames rompen la supresión de ruido, deforman el margen de 0,2% e inflan la evidencia secuencial.
