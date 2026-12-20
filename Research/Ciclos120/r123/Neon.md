**Qué falsar antes de congelar el lector** (solo simulación; sin validación clínica):

1. **Modo común:** descartar que las 4 variantes solo reduzcan ruido intrazonal sin bajar el sesgo común por trayectoria (90,5 % en 116), o que las 12 redes compartan ese sesgo y subestimen la dispersión.
2. **Banda simultánea en bloques:** descartar caída de cobertura condicional en perfiles disjuntos dentro de T90 (7–13 %) y extremos de pendiente o fracción de color inicial, no solo cobertura marginal.
3. **Riesgo frente a fecha:** separar calibración y discriminación de no cruce del error de fecha en cruces reales; descartar sesgo por la cola de 38 logits y fallos de escala o RGB residual fuera de distribución.

**Contraste zonal frente a señal temporal:**
En bloques pareados, enfrenta el lector completo a controles de igual capacidad: (a) promedio espacial por instante, (b) permutación zonal por instante y (c) instante aislado sin contexto temporal. Hay aportación zonal real solo si supera consistentemente a (a) y (b) en sesgo común, pendiente, fecha y no cruce en T90.
