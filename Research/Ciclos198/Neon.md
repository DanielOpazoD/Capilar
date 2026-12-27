**Mecanismo propuesto**
Inferir un estado causal por paso: progreso relativo de logdensidad RGB entre ambas referencias, pendiente, curvatura, asíntota individual e incertidumbre espacial de las 13 zonas ponderadas por calidad y gradientes orientados. Así aprende la forma propia: detenerse en 89% exhibe pendiente nula y asíntota <90%, mientras una curva lenta aún abierta mantiene deriva positiva o asíntota ≥95%. Para evitar regresión al centro, usar un hazard discreto invariante al índice temporal, guiado por estado físico sin promediar tiempos ni priors centrales.

**Crítica a la selección temporal**
Mezclar hipótesis temporales encoge colas lentas hacia la moda bajo incertidumbre; además, la suficiencia coherente aprende parada prematura por desaceleración limpia, anticipando finales lentos y arriesgando falsos en mesetas al 89%.

**Falsación**
Probar con vidas nuevas fuera de familia (bifásicas, exponenciales estiradas, T90 uniforme hasta 8,5 s) y controles pareados idénticos en ruido, calidad y gradientes hasta 88%: un gemelo frena en 89% y otro cruza tarde. Falsar si hay cruces en 89% o sesgo negativo en la cola lenta.

**Dos decisiones implementables**
1. Reemplazar la mezcla temporal por hazard invariante al tiempo y cabeza de asíntota con pérdida censurada (mesetas 85–89% a derecha) y reponderación de cola lenta.
2. Separar suficiencia en cruce ≥90% sobre margen de ruido versus detención subumbral, calibrada en pares al 89%.
