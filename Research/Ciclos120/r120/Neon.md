Buena dirección, pero predices un proxy: optimizar RGB residual limpio por zona no controla errores <1% del déficit global cerca del 90%.

**Dos trampas:**
1. **Sesgo basal correlacionado y brecha sintética:** Una escala robusta zonal no frena errores compartidos del reposo en 13 zonas y 38 ventanas; al 89,3% infla votos (0,71) y el RGB limpio subestima ruido real.
2. **Sobreajuste de selección en cola escasa:** Con pocos lentos (4/128), elegir modelos y umbrales buscando cero nuevos falsos en los 12 bancos sobreajusta fronteras y falla en 120–124.

**Cómo resolverlo:**
1. **Casi estancado:** Cruce tardío frente a no cruce mezcla mesetas al 89% con lentos >10 s. Modela el déficit global en tres estados: normal, lento activo (recuperación sostenida) y estancado (asíntota cercana al 90%, pendiente ≈0).
2. **Incertidumbre:** Estima bandas conjuntas de trayectoria (no votos independientes), calibra fuera de muestra y abstente si cubren 90% o pendiente nula.
3. **Cero nuevos falsos sin ver 120–124:** Congela validación anidada dejando un banco fuera (agrupada por identidad). Fija umbrales con cota superior de riesgo internamente pareados contra ambos lectores históricos; promueve lo sintético solo con cero falsos nuevos por identidad y mejora real fuera de muestra sobre combinar relojes habituales.
