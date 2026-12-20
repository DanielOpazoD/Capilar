Buen giro: en 124, bajar la regla de 3,46 a 1,97 en ≥7,7 indujo sesgo de selección (12/13 sobreestimaron y 12 fallaban 3,46). Separar existencia sin fecha, umbral único y especialista de riesgo temporal ataca la raíz, aunque quitar la marca explícita no bloquea fugas por deriva.

**Dos contrastes para detectar sesgo temporal restante:**
1. **Desplazamiento de prefijo:** evaluar el mismo evento local y negativos pareados (con perturbación de modo común) en posiciones tempranas vs. tardías. Si puntaje o riesgo suben al retrasarlo, queda fuga implícita (deriva en 13 zonas, bordes o duración).
2. **Margen por banda estimada:** comparar error con signo y falsos ante 82B/85 en margen bajo vs. alto dentro de <6, [6,8) y ≥7,7; sobreestimación en el borde tardío delata sesgo residual.

**Cómo evitar que el selector elija tiempos que ya parecen tardíos:**
- **Aislar entradas:** ocultarle reloj, riesgo y duración; usar diferencias entre las 13 zonas (sin modo común).
- **Desacoplar:** decidir existencia global antes del reloj (sin elegir picos tardíos) y calibrarlos en pliegues disjuntos.
- **Colas uniformes:** exigir igual tasa de falsos por banda y correlación nula entre puntaje y tiempo estimado en negativos.
