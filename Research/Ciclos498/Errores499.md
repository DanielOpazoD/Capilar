# 499 · Por qué se adelantó 496

Se examinaron todos los casos del examen, réplica y serie extra de 496 con T90 real ≥8 s para los que el programa dio una cifra inferior a 8. Es una selección por error, útil para buscar mecanismos. Las frecuencias aquí no representan al conjunto de videos.

* Ocurrió en 21 archivos de 16 manos, 17 de ellos en 8–8,5 s. La mediana del adelanto fue 0,542 s. El desfase máximo del origen fue de un fotograma a 30 fps y su corrección dejó los 21 del lado temprano.
* Los 21 superaron la comprobación de seguimiento del algoritmo. Eso no garantiza identidad anatómica. En 12 archivos los cinco relojes coincidían en dar un tiempo inferior a ocho segundos. Comparten entradas, por lo que contar votos puede amplificar el mismo error.
* En 14 de los 20 con observación local a los ocho segundos aún faltaba más del 10 % del cambio de color. En seis, la referencia regional situaba el cruce a partir de ocho. Se investiga si persiste el déficit entre ventanas y si se reduce después.
* La red 494 asignó una puntuación de recuperación de al menos 0,90 en 17 archivos. Dos de sus controles gemelos también obtuvieron respuesta en 496. Distinguir una llegada de una detención y ubicarla respecto de ocho exigen pruebas separadas.

Se regenera con `python errores499.py` desde el registro 496. `Errores499.csv` incluye las parejas, estimaciones individuales y controles. El contraste de fotogramas con las detenciones gemelas se realiza en 501.
