**Crítica:** El 2.76 pp exponencial tiene sesgo post-hoc: filtrar llegadas 90–100% inyecta una asíntota ausente sin reposo; en 5.75 s gana la red (2.89 vs 3.39). Mezclar tiempos confunde regímenes y empuja controles de meseta (89.43%) sobre 90%. En las 232 parejas igualadas, caer de 89.7% a 11% al intercambiar RGB prueba señal ortogonal a la curva 1D, pero un atajo estático (piel o luz) invertiría igual.

**Arquitectura (138–142):** Dos etapas por ventana (38, sin mezclar):
1. *Fusión residual*: exponencial de asíntota libre (sin déficit a 100) más red con 13 zonas relativas a halo y falange prediciendo residuo +1 s e incertidumbre, integradas por stacking calibrado por ventana.
2. *Compuerta previa a T90*: vetar T90 por extrapolación; habilitarlo retrospectivamente solo si la evidencia observada y la cota inferior combinada sostienen ≥90%.

**Independencia:** Partición por sujeto. Exigir ganancia sobre residuos exponenciales por ventana, baja correlación de errores entre ramas, permutación intracuadro de 13 zonas y ablación con solo halo, falange o t=0.5 s (descarta atajos estáticos).

**Controles:** Negativos subumbral (85–89.9%, incluido 89.43%), evaluación ciega sin filtro 90–100%, intercambio RGB, mezcla temporal y ramas aisladas.

**Selección:** Aceptar solo si, fuera de sujeto y a ciegas, logra cero falsos nuevos, independencia confirmada y menor MAE(+1 s) en 5.75 s (<2.89 pp), reto lento 6–8 s y media de 38 ventanas.
