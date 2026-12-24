# Selección antes de abrir las 60 manos nuevas

Se fija el conjunto de las 16 redes. Cada combinación de pérdidas aporta cuatro inicializaciones. Se usan la mediana y las incertidumbres indicadas en inferir420.py. Las comparaciones de cuatro redes por brazo y la eliminación de componentes sirven para entender fallos. La decisión se toma una vez por video, al final de la ventana.

El primer intento (alternativas/inicial.py) permitía rescates principalmente por confianza alta. En los cuatro bancos de desarrollo añadió dos falsas alarmas y dos confusiones nuevas de lado respecto de 418. Se descartó. Varios errores de alta confianza tenían contraste local débil. Se exige para una cifra rescatada calidad ≥0,35 y margen de déficit final con una desviación ≤−2, además de seguimiento y concordancia entre lectores. Para vetar una lectura anterior deben ser débiles a la vez la señal independiente, el acuerdo agregado y la prueba de perturbación del reloj. El rescate de prolongados requiere corroboración específica de que a los ocho quedaba déficit. Los umbrales son decisiones empíricas de desarrollo, sin interpretación probabilística clínica.

Se conserva la mitad del reloj 418 en las cifras anteriores y se combina con la estimación aprendida. Una corrección temporal no cambia de lado por sí sola. En las nuevas cifras se pondera la mezcla con las dos estimaciones condicionales de cruce temprano. Sin ancla se conserva la hora previa y se sustituye la mezcla en los rescates. Esta ablación mantiene el entrenamiento conjunto. Sin experto se elimina el veto y se reemplaza su voto por el de la red.

| Desarrollo de 6 a <8 s | Cifras 418 → 424 | Aciertos | Error absoluto medio (s) | Falsas alarmas totales |
|---|---:|---:|---:|---:|
|400|55 → 55|36 → 39|0,411 → 0,409|8 → 8|
|406|31 → 33|27 → 27|0,280 → 0,300|3 → 3|
|412|44 → 46|34 → 31|0,412 → 0,404|9 → 8|
|418|36 → 40|21 → 29|0,462 → 0,357|6 → 5|

Los datos históricos participaron en la selección. Al excluir por turno un banco del ajuste de la mezcla temporal se obtuvieron 123 aciertos lentos frente a 118 previos, con retrocesos en 406 y 412. Ese ejercicio solo excluye bancos de la mezcla, no de toda la investigación. El criterio de Plan.md sigue intacto. No se elegirá otro brazo por lo que ocurra en 424.
