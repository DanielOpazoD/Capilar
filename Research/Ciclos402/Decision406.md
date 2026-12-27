# Política de 406 antes del examen

Se elige el conjunto de 16 redes y la [decisión reproducible](politica406.py). Se conserva la base 376 hasta cumplir el [protocolo](Plan.md). Las ocho redes con especialista aportan la distribución de 404. Se incorpora gradualmente el reloj nuevo a las cifras existentes cuando la estimación de 400 pasa de 6 a 6,65 s. El peso de la cabeza estrecha se limita por su masa en las celdas de interés y por la mediana del reloj general. El tiempo de las cifras comunes usa también 376 si ambos coinciden en el lado y difieren en menos de un segundo. Las medidas auxiliares y el reloj no son independientes.

Para reabrir una abstención se exige un cruce probable y respaldo de la toma. Para una cifra se requieren probabilidades mayores de 0,95 tanto en la red temporal como en el especialista, dispersión inferior a 0,35 s, comprobaciones de lado y avance mínimo. Si hay suficiente apoyo externo se exige acuerdo espacial. Para una categoría prolongada nueva también se exige evidencia de que a los 8 s aún no había terminado, que después sí terminó y que hay apoyo regional. El análisis de sensibilidad conserva los brazos individuales y las políticas sin la comprobación de información, sin la verificación regional y sin el reloj focal en la decisión. Estas variantes no eliminan sus entradas o pérdidas durante el entrenamiento. No se seleccionará ninguna de ellas mirando los resultados.

## Resultados de exploración

Los 9.704 perfiles abiertos incluyen entrenamiento, verificación, calibración y exploración de reglas. En la primera política el subconjunto de 400 pasó de 7 a 11 aciertos entre 7 y menos de 8 s, pero introdujo cuatro falsas alarmas y una confusión de lado. Se aumentó la exigencia para rescatar rechazos y se compararon interpolaciones con el reloj histórico. La versión definitiva obtuvo 10 aciertos en el mismo subconjunto. Los umbrales están influidos por estos resultados. No tienen una interpretación clínica.

| Desarrollo | Cifras 7 a <8 s | Aciertos | Error medio | ≥8 a 8,5 s correctos | Falsas alarmas totales |
|---|---:|---:|---:|---:|---:|
| Histórico 376 | 196 | 130 | 0,439 s | 8 | 121 |
| Histórico 400 | 174 | 118 | 0,415 s | 8 | 35 |
| Histórico 406 | 181 | 145 | 0,320 s | 9 | 30 |
| Banco 400 con 400 | 11 | 7 | 0,387 s | 0 | 10 |
| Banco 400 con 406 | 13 | 10 | 0,338 s | 0 | 9 |

En el conjunto abierto, 406 no añadió falsas alarmas frente a 376 o 400, pero sí tres y cuatro subestimaciones de lado respectivamente. En recuperaciones fuera de 7–8,5 s se pasa de 391 respuestas útiles con 400 a 330 con 406. Es un retroceso importante. El centro del intervalo estrecho puede funcionar bien por construcción. Por ello se incluye el control de 7,5 s en las mismas cifras seleccionadas y se mantiene el análisis de videos comunes. Ver [desarrollo](Desarrollo406.json).
