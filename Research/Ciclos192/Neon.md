**Experimento discriminante**
En el simulador (sin filtro neuronal), evalúa pares ópticos fijos en 6–8 s con un diseño 2×2:
- **Prior**: entrena modelos idénticos en 4–7 s frente a 6–9 s.
- **Información**: sube SNR y ventana observada, comparando con MLE sin prior.
Si el cruce de sesgo nulo se mueve con la media de entrenamiento, es **regresión al centro por entrenamiento**. Si el MLE sin prior ya presenta sesgo o error ≥0,5 s y cede al subir SNR o ventana, hay **falta de información** en la cola (acorde con 11/12 errores tras corregir inicio), dejando dominar al prior.

**Objeción**
Corregir el sesgo temporal según incertidumbre contradice la abstención: si falta señal en la cola, expandir T90 infla varianza (más errores ≥0,5 s) y fija en postproceso el prior 4–9 s, fallando si cambia la distribución.

**Dos mejoras concretas**
1. **Margen y reponderación**: entrenar en 3–10,5 s con pérdida uniforme en pares ópticos, evitando compresión en bordes 4 y 9 s sin corrector postproceso.
2. **Abstención por identificabilidad**: usar el desacuerdo de T90 entre familias de curvas del último tramo y la cobertura de asíntota como señal epistémica.

**Prueba sin fuga**
Partición triple (entrenamiento, calibración de abstención, test) agrupada por campaña, par óptico y plantilla de control. Reservar en test una campaña y una familia de curvas inéditas, midiendo con priors desplazados sesgo por tramo, errores ≥0,5 s, cobertura y 0 falsos en controles del simulador (sin validación clínica).
