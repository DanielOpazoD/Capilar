**Contraste pareado**
Sobre los mismos clips simulados (igual verdad terreno, ruido y ROI) y un barrido prefijado de ganancia o desplazamiento (no ajustado a esa toma), compara:
1. **Base:** original.
2. **Sin recorte:** idéntica transformación (RGB global o solo rojo) en flotante sin techo en 255, manteniendo cuantización; si exige [0, 255], usa compresión monótona invertible de igual rango sin mesetas.
3. **Con recorte:** misma transformación truncada en 255.

*Base vs. Sin recorte* aísla sensibilidad a intensidad o contraste; *Sin recorte vs. Con recorte* aísla truncamiento irreversible en techo (y sesgo cromático si satura antes el rojo).

**Afirmaciones a evitar**
- Que la saturación sea prevalente o causa dominante en vídeo real (dos tomas exploratorias no generalizan ni controlan ISP, códec o movimiento).
- Inferir precisión, sesgo o desempeño en humanos (sin tiempos de referencia).
- Alegar realismo, calibración o validación del simulador o algoritmo: es solo estrés sintético exploratorio.
