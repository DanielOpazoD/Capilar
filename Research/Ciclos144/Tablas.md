# Resultados del examen 149

La precisión expresa la proporción de cifras válidas con error absoluto menor de 0,50 s. La cobertura incluye los fallos de registro en el denominador. Los falsos incluyen controles y anuncios prematuros. El error medio es absoluto. Los estratos de tiempo verdadero excluyen controles, por lo que en ellos se informa aparte de las anticipaciones.

## General · 960 videos

| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 82B | 86/384 · 22,4 % | 72/86 · 83,7 % | 72/384 · 18,8 % | 0,295 s | 3 | 0 |
| 85 | 96/384 · 25,0 % | 78/96 · 81,2 % | 78/384 · 20,3 % | 0,315 s | 4 | 0 |
| 130 | 100/384 · 26,0 % | 83/100 · 83,0 % | 83/384 · 21,6 % | 0,268 s | 3 | 0 |
| 136 | 104/384 · 27,1 % | 90/104 · 86,5 % | 90/384 · 23,4 % | 0,272 s | 3 | 0 |
| 142 | 88/384 · 22,9 % | 71/88 · 80,7 % | 71/384 · 18,5 % | 0,268 s | 1 | 0 |
| 148 | 86/384 · 22,4 % | 71/86 · 82,6 % | 71/384 · 18,5 % | 0,258 s | 1 | 0 |

### De 6 a menos de 8 s

| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 82B | 6/64 · 9,4 % | 4/6 · 66,7 % | 4/64 · 6,2 % | 0,444 s | 1 | 0 |
| 85 | 8/64 · 12,5 % | 5/8 · 62,5 % | 5/64 · 7,8 % | 0,553 s | 2 | 0 |
| 130 | 7/64 · 10,9 % | 5/7 · 71,4 % | 5/64 · 7,8 % | 0,330 s | 0 | 0 |
| 136 | 6/64 · 9,4 % | 5/6 · 83,3 % | 5/64 · 7,8 % | 0,190 s | 0 | 0 |
| 142 | 5/64 · 7,8 % | 5/5 · 100,0 % | 5/64 · 7,8 % | 0,066 s | 0 | 0 |
| 148 | 5/64 · 7,8 % | 5/5 · 100,0 % | 5/64 · 7,8 % | 0,076 s | 0 | 0 |

### De 8 a 10 s

| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 82B | 6/64 · 9,4 % | 5/6 · 83,3 % | 5/64 · 7,8 % | 0,324 s | 1 | 0 |
| 85 | 6/64 · 9,4 % | 5/6 · 83,3 % | 5/64 · 7,8 % | 0,313 s | 1 | 0 |
| 130 | 6/64 · 9,4 % | 5/6 · 83,3 % | 5/64 · 7,8 % | 0,284 s | 1 | 0 |
| 136 | 6/64 · 9,4 % | 5/6 · 83,3 % | 5/64 · 7,8 % | 0,270 s | 0 | 0 |
| 142 | 2/64 · 3,1 % | 2/2 · 100,0 % | 2/64 · 3,1 % | 0,141 s | 0 | 0 |
| 148 | 2/64 · 3,1 % | 2/2 · 100,0 % | 2/64 · 3,1 % | 0,112 s | 0 | 0 |

### Cambio del 148 en las recuperaciones de 6 a menos de 8 s

Intervalos descriptivos del 95 % de la diferencia. Se remuestrean manos completas 10.000 veces. Los cambios de cobertura, rendimiento global y precisión están en puntos porcentuales. El rendimiento global es la proporción de aciertos sobre todas las recuperaciones del tramo.

| Comparador | Cobertura | Rendimiento global | Precisión | Error medio en s | Réplicas con ambas precisiones |
|---|---:|---:|---:|---:|---:|
| 85 | -12,5 a 0,0 | 0,0 a 0,0 | 0,0 a 77,8 | -0,921 a -0,086 | 9583 |
| 136 | -4,7 a 0,0 | 0,0 a 0,0 | 0,0 a 57,1 | -0,345 a -0,005 | 9583 |
| 142 | 0,0 a 0,0 | 0,0 a 0,0 | 0,0 a 0,0 | 0,004 a 0,021 | 9583 |

### Recuperación óptica en las tres últimas ventanas

Error absoluto en puntos de recuperación, promediado por video. Incluye abstenciones con señal y excluye videos sin blanqueamiento o sin seguimiento. La columna 140 es la media de las dos familias que observan todo el pulpejo en la ronda previa. La mezcla 148 pondera las cuatro reconstrucciones según la señal.

| Casos | n | Halo | Falange | Tejido | Conjunta | 140 | Mezcla 148 | Correlación halo y falange |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Todos | 854 | 4,28 | 4,29 | 4,34 | 4,23 | 4,05 | 4,27 | 0,989 |
| 6 a <8 s | 62 | 7,25 | 7,11 | 7,24 | 7,08 | 6,68 | 7,15 | 0,990 |
| Controles | 474 | 3,35 | 3,31 | 3,41 | 3,35 | 3,32 | 3,36 | 0,980 |
| Detención de 89 a <90 % | 133 | 1,07 | 1,13 | 1,27 | 1,17 | 1,27 | 1,15 | 0,949 |

### Cobertura por condición

| Grupo | 85 | 136 | 142 | 148 | Aciertos del 148 | Falsos del 148 |
|---|---:|---:|---:|---:|---:|---:|
| Sin guante | 51/160 · 31,9 % | 52/160 · 32,5 % | 41/160 · 25,6 % | 41/160 · 25,6 % | 36 | 0 |
| Con guante | 45/224 · 20,1 % | 52/224 · 23,2 % | 47/224 · 21,0 % | 45/224 · 20,1 % | 35 | 0 |
| Cámara examen | 54/192 · 28,1 % | 58/192 · 30,2 % | 47/192 · 24,5 % | 46/192 · 24,0 % | 37 | 0 |
| Cámara replica | 42/192 · 21,9 % | 46/192 · 24,0 % | 41/192 · 21,4 % | 40/192 · 20,8 % | 34 | 0 |

## Deriva de color · 192 videos

| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 82B | 9/96 · 9,4 % | 8/9 · 88,9 % | 8/96 · 8,3 % | 0,195 s | 0 | 0 |
| 85 | 9/96 · 9,4 % | 9/9 · 100,0 % | 9/96 · 9,4 % | 0,151 s | 0 | 0 |
| 130 | 9/96 · 9,4 % | 8/9 · 88,9 % | 8/96 · 8,3 % | 0,196 s | 0 | 0 |
| 136 | 9/96 · 9,4 % | 8/9 · 88,9 % | 8/96 · 8,3 % | 0,222 s | 0 | 0 |
| 142 | 6/96 · 6,2 % | 5/6 · 83,3 % | 5/96 · 5,2 % | 0,178 s | 0 | 0 |
| 148 | 8/96 · 8,3 % | 7/8 · 87,5 % | 7/96 · 7,3 % | 0,137 s | 0 | 0 |

### De 6 a menos de 8 s

| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 82B | 4/32 · 12,5 % | 4/4 · 100,0 % | 4/32 · 12,5 % | 0,104 s | 0 | 0 |
| 85 | 4/32 · 12,5 % | 4/4 · 100,0 % | 4/32 · 12,5 % | 0,080 s | 0 | 0 |
| 130 | 4/32 · 12,5 % | 4/4 · 100,0 % | 4/32 · 12,5 % | 0,143 s | 0 | 0 |
| 136 | 4/32 · 12,5 % | 4/4 · 100,0 % | 4/32 · 12,5 % | 0,180 s | 0 | 0 |
| 142 | 2/32 · 6,2 % | 2/2 · 100,0 % | 2/32 · 6,2 % | 0,087 s | 0 | 0 |
| 148 | 4/32 · 12,5 % | 4/4 · 100,0 % | 4/32 · 12,5 % | 0,082 s | 0 | 0 |

### De 8 a 10 s

| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 82B | 0/32 · 0,0 % | — | 0/32 · 0,0 % | — s | 0 | 0 |
| 85 | 0/32 · 0,0 % | — | 0/32 · 0,0 % | — s | 0 | 0 |
| 130 | 0/32 · 0,0 % | — | 0/32 · 0,0 % | — s | 0 | 0 |
| 136 | 0/32 · 0,0 % | — | 0/32 · 0,0 % | — s | 0 | 0 |
| 142 | 0/32 · 0,0 % | — | 0/32 · 0,0 % | — s | 0 | 0 |
| 148 | 0/32 · 0,0 % | — | 0/32 · 0,0 % | — s | 0 | 0 |

### Cambio del 148 en las recuperaciones de 6 a menos de 8 s

Intervalos descriptivos del 95 % de la diferencia. Se remuestrean manos completas 10.000 veces. Los cambios de cobertura, rendimiento global y precisión están en puntos porcentuales. El rendimiento global es la proporción de aciertos sobre todas las recuperaciones del tramo.

| Comparador | Cobertura | Rendimiento global | Precisión | Error medio en s | Réplicas con ambas precisiones |
|---|---:|---:|---:|---:|---:|
| 85 | 0,0 a 0,0 | 0,0 a 0,0 | 0,0 a 0,0 | -0,033 a 0,038 | 8833 |
| 136 | 0,0 a 0,0 | 0,0 a 0,0 | 0,0 a 0,0 | -0,182 a -0,013 | 8833 |
| 142 | 0,0 a 18,8 | 0,0 a 18,8 | 0,0 a 0,0 | -0,005 a -0,002 | 6419 |

### Recuperación óptica en las tres últimas ventanas

Error absoluto en puntos de recuperación, promediado por video. Incluye abstenciones con señal y excluye videos sin blanqueamiento o sin seguimiento. La columna 140 es la media de las dos familias que observan todo el pulpejo en la ronda previa. La mezcla 148 pondera las cuatro reconstrucciones según la señal.

| Casos | n | Halo | Falange | Tejido | Conjunta | 140 | Mezcla 148 | Correlación halo y falange |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Todos | 192 | 3,88 | 3,86 | 3,87 | 3,86 | 3,85 | 3,85 | 0,990 |
| 6 a <8 s | 32 | 4,68 | 4,62 | 4,71 | 4,66 | 4,56 | 4,62 | 0,987 |
| Controles | 96 | 2,95 | 3,00 | 3,06 | 3,05 | 3,08 | 3,02 | 0,976 |
| Detención de 89 a <90 % | 20 | 1,21 | 1,23 | 1,27 | 1,33 | 1,44 | 1,27 | 0,903 |

### Cobertura por condición

| Grupo | 85 | 136 | 142 | 148 | Aciertos del 148 | Falsos del 148 |
|---|---:|---:|---:|---:|---:|---:|
| Sin guante | 9/58 · 15,5 % | 9/58 · 15,5 % | 6/58 · 10,3 % | 8/58 · 13,8 % | 7 | 0 |
| Con guante | 0/38 · 0,0 % | 0/38 · 0,0 % | 0/38 · 0,0 % | 0/38 · 0,0 % | 0 | 0 |
| Cámara examen | 4/48 · 8,3 % | 4/48 · 8,3 % | 2/48 · 4,2 % | 4/48 · 8,3 % | 3 | 0 |
| Cámara replica | 5/48 · 10,4 % | 5/48 · 10,4 % | 4/48 · 8,3 % | 4/48 · 8,3 % | 4 | 0 |

## Luz y movimiento · 768 videos

| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 82B | 53/384 · 13,8 % | 46/53 · 86,8 % | 46/384 · 12,0 % | 0,272 s | 0 | 0 |
| 85 | 64/384 · 16,7 % | 55/64 · 85,9 % | 55/384 · 14,3 % | 0,272 s | 0 | 0 |
| 130 | 65/384 · 16,9 % | 54/65 · 83,1 % | 54/384 · 14,1 % | 0,267 s | 1 | 0 |
| 136 | 78/384 · 20,3 % | 66/78 · 84,6 % | 66/384 · 17,2 % | 0,290 s | 1 | 0 |
| 142 | 53/384 · 13,8 % | 48/53 · 90,6 % | 48/384 · 12,5 % | 0,232 s | 2 | 0 |
| 148 | 51/384 · 13,3 % | 46/51 · 90,2 % | 46/384 · 12,0 % | 0,216 s | 1 | 0 |

### Cambio del 148 en las recuperaciones de 6 a menos de 8 s

Intervalos descriptivos del 95 % de la diferencia. Se remuestrean manos completas 10.000 veces. Los cambios de cobertura, rendimiento global y precisión están en puntos porcentuales. El rendimiento global es la proporción de aciertos sobre todas las recuperaciones del tramo.

| Comparador | Cobertura | Rendimiento global | Precisión | Error medio en s | Réplicas con ambas precisiones |
|---|---:|---:|---:|---:|---:|
| 85 | -7,0 a 0,3 | -5,5 a 1,0 | -6,2 a 14,2 | -0,120 a 0,020 | 10000 |
| 136 | -10,7 a -3,4 | -8,3 a -2,3 | -3,1 a 13,4 | -0,150 a 0,003 | 10000 |
| 142 | -2,1 a 1,0 | -1,8 a 1,0 | -5,7 a 4,9 | -0,058 a 0,020 | 10000 |

### Recuperación óptica en las tres últimas ventanas

Error absoluto en puntos de recuperación, promediado por video. Incluye abstenciones con señal y excluye videos sin blanqueamiento o sin seguimiento. La columna 140 es la media de las dos familias que observan todo el pulpejo en la ronda previa. La mezcla 148 pondera las cuatro reconstrucciones según la señal.

| Casos | n | Halo | Falange | Tejido | Conjunta | 140 | Mezcla 148 | Correlación halo y falange |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Todos | 768 | 3,32 | 3,32 | 3,28 | 3,28 | 3,27 | 3,28 | 0,987 |
| 6 a <8 s | 384 | 4,22 | 4,25 | 4,12 | 4,15 | 4,22 | 4,16 | 0,966 |
| Controles | 384 | 2,41 | 2,38 | 2,45 | 2,41 | 2,31 | 2,40 | 0,980 |
| Detención de 89 a <90 % | 104 | 1,13 | 1,19 | 1,27 | 1,11 | 1,30 | 1,16 | 0,908 |

### Cobertura por condición

| Grupo | 85 | 136 | 142 | 148 | Aciertos del 148 | Falsos del 148 |
|---|---:|---:|---:|---:|---:|---:|
| Sin guante | 25/172 · 14,5 % | 29/172 · 16,9 % | 20/172 · 11,6 % | 21/172 · 12,2 % | 18 | 0 |
| Con guante | 39/212 · 18,4 % | 49/212 · 23,1 % | 33/212 · 15,6 % | 30/212 · 14,2 % | 28 | 0 |
| Cámara examen | 26/192 · 13,5 % | 34/192 · 17,7 % | 23/192 · 12,0 % | 20/192 · 10,4 % | 18 | 0 |
| Cámara replica | 38/192 · 19,8 % | 44/192 · 22,9 % | 30/192 · 15,6 % | 31/192 · 16,1 % | 28 | 0 |
| Sin intervención añadida | 23/96 · 24,0 % | 26/96 · 27,1 % | 15/96 · 15,6 % | 15/96 · 15,6 % | 14 | 0 |
| Foco | 7/96 · 7,3 % | 9/96 · 9,4 % | 10/96 · 10,4 % | 9/96 · 9,4 % | 8 | 0 |
| Movimiento | 28/96 · 29,2 % | 32/96 · 33,3 % | 17/96 · 17,7 % | 18/96 · 18,8 % | 16 | 0 |
| Ambos | 6/96 · 6,2 % | 11/96 · 11,5 % | 11/96 · 11,5 % | 9/96 · 9,4 % | 8 | 0 |

## Suma descriptiva de los tres bancos

La prevalencia y las condiciones de esta mezcla artificial no representan una población clínica.

| Lector | Cobertura | Precisión | Aciertos / recuperaciones | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 82B | 148/864 · 17,1 % | 126/148 · 85,1 % | 126/864 · 14,6 % | 0,281 s | 3 | 0 |
| 85 | 169/864 · 19,6 % | 142/169 · 84,0 % | 142/864 · 16,4 % | 0,290 s | 4 | 0 |
| 130 | 174/864 · 20,1 % | 145/174 · 83,3 % | 145/864 · 16,8 % | 0,264 s | 4 | 0 |
| 136 | 191/864 · 22,1 % | 164/191 · 85,9 % | 164/864 · 19,0 % | 0,277 s | 4 | 0 |
| 142 | 147/864 · 17,0 % | 124/147 · 84,4 % | 124/864 · 14,4 % | 0,251 s | 3 | 0 |
| 148 | 145/864 · 16,8 % | 124/145 · 85,5 % | 124/864 · 14,4 % | 0,237 s | 2 | 0 |
