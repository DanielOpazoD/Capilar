# Plan de análisis de Capilar 484

## Pregunta y separación

El criterio principal es el número de **resultados útiles en 7,5–8,5 s**, incluidos ambos extremos. Antes de 8 s se exige cifra con error absoluto estrictamente menor de 0,5 s. Desde 8 s se exige la categoría ≥8, sin asignar segundos. El T90 de referencia es el primer cruce programado desde el comienzo de la retirada. La decisión requiere ver el final del clip hasta 9,9 s desde la retirada estimada. El tiempo de decisión y el T90 estimado se evalúan por separado.

La red usa los bancos históricos de 460, 466, 472 y 478. Entrena sobre 270 manos con exclusión de un pliegue por red. Otras 58 manos históricas quedan fuera de todos los gradientes. Las reglas usan el desarrollo nuevo de 16 manos, 144 archivos incluidos dos sin origen válido. Se conocen el diseño, los fallos de captura, las colisiones y comparaciones geométricas del examen. Se calculan características por lotes en paralelo. Antes de abrir las puntuaciones de tiempo y lado del examen se fija el código, los pesos y la evaluación.

Se comparan 478R y 484 en examen y réplica con 32 manos cada uno y tres codificaciones de cada una de tres escenas relacionadas. Se retienen las tres parejas de archivos idénticos con etiquetas opuestas. Las 48 manos de la banda aportan 72 archivos antes de 8 y 72 desde 8. Se remuestrean las manos con sus nueve vídeos completos dentro de cada partición 10.000 veces, también dentro de la banda. La réplica emplea el mismo generador. No se interpreta como validación clínica. La extensión de 32 manos 31039001–31039032 se puntúa por separado, sin sustituir el análisis principal. Si se plantea una revisión posterior se registrará por separado antes de ver sus resultados en la extensión.

## Qué cambia

La nueva localización y la huella dirigen el muestreo de 49 regiones y la segunda entrada de la red. Se filtran cifras o categorías cuando el cruce regional contradice el tiempo o la señal es insuficiente. Se exige corroboración óptica y temporal para abrir resultados. En desarrollo, 478R y 484 obtuvieron respectivamente 9 y 13 resultados útiles en total, con 2 y 0 falsas recuperaciones. No se utiliza el nombre, el códec declarado, la curva programada, la semilla, la verdad geométrica ni el vídeo hermano para tomar decisiones.

El candidato principal es 484. El comparador de seguridad 484S limita las intervenciones a ajustar o retirar resultados previos, sin abrir ni cambiar de lado. Se abla por separado la exigencia de contacto, el recentrado, el reloj regional, la red nueva, la apertura de decisiones y el ajuste de cifras. Las seis comparaciones mantienen los pesos. No se seleccionará la mejor de ellas para declarar éxito.

## Criterios

Cada emisión en un control o antes del cruce de una recuperación es un falso positivo. Además se mide la confusión de lado en recuperaciones. Se contabilizan tanto los fallos nuevos como los heredados por archivo. La categoría ≥8 se evalúa con todos sus avisos en el denominador, incluidos los erróneos. El error medio absoluto solo se calcula sobre cifras evaluables, y adicionalmente en cifras comunes.

Para avanzar se exige mayor número de resultados útiles de banda frente a 478R y 460, sin perder cifras, aciertos, prolongados correctos o precisión temporal de banda. En el conjunto de escenarios no deben disminuir la precisión de la categoría ≥8 ni el total de resultados útiles. Ninguna partición debe perder resultados útiles de banda frente a 478R. Se exige cero casos nuevos de FP y de lado equivocado respecto de 448, 454, 460, 466, 466S, 472R y 478R por separado. Se verifican los mismos criterios en la extensión. Cualquier incumplimiento impide la promoción. No se modifica el motor del iPhone ni la reserva 2.1.5.
