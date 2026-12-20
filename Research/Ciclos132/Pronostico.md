# ¿Hasta dónde es posible proyectar el color?

El 90 % marca la medición. Los niveles posteriores ayudan a interpretar cómo sigue cambiando el color. El 100 % representa el nivel de reposo del simulador. Una curva puede aproximarse sin cruzar esa línea, pasarla o volver a bajar. El ensayo termina a los 10 segundos.

## Examen general

### Cuántas recuperaciones alcanzan cada nivel

Se usa la trayectoria de referencia a 30 Hz, incluso para tomas sin perfil visual. La tolerancia de cruce es 10⁻¹⁰ de la amplitud. Las medianas sólo se refieren a los casos en que se observó ese nivel antes del límite. Son segundos adicionales desde el T90.

| Grupo | T90 | Llegan al 95 % | Demora | Llegan al 99 % | Demora | Llegan al 100 % | Demora |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todos | 384 | 338 | 0,54 | 270 | 1,02 | 148 | 0,77 |
| 6 a <8 s | 64 | 53 | 0,89 | 24 | 1,18 | 15 | 0,97 |
| 8 a 10 s | 64 | 29 | 0,54 | 14 | 0,73 | 9 | 0,81 |

### Pronóstico de la recuperación

Error absoluto medio en puntos porcentuales. Se promedia primero dentro de cada video, luego dentro de cada mano y finalmente entre manos. La columna «frente a mantener» es el intervalo descriptivo del 95 % de la diferencia de error con 2.000 remuestreos de manos. Un intervalo completamente negativo favorece a la red. El ancho y la cobertura corresponden a la banda nominal del 80 %.

| Origen y destino | Horizonte | Manos | Videos | Red | Mantener | Exponencial | Frente a mantener | Ancho | Dentro |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,75 s · todos con blanqueamiento | 0,5 s | 95 | 854 | 6,12 | 6,07 | 6,23 | -0,19 a 0,26 | 16,62 | 77,6 % |
| 5,75 s · todos con blanqueamiento | 1,0 s | 95 | 854 | 5,80 | 6,02 | 6,10 | -0,62 a 0,14 | 16,13 | 78,2 % |
| 5,75 s · todos con blanqueamiento | 2,0 s | 95 | 854 | 5,30 | 6,38 | 5,97 | -1,71 a -0,47 | 15,60 | 82,1 % |
| 5,75 s · T90 de 6 a <8 s | 0,5 s | 31 | 62 | 3,83 | 4,72 | 4,00 | -1,65 a -0,16 | 17,32 | 91,9 % |
| 5,75 s · T90 de 6 a <8 s | 1,0 s | 31 | 62 | 3,66 | 6,45 | 4,01 | -4,05 a -1,57 | 16,64 | 93,5 % |
| 5,75 s · T90 de 6 a <8 s | 2,0 s | 31 | 62 | 4,58 | 11,14 | 4,62 | -8,03 a -5,15 | 16,08 | 83,9 % |
| 5,75 s · controles con blanqueamiento | 0,5 s | 95 | 474 | 6,64 | 6,25 | 6,92 | 0,12 a 0,64 | 17,93 | 79,6 % |
| 5,75 s · controles con blanqueamiento | 1,0 s | 95 | 474 | 6,33 | 5,89 | 7,01 | -0,05 a 0,90 | 17,29 | 79,9 % |
| 5,75 s · controles con blanqueamiento | 2,0 s | 95 | 474 | 5,81 | 5,73 | 7,24 | -0,74 a 0,89 | 16,55 | 82,3 % |
| Antes del T90 hacia 90–100 % | 0,5 s | 95 | 346 | 5,39 | 7,75 | 4,85 | -2,67 a -2,06 | 17,33 | 84,1 % |
| Antes del T90 hacia 90–100 % | 1,0 s | 95 | 339 | 6,61 | 11,37 | 5,63 | -5,31 a -4,24 | 17,63 | 74,1 % |
| Antes del T90 hacia 90–100 % | 2,0 s | 95 | 320 | 7,19 | 16,74 | 5,98 | -10,52 a -8,58 | 18,41 | 73,0 % |
| Igual, con T90 de 6 a <8 s | 0,5 s | 31 | 62 | 3,85 | 4,90 | 3,73 | -1,35 a -0,74 | 14,65 | 90,3 % |
| Igual, con T90 de 6 a <8 s | 1,0 s | 31 | 62 | 4,82 | 6,91 | 4,44 | -2,60 a -1,59 | 14,65 | 85,5 % |
| Igual, con T90 de 6 a <8 s | 2,0 s | 31 | 62 | 5,26 | 10,34 | 4,53 | -6,15 a -4,07 | 15,44 | 83,7 % |
| Tras el T90 hacia 90–100 % | 0,5 s | 95 | 350 | 5,40 | 6,32 | 4,93 | -1,07 a -0,78 | 14,27 | 72,0 % |
| Tras el T90 hacia 90–100 % | 1,0 s | 95 | 277 | 5,16 | 6,32 | 4,49 | -1,36 a -0,99 | 13,86 | 75,9 % |
| Tras el T90 hacia 90–100 % | 2,0 s | 95 | 217 | 4,96 | 6,59 | 3,70 | -1,92 a -1,38 | 13,73 | 82,0 % |
| Igual, con T90 de 6 a <8 s | 0,5 s | 31 | 62 | 5,17 | 5,77 | 4,88 | -0,77 a -0,45 | 13,81 | 75,0 % |
| Igual, con T90 de 6 a <8 s | 1,0 s | 31 | 56 | 5,31 | 6,56 | 4,88 | -1,50 a -0,99 | 13,85 | 75,4 % |
| Igual, con T90 de 6 a <8 s | 2,0 s | 24 | 40 | 5,53 | 7,53 | 4,82 | -2,58 a -1,45 | 14,36 | 81,5 % |
| Antes del T90 hacia <90 % | 0,5 s | 95 | 324 | 7,14 | 9,59 | 7,51 | -3,10 a -1,84 | 25,50 | 83,5 % |
| Antes del T90 hacia <90 % | 1,0 s | 95 | 306 | 7,26 | 13,58 | 8,29 | -7,49 a -5,22 | 26,41 | 85,5 % |
| Antes del T90 hacia <90 % | 2,0 s | 95 | 224 | 6,95 | 19,41 | 9,64 | -14,78 a -10,18 | 26,60 | 87,2 % |
| Destino sobre 100 % | 0,5 s | 85 | 118 | 7,64 | 8,24 | 7,40 | -0,72 a -0,49 | 12,81 | 39,3 % |
| Destino sobre 100 % | 1,0 s | 85 | 118 | 8,05 | 9,34 | 7,21 | -1,50 a -1,09 | 13,17 | 36,0 % |
| Destino sobre 100 % | 2,0 s | 85 | 118 | 8,95 | 12,73 | 7,18 | -4,54 a -3,10 | 14,36 | 36,7 % |
| Controles con blanqueamiento | 0,5 s | 95 | 474 | 6,88 | 6,86 | 7,13 | -0,30 a 0,34 | 21,48 | 80,1 % |
| Controles con blanqueamiento | 1,0 s | 95 | 474 | 6,94 | 7,54 | 7,52 | -1,19 a -0,03 | 21,72 | 80,5 % |
| Controles con blanqueamiento | 2,0 s | 95 | 474 | 7,18 | 9,71 | 8,49 | -3,46 a -1,62 | 21,23 | 79,2 % |

### Con qué frecuencia se cumple la probabilidad prevista

Corte común centrado en 5,75 s y horizonte de un segundo. Proporción del grupo en ese nivel o por encima en el instante objetivo y probabilidad media prevista. El error de Brier es el promedio del error cuadrático de probabilidad. Un valor menor es mejor. Se excluyen tomas sin blanqueamiento o sin perfil.

| Grupo | Nivel | Observado | Pronóstico | Brier de la red | Brier al mantener |
|---|---:|---:|---:|---:|---:|
| Todos | 90 % | 31,4 % | 36,8 % | 0,1256 | 0,1204 |
| Todos | 95 % | 28,2 % | 27,2 % | 0,1034 | 0,1070 |
| Todos | 99 % | 21,4 % | 19,4 % | 0,0854 | 0,0895 |
| Todos | 100 % | 10,1 % | 6,9 % | 0,0711 | 0,0721 |
| 6 a <8 s | 90 % | 22,6 % | 20,1 % | 0,1688 | 0,1777 |
| 6 a <8 s | 95 % | 4,8 % | 9,6 % | 0,0578 | 0,0555 |
| 6 a <8 s | 99 % | 1,6 % | 4,2 % | 0,0205 | 0,0191 |
| 6 a <8 s | 100 % | 1,6 % | 1,8 % | 0,0165 | 0,0164 |
| Controles | 90 % | 0,0 % | 26,4 % | 0,0988 | 0,0721 |
| Controles | 95 % | 0,0 % | 16,1 % | 0,0503 | 0,0370 |
| Controles | 99 % | 0,0 % | 9,0 % | 0,0229 | 0,0157 |
| Controles | 100 % | 0,0 % | 3,4 % | 0,0027 | 0,0020 |

### Banda conjunta por mano

Con los tres horizontes y todas las variantes de una mano, la banda sin ajuste cubrió 17/95 manos completas. Tras ampliar cada lado en 15,46 puntos usando el banco histórico correspondiente, cubrió 75/95. El ancho medio pasó de 16,11 a 47,02 puntos. Este contraste no cambia la admisión.

## Luz y movimiento

### Cuántas recuperaciones alcanzan cada nivel

Se usa la trayectoria de referencia a 30 Hz, incluso para tomas sin perfil visual. La tolerancia de cruce es 10⁻¹⁰ de la amplitud. Las medianas sólo se refieren a los casos en que se observó ese nivel antes del límite. Son segundos adicionales desde el T90.

| Grupo | T90 | Llegan al 95 % | Demora | Llegan al 99 % | Demora | Llegan al 100 % | Demora |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todos | 384 | 272 | 1,46 | 48 | 2,81 | 0 | — |
| 6 a <8 s | 384 | 272 | 1,46 | 48 | 2,81 | 0 | — |

### Pronóstico de la recuperación

Error absoluto medio en puntos porcentuales. Se promedia primero dentro de cada video, luego dentro de cada mano y finalmente entre manos. La columna «frente a mantener» es el intervalo descriptivo del 95 % de la diferencia de error con 2.000 remuestreos de manos. Un intervalo completamente negativo favorece a la red. El ancho y la cobertura corresponden a la banda nominal del 80 %.

| Origen y destino | Horizonte | Manos | Videos | Red | Mantener | Exponencial | Frente a mantener | Ancho | Dentro |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,75 s · todos con blanqueamiento | 0,5 s | 96 | 768 | 2,99 | 3,81 | 3,52 | -1,09 a -0,55 | 14,51 | 94,1 % |
| 5,75 s · todos con blanqueamiento | 1,0 s | 96 | 768 | 2,93 | 5,17 | 3,74 | -2,70 a -1,81 | 14,21 | 94,3 % |
| 5,75 s · todos con blanqueamiento | 2,0 s | 96 | 768 | 3,24 | 7,25 | 4,43 | -4,81 a -3,29 | 14,25 | 92,2 % |
| 5,75 s · T90 de 6 a <8 s | 0,5 s | 96 | 384 | 2,86 | 3,94 | 3,35 | -1,35 a -0,81 | 14,44 | 94,8 % |
| 5,75 s · T90 de 6 a <8 s | 1,0 s | 96 | 384 | 2,89 | 5,77 | 3,39 | -3,29 a -2,47 | 14,15 | 95,3 % |
| 5,75 s · T90 de 6 a <8 s | 2,0 s | 96 | 384 | 3,52 | 9,08 | 3,53 | -6,25 a -4,88 | 14,21 | 96,1 % |
| 5,75 s · controles con blanqueamiento | 0,5 s | 96 | 384 | 3,12 | 3,68 | 3,69 | -0,86 a -0,27 | 14,58 | 93,5 % |
| 5,75 s · controles con blanqueamiento | 1,0 s | 96 | 384 | 2,96 | 4,58 | 4,09 | -2,17 a -1,09 | 14,28 | 93,2 % |
| 5,75 s · controles con blanqueamiento | 2,0 s | 96 | 384 | 2,95 | 5,43 | 5,34 | -3,46 a -1,56 | 14,28 | 88,3 % |
| Antes del T90 hacia 90–100 % | 0,5 s | 96 | 384 | 2,57 | 3,70 | 2,50 | -1,28 a -0,97 | 12,51 | 95,3 % |
| Antes del T90 hacia 90–100 % | 1,0 s | 96 | 384 | 3,11 | 5,39 | 2,76 | -2,54 a -2,00 | 12,91 | 94,7 % |
| Antes del T90 hacia 90–100 % | 2,0 s | 96 | 384 | 3,84 | 9,17 | 3,70 | -5,93 a -4,76 | 14,27 | 93,9 % |
| Igual, con T90 de 6 a <8 s | 0,5 s | 96 | 384 | 2,57 | 3,70 | 2,50 | -1,28 a -0,97 | 12,51 | 95,3 % |
| Igual, con T90 de 6 a <8 s | 1,0 s | 96 | 384 | 3,11 | 5,39 | 2,76 | -2,54 a -2,00 | 12,91 | 94,7 % |
| Igual, con T90 de 6 a <8 s | 2,0 s | 96 | 384 | 3,84 | 9,17 | 3,70 | -5,93 a -4,76 | 14,27 | 93,9 % |
| Tras el T90 hacia 90–100 % | 0,5 s | 96 | 384 | 3,50 | 4,10 | 3,37 | -0,67 a -0,54 | 11,57 | 84,9 % |
| Tras el T90 hacia 90–100 % | 1,0 s | 96 | 384 | 3,82 | 5,02 | 3,51 | -1,33 a -1,08 | 11,97 | 84,5 % |
| Tras el T90 hacia 90–100 % | 2,0 s | 89 | 356 | 4,47 | 6,75 | 3,45 | -2,50 a -2,06 | 12,93 | 86,1 % |
| Igual, con T90 de 6 a <8 s | 0,5 s | 96 | 384 | 3,50 | 4,10 | 3,37 | -0,67 a -0,54 | 11,57 | 84,9 % |
| Igual, con T90 de 6 a <8 s | 1,0 s | 96 | 384 | 3,82 | 5,02 | 3,51 | -1,33 a -1,08 | 11,97 | 84,5 % |
| Igual, con T90 de 6 a <8 s | 2,0 s | 89 | 356 | 4,47 | 6,75 | 3,45 | -2,50 a -2,06 | 12,93 | 86,1 % |
| Antes del T90 hacia <90 % | 0,5 s | 96 | 384 | 5,82 | 6,64 | 6,39 | -1,33 a -0,29 | 23,30 | 89,6 % |
| Antes del T90 hacia <90 % | 1,0 s | 96 | 384 | 5,96 | 9,22 | 7,27 | -4,14 a -2,42 | 24,43 | 89,8 % |
| Antes del T90 hacia <90 % | 2,0 s | 96 | 384 | 5,74 | 16,53 | 9,17 | -12,21 a -9,40 | 24,89 | 91,3 % |
| Controles con blanqueamiento | 0,5 s | 96 | 384 | 4,80 | 5,18 | 5,23 | -0,73 a -0,03 | 19,32 | 88,7 % |
| Controles con blanqueamiento | 1,0 s | 96 | 384 | 4,85 | 6,61 | 5,83 | -2,33 a -1,21 | 19,90 | 88,8 % |
| Controles con blanqueamiento | 2,0 s | 96 | 384 | 4,66 | 10,73 | 7,27 | -6,95 a -5,20 | 20,00 | 88,7 % |

### Con qué frecuencia se cumple la probabilidad prevista

Corte común centrado en 5,75 s y horizonte de un segundo. Proporción del grupo en ese nivel o por encima en el instante objetivo y probabilidad media prevista. El error de Brier es el promedio del error cuadrático de probabilidad. Un valor menor es mejor. Se excluyen tomas sin blanqueamiento o sin perfil.

| Grupo | Nivel | Observado | Pronóstico | Brier de la red | Brier al mantener |
|---|---:|---:|---:|---:|---:|
| Todos | 90 % | 18,8 % | 23,5 % | 0,1522 | 0,1559 |
| Todos | 95 % | 0,0 % | 11,5 % | 0,0275 | 0,0143 |
| Todos | 99 % | 0,0 % | 4,9 % | 0,0104 | 0,0066 |
| Todos | 100 % | 0,0 % | 2,2 % | 0,0037 | 0,0032 |
| 6 a <8 s | 90 % | 37,5 % | 24,0 % | 0,2336 | 0,2753 |
| 6 a <8 s | 95 % | 0,0 % | 11,9 % | 0,0287 | 0,0147 |
| 6 a <8 s | 99 % | 0,0 % | 5,0 % | 0,0107 | 0,0067 |
| 6 a <8 s | 100 % | 0,0 % | 2,2 % | 0,0038 | 0,0032 |
| Controles | 90 % | 0,0 % | 23,0 % | 0,0709 | 0,0366 |
| Controles | 95 % | 0,0 % | 11,2 % | 0,0263 | 0,0139 |
| Controles | 99 % | 0,0 % | 4,7 % | 0,0102 | 0,0066 |
| Controles | 100 % | 0,0 % | 2,2 % | 0,0037 | 0,0032 |

### Banda conjunta por mano

Con los tres horizontes y todas las variantes de una mano, la banda sin ajuste cubrió 65/96 manos completas. Tras ampliar cada lado en 1,64 puntos usando el banco histórico correspondiente, cubrió 84/96. El ancho medio pasó de 14,32 a 17,60 puntos. Este contraste no cambia la admisión.

## Deriva de color

### Cuántas recuperaciones alcanzan cada nivel

Se usa la trayectoria de referencia a 30 Hz, incluso para tomas sin perfil visual. La tolerancia de cruce es 10⁻¹⁰ de la amplitud. Las medianas sólo se refieren a los casos en que se observó ese nivel antes del límite. Son segundos adicionales desde el T90.

| Grupo | T90 | Llegan al 95 % | Demora | Llegan al 99 % | Demora | Llegan al 100 % | Demora |
|---|---:|---:|---:|---:|---:|---:|---:|
| Todos | 96 | 72 | 1,34 | 24 | 2,70 | 0 | — |
| 6 a <8 s | 32 | 32 | 1,53 | 6 | 2,84 | 0 | — |
| 8 a 10 s | 32 | 8 | 1,14 | 0 | — | 0 | — |

### Pronóstico de la recuperación

Error absoluto medio en puntos porcentuales. Se promedia primero dentro de cada video, luego dentro de cada mano y finalmente entre manos. La columna «frente a mantener» es el intervalo descriptivo del 95 % de la diferencia de error con 2.000 remuestreos de manos. Un intervalo completamente negativo favorece a la red. El ancho y la cobertura corresponden a la banda nominal del 80 %.

| Origen y destino | Horizonte | Manos | Videos | Red | Mantener | Exponencial | Frente a mantener | Ancho | Dentro |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,75 s · todos con blanqueamiento | 0,5 s | 47 | 188 | 5,08 | 4,58 | 5,24 | -0,13 a 1,14 | 17,19 | 90,4 % |
| 5,75 s · todos con blanqueamiento | 1,0 s | 47 | 188 | 4,31 | 4,93 | 4,63 | -1,53 a 0,27 | 16,67 | 91,0 % |
| 5,75 s · todos con blanqueamiento | 2,0 s | 47 | 188 | 3,70 | 7,19 | 4,63 | -4,90 a -2,26 | 16,10 | 91,0 % |
| 5,75 s · T90 de 6 a <8 s | 0,5 s | 16 | 32 | 3,53 | 3,91 | 3,56 | -1,49 a 0,67 | 16,89 | 100,0 % |
| 5,75 s · T90 de 6 a <8 s | 1,0 s | 16 | 32 | 2,74 | 5,24 | 2,70 | -4,06 a -0,93 | 16,30 | 100,0 % |
| 5,75 s · T90 de 6 a <8 s | 2,0 s | 16 | 32 | 3,60 | 9,07 | 2,89 | -7,35 a -3,83 | 15,77 | 100,0 % |
| 5,75 s · controles con blanqueamiento | 0,5 s | 47 | 94 | 5,12 | 4,45 | 5,44 | 0,03 a 1,30 | 17,35 | 91,5 % |
| 5,75 s · controles con blanqueamiento | 1,0 s | 47 | 94 | 4,33 | 4,45 | 5,08 | -1,08 a 0,80 | 16,80 | 93,6 % |
| 5,75 s · controles con blanqueamiento | 2,0 s | 47 | 94 | 3,52 | 5,86 | 5,62 | -3,89 a -0,90 | 16,19 | 92,6 % |
| Antes del T90 hacia 90–100 % | 0,5 s | 47 | 94 | 2,56 | 3,54 | 2,72 | -1,20 a -0,73 | 14,83 | 98,9 % |
| Antes del T90 hacia 90–100 % | 1,0 s | 47 | 94 | 3,07 | 5,43 | 3,03 | -2,83 a -1,91 | 14,94 | 95,9 % |
| Antes del T90 hacia 90–100 % | 2,0 s | 47 | 94 | 4,10 | 9,71 | 3,34 | -6,60 a -4,64 | 15,85 | 95,2 % |
| Igual, con T90 de 6 a <8 s | 0,5 s | 16 | 32 | 3,00 | 4,05 | 2,87 | -1,39 a -0,71 | 15,24 | 100,0 % |
| Igual, con T90 de 6 a <8 s | 1,0 s | 16 | 32 | 3,39 | 5,44 | 3,07 | -2,65 a -1,49 | 15,16 | 98,4 % |
| Igual, con T90 de 6 a <8 s | 2,0 s | 16 | 32 | 4,01 | 8,73 | 3,38 | -5,97 a -3,42 | 15,63 | 99,1 % |
| Tras el T90 hacia 90–100 % | 0,5 s | 44 | 88 | 3,77 | 4,26 | 3,65 | -0,61 a -0,38 | 13,68 | 87,1 % |
| Tras el T90 hacia 90–100 % | 1,0 s | 40 | 80 | 4,42 | 5,45 | 4,05 | -1,25 a -0,84 | 13,63 | 85,7 % |
| Tras el T90 hacia 90–100 % | 2,0 s | 30 | 60 | 5,44 | 7,18 | 4,25 | -2,14 a -1,36 | 14,12 | 80,5 % |
| Igual, con T90 de 6 a <8 s | 0,5 s | 16 | 32 | 4,30 | 4,82 | 4,18 | -0,70 a -0,33 | 14,33 | 93,0 % |
| Igual, con T90 de 6 a <8 s | 1,0 s | 16 | 32 | 4,64 | 5,73 | 4,42 | -1,43 a -0,73 | 14,24 | 91,2 % |
| Igual, con T90 de 6 a <8 s | 2,0 s | 14 | 28 | 5,58 | 7,45 | 4,60 | -2,53 a -1,23 | 14,67 | 87,1 % |
| Antes del T90 hacia <90 % | 0,5 s | 47 | 94 | 6,85 | 6,46 | 7,12 | -0,66 a 1,34 | 24,93 | 88,4 % |
| Antes del T90 hacia <90 % | 1,0 s | 47 | 94 | 6,82 | 8,94 | 7,49 | -3,89 a -0,40 | 25,91 | 89,0 % |
| Antes del T90 hacia <90 % | 2,0 s | 47 | 94 | 7,12 | 17,13 | 9,22 | -13,09 a -6,72 | 26,25 | 87,9 % |
| Controles con blanqueamiento | 0,5 s | 47 | 94 | 6,11 | 5,49 | 6,34 | -0,02 a 1,25 | 21,30 | 87,0 % |
| Controles con blanqueamiento | 1,0 s | 47 | 94 | 6,04 | 6,34 | 6,60 | -1,38 a 0,75 | 21,67 | 86,6 % |
| Controles con blanqueamiento | 2,0 s | 47 | 94 | 6,17 | 9,94 | 7,66 | -5,36 a -2,12 | 21,34 | 84,7 % |

### Con qué frecuencia se cumple la probabilidad prevista

Corte común centrado en 5,75 s y horizonte de un segundo. Proporción del grupo en ese nivel o por encima en el instante objetivo y probabilidad media prevista. El error de Brier es el promedio del error cuadrático de probabilidad. Un valor menor es mejor. Se excluyen tomas sin blanqueamiento o sin perfil.

| Grupo | Nivel | Observado | Pronóstico | Brier de la red | Brier al mantener |
|---|---:|---:|---:|---:|---:|
| Todos | 90 % | 25,5 % | 28,9 % | 0,1588 | 0,1646 |
| Todos | 95 % | 10,6 % | 18,1 % | 0,0878 | 0,0814 |
| Todos | 99 % | 2,1 % | 10,0 % | 0,0363 | 0,0236 |
| Todos | 100 % | 0,0 % | 3,4 % | 0,0027 | 0,0014 |
| 6 a <8 s | 90 % | 50,0 % | 26,1 % | 0,2414 | 0,2912 |
| 6 a <8 s | 95 % | 0,0 % | 14,7 % | 0,0351 | 0,0194 |
| 6 a <8 s | 99 % | 0,0 % | 7,1 % | 0,0104 | 0,0058 |
| 6 a <8 s | 100 % | 0,0 % | 2,9 % | 0,0015 | 0,0009 |
| Controles | 90 % | 0,0 % | 27,3 % | 0,1099 | 0,0764 |
| Controles | 95 % | 0,0 % | 16,7 % | 0,0580 | 0,0353 |
| Controles | 99 % | 0,0 % | 8,9 % | 0,0231 | 0,0109 |
| Controles | 100 % | 0,0 % | 3,1 % | 0,0021 | 0,0012 |

### Banda conjunta por mano

Con los tres horizontes y todas las variantes de una mano, la banda sin ajuste cubrió 36/47 manos completas. Tras ampliar cada lado en 1,15 puntos usando el banco histórico correspondiente, cubrió 40/47. El ancho medio pasó de 16,65 a 18,95 puntos. Este contraste no cambia la admisión.

## Cómo interpretar las comparaciones

Las mediciones fijas evalúan un mismo centro de ventana. Los grupos que se definen por el destino real son descriptivos y no se pueden reconocer con certeza de antemano. El nivel al destino y el primer paso por ese nivel son variables distintas. Se conserva el signo del déficit en los rebotes. El modelo usa 125 ms de imágenes posteriores al centro de la ventana. Por tanto, al terminar de observarla, para el horizonte nominal de 1 s quedan 0,875 s hasta el centro de destino. La comprobación por prefijos se refiere a la red sobre el tejido ya seguido. Los resultados son simulados.
