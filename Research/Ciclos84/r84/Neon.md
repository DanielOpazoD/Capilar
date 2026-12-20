**Crítica:** Ajustar solo el reloj 82B protege controles, pero tiene techo bajo: acierta 85 de 98 (13 recuperables) y un único desfase confunde error de retiro y recuperación lenta.

**Mejor ciclo 84 (6 L4):** Dos etapas desacopladas sobre 38x37. Primera: puerta con vetos separados (óptico, detenido, prematuro) sobre candidatos 82B y 83, pues fallan en controles distintos. Segunda: BiTCN o BiGRU ligero prediciendo desfases acotados de retiro y recuperación con distribución Laplace, ancla a 82B y mayor peso en lentos 6+. Con 6 L4 valida en paralelo este híbrido, tu reloj 82B y el temporal reparado.

**Otras opciones:** Rescatar el temporal 83 separando veto de controles y supervivencia monótona tras retiro; ajuste exponencial del déficit para colas censuradas más árbitro GBDT entre 82B y 83; abstención selectiva por incertidumbre.

**Sobreajuste:** Validación cruzada agrupada por sujeto y operador; evaluar el examen una vez. Calibrar umbrales por cuantil fuera de pliegue, nunca por máximo global. Red pequeña, dropout por rasgo, jitter temporal, regularización L2, ensamble y volver a 82B con alta varianza.
