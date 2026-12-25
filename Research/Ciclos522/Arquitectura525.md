# Capilar 525 · Qué se puede inferir de una zona

Se busca el primer cruce del 90 % del contraste recuperado en el pulpejo comprimido. Una zona aún pálida puede estar recuperándose lentamente, estar afectada por un reflejo o haber cambiado de posición. El modelo analiza 25 parches y cuatro referencias en 19 ventanas. Los 248 canales globales proceden de la cadena anterior. No hay una medición directa de flujo sanguíneo.

## Una predicción en dos tiempos

1. A cada parche se le resta la media de las referencias visibles en el espacio logarítmico. Se conservan visibilidad, posición, contraste acumulado, cambio de color y discrepancia con vecinos y con la superficie.
2. Una red compartida estima cuatro clases locales de entrenamiento. Son señal sin intervención, variación de intensidad, contaminación cromática y desplazamiento. Las clases identifican transformaciones conocidas de señales sintéticas. Una muestra sin intervención puede contener reflejos originales u otros artefactos ópticos.
3. Un corrector residual estima el contraste RGB de referencia sin pérdidas. Unas variantes observan el siguiente cambio local dentro de las primeras 16 ventanas. Las otras solo observan el pasado y el presente. La primera lectura se cierra a los 8,25 s. Los tres pasos siguientes solo modifican la confirmación, con la última muestra a 9,75 s.
4. La GRU produce 76 intervalos temporales y apoyo para cada lado del límite de ocho segundos. La salida final depende además de cómo cambia el resultado al quitar grupos de parches, la señal óptica, los otros relojes y las condiciones de validez del lector. El promedio de toda la red no basta para emitir una cifra.

| Brazo | Peso | Contexto para reconstruir |
|---|---|---|
| 0 | Uniforme | Hasta la muestra actual |
| 1 | Aprendido | Hasta la muestra actual |
| 2 | Uniforme | Una muestra posterior dentro del prefijo |
| 3 | Aprendido | Una muestra posterior dentro del prefijo |

Cada brazo tiene cuatro modelos. La ponderación aprendida usa 0,03 + 0,97 × p² sobre parches visibles, donde p representa el apoyo a la clase sin intervención añadida. Se corta el gradiente del T90 hacia esos pesos, pero la representación de entrada es compartida. El promedio se normaliza sobre zonas visibles y la regla de decisión comprueba además una suma de confianza sin normalizar.

## Pruebas que podrían refutar la interpretación

* Cambiar la cola no debe alterar el tiempo ni el lado del reloj fijado. Se comprueba a partir de las señales extraídas. El seguimiento inicial continúa siendo retrospectivo.
* Intercambiar pesos entre parches debería empeorar una red que aprovecha correctamente la posición de los artefactos. Cambios muy pequeños indican que el lector puede depender sobre todo de señales globales.
* Se interviene la malla local sin recalcular los canales globales. Es una comprobación del mecanismo interno. Una cámara verdadera podría afectar a ambas vías a la vez.
* El intercambio de parches es similar a una perturbación usada para entrenar. La banda, el parpadeo y la desaparición se estudian por separado. Un cambio compartido por las 25 zonas puede preservar la asignación relativa aunque disminuya la confianza absoluta. El análisis complementario de saturación regional se informa por separado de la decisión.
* La prueba de la red sin canales globales sustituye entradas normalizadas por cero. Esto puede alejarla de los datos aprendidos. No sustituye entrenar un modelo exclusivamente local.
