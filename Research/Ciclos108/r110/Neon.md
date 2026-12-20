Como científico escéptico, 110 arriesga ajustar ruido: en 108, 89 a 90% supone 0.16 niveles RGB en simulador, bajo la cuantización de 8 bits. Con 13 celdas, ventanas de 250 ms y sin velocidades reales, mejorar T90 puede reflejar promediado, sombreado o sesgo radial.

**Parámetro:** retardo cromático relativo entre pares de celdas, extraído del color difuso 38x13x3. Usa cromaticidad sin brillo (log G menos log R) normalizada de 0 a 1 por celda y mide su cruce al 50%, lejos de la cola plana de T90, sin asumir onda radial.

**Capa:** atención causal en grafo sobre la adyacencia de las 13 celdas con sesgo posicional 2D libre, comparada contra una red causal invariante a permutaciones con iguales parámetros y pesos de calidad.

**Falsación:** en retardos, 38x13x3, déficit global y T90, exige tres controles: permutar las 13 celdas y rotar intermedias y periféricas (separa agregación y sesgo radial), inyectar gradientes espaciales aditivos acromáticos en log RGB o igualar luminancia (separa brillo), y rebasar 1 nivel RGB en datos reales. Si falla uno, el orden espacial queda falsado.
