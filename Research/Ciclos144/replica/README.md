# Réplica independiente de estrés de 6 a menos de 8 segundos

Esta réplica se conserva separada del [examen de la serie 144](../reto/Intervalo.md). Emplea las semillas 7000001–7000096. Las 96 manos sintéticas comparten la familia del simulador y su biblioteca de apariencia con los bancos anteriores. Se cambió la aleatoriedad de las permutaciones de tiempo y contraste, además de la semilla de cada escena. Cada mano produce ocho videos, con un total de 768. No se utilizan pacientes ni se demuestra validez clínica.

## Diseño

Se sortean 24 manos por tramo de medio segundo entre 6 s y menos de 8 s. En cada tramo se cruzan las dos familias de cámara con los dos grupos de contraste. Cada combinación contiene seis manos, una por subdivisión de 1/12 s. En el grupo de contraste aumentado se asignan dos manos a cada uno de los tres niveles por cámara y tramo.

| Índices | Condición | Desenlace |
|---|---|---|
| 0, 1 | Sin intervención óptica añadida | Recuperación, detención |
| 2, 3 | Foco | Recuperación, detención |
| 4, 5 | Movimiento | Recuperación, detención |
| 6, 7 | Foco y movimiento | Recuperación, detención |

El tiempo T90 identifica la recuperación gemela. La detención correspondiente carece de T90. Las cuatro condiciones reutilizan la anatomía y la trayectoria subyacente de la misma mano. Para cuantificar la incertidumbre de comparaciones entre condiciones, la unidad de remuestreo es la mano. Las versiones sin perfil permanecen en los denominadores. Se conservan las parejas indistinguibles después de codificar.

## Preparación y verificación

Desde este directorio, con la variable P apuntando al intérprete del entorno local de investigación, ejecutar lo siguiente.

```sh
. ./entorno.sh
"$P" -B -m unittest -v test_diseno
"$P" -Bu generar.py --workers 12
"$P" -Bu cerrar.py
"$P" -Bu observaciones.py
```

Los archivos completos se guardan en `build/ciclos144/replica/estres`. La estructura incluye `reto/clips`, `raw`, `audit`, `reto.json`, `registros.json` y `perfiles.npz`. El extractor heredado prepara los mismos campos auxiliares que en el examen. Las comprobaciones de disponibilidad y contenido se limitan a las observaciones de entrada y las etiquetas de la escena. El cálculo de resultados de un lector sobre esta réplica corresponde a una etapa aparte.

- El [sello](Sello.json) registra la separación por semillas, claves y huellas de archivo frente a los bancos históricos, incluido el examen 149.
- La [verificación de captura](Verificacion.json) comprueba la presencia de las películas, las intervenciones y la alineación de las trece regiones de interés, el halo y la falange con las observaciones originales.
- La [comparación de observaciones](Observaciones.json) detecta la reutilización exacta de matrices de entrada de 39 instantes, 150 puntos y cuatro canales.

## Cierre de la réplica

Se verificaron los 768 MP4 y las 768 observaciones crudas. Los 96 tiempos independientes están entre 6,018 y 7,937 s, con 24 manos por tramo. En 56 manos se simuló el uso de guante. Se identificó el foco en las 384 comparaciones previstas y se confirmó la mejora de alineación tras corregir el movimiento en las 384 correspondientes.

El extractor obtuvo 764 perfiles, de los cuales 763 fueron únicos. Las cuatro ausencias pertenecen a una misma mano. No hubo coincidencias con las 7.626 semillas, 57.389 claves, 57.428 huellas de archivo o 30.978 matrices de observación históricas cotejadas.

La mano simulada 7000005 tuvo una pareja sin intervención añadida con contenidos idénticos en los MP4. Se verificó la coincidencia directa de los bytes y se conservaron los dos miembros, uno por cada desenlace. La disponibilidad de un perfil no implica que el video permita resolver la medición.
