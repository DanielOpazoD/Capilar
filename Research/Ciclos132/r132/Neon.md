**1. Probar 90–100% sin fugas**
Agrupa pliegues por mano, fecha y gemelos; trunca causalmente sin cuadros futuros ni referencia final. Evalúa cada nivel (90% a 100%) y horizonte (+0.5, +1, +2 s) en déficit residual (MAE) y probabilidad (Brier) frente a extrapolación simple, separando reales fuera de banco del simulador.

**2. Censurar sin falsos anuncios**
Desacopla evento y tiempo: estima probabilidad calibrada de cruce estable en ≤8 s y T90 condicional. Emite cifra solo sobre un umbral calibrado fuera de banco que acote falsos anuncios en detenciones (89.56%) y rebotes, confirmando persistencia hasta 9.75 s; si no, censura (>8 s o indeterminado).

**3. Prueba refutadora**
Empareja casos reales fuera de banco y gemelos casi idénticos hasta 85–89% que diverjan entre cruce, detención o rebote. Si el pronóstico causal con imágenes no supera a extrapolación trivial en log-loss ni riesgo selectivo real (o colapsa tras +0.5 s), el final no es proyectable.

**4. Fiabilidad sin T90 en inferencia**
Entrena fuera de banco un estimador de riesgo por reloj, supervisado por T90 solo en validación y usando observables causales: error retrospectivo del pronóstico en ventanas previas, calidad de ROI, estancamiento y desacuerdo entre relojes. Mezcla continuamente con anclaje al reloj general para no degradarlo fuera del nicho especialista.
