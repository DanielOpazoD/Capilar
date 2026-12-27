**Crítica metodológica (Capilar 106)**

1. **Colapso del máximo**: un umbral escalar al peor control global (2368 perfiles, 38 ventanas) cede ante un artefacto aislado y borra cobertura.
2. **Trampa del MAE (103)**: admitir válidos <0.50s con error alto (0.447s vs. 0.172s) empeora el MAE total y en lentos; no basta <0.50s.
3. **Optimismo adaptativo**: reusar 240 manos (series 96–100) en ciclos 102–106 con 12 redes L4 y correlación intramano (2 falsos en una mano) sobreajusta umbrales.

**Enfoque y reglas**
Sustituir el máximo global único por **compuertas conjuntas** (incertidumbre por prefijo, evidencia cruzada y persistencia) **estratificadas por régimen temporal**: un control atípico en un eje o fase no veta perfiles consistentes.

- **Fecha**: por prefijo causal (250ms), usar reloj corregido 82 (<6s) o último causal (≥6s); fijar la ventana estable de mínima incertidumbre condicional (o primera admisible en línea).
- **Admisión**: exigir acuerdo cruzado, superar controles del mismo régimen y acotar el error esperado bajo el MAE vigente (total y lentos).
- **Calibración**: validación cruzada anidada por mano y serie, pocos parámetros y congelación antes de los tres ciegos; evidencia empírica, sin prometer garantías estadísticas.
