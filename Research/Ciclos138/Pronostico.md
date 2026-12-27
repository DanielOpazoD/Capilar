# Combinación exponencial y neuronal

La prueba de color incluye tomas rechazadas y requiere blanqueamiento simulado, perfil disponible y destino dentro de 10 s. El error de recuperación está expresado en puntos porcentuales. Cada mano tiene el mismo peso tras promediar primero por video. Se consideran todos los instantes disponibles, sin completar lo que falte después del límite.

La red y la exponencial del 140 parten del mismo déficit estimado. La red 134 es el pronóstico de la ronda anterior. Las dos últimas columnas muestran intervalos descriptivos del 95 % del cambio de error del híbrido, con 2.000 remuestreos por mano. Un intervalo negativo favorece al híbrido. La extrapolación con final libre es un comparador independiente.

## General

| Grupo | Plazo | Manos | Videos | Híbrido | Red | Exponencial | Final libre | Mantener | Red 134 | Frente a red | Frente a exponencial |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Todas las ventanas | 0,5 s | 96 | 859 | 6,14 | 6,11 | 6,95 | 7,16 | 7,44 | 7,02 | -0,01 a 0,07 | -0,95 a -0,67 |
| Todas las ventanas | 1,0 s | 96 | 859 | 6,42 | 6,46 | 8,32 | 8,71 | 9,89 | 7,37 | -0,09 a 0,01 | -2,14 a -1,63 |
| Todas las ventanas | 2,0 s | 96 | 859 | 6,78 | 6,93 | 10,86 | 11,73 | 14,95 | 7,82 | -0,20 a -0,08 | -4,40 a -3,73 |
| 5,75 s | 0,5 s | 96 | 859 | 5,33 | 5,36 | 5,32 | 5,32 | 5,24 | 5,80 | -0,07 a 0,02 | -0,05 a 0,08 |
| 5,75 s | 1,0 s | 96 | 859 | 5,21 | 5,25 | 5,20 | 5,35 | 5,62 | 5,55 | -0,12 a 0,03 | -0,10 a 0,11 |
| 5,75 s | 2,0 s | 96 | 859 | 5,11 | 5,17 | 5,22 | 5,51 | 6,53 | 5,25 | -0,14 a 0,02 | -0,30 a 0,08 |
| 5,75 s en lentos | 0,5 s | 31 | 62 | 3,35 | 3,25 | 3,49 | 4,22 | 4,80 | 3,66 | -0,01 a 0,20 | -0,27 a -0,02 |
| 5,75 s en lentos | 1,0 s | 31 | 62 | 3,74 | 3,73 | 3,82 | 4,88 | 7,08 | 3,93 | -0,19 a 0,19 | -0,33 a 0,19 |
| 5,75 s en lentos | 2,0 s | 31 | 62 | 6,07 | 6,68 | 5,23 | 6,84 | 11,93 | 5,98 | -0,80 a -0,42 | 0,37 a 1,31 |
| 5,75 s en controles | 0,5 s | 96 | 477 | 5,21 | 5,28 | 5,15 | 5,09 | 4,68 | 6,26 | -0,12 a -0,01 | -0,01 a 0,14 |
| 5,75 s en controles | 1,0 s | 96 | 477 | 5,10 | 5,16 | 5,06 | 5,08 | 4,74 | 5,97 | -0,17 a 0,04 | -0,10 a 0,17 |
| 5,75 s en controles | 2,0 s | 96 | 477 | 5,04 | 4,96 | 5,34 | 5,22 | 5,19 | 5,58 | -0,03 a 0,21 | -0,57 a -0,03 |
| Lentos previos al cruce | 0,5 s | 31 | 62 | 5,66 | 5,63 | 6,68 | 7,30 | 7,86 | 6,27 | -0,10 a 0,16 | -1,48 a -0,50 |
| Lentos previos al cruce | 1,0 s | 31 | 62 | 6,06 | 5,97 | 8,77 | 9,71 | 12,12 | 6,54 | -0,06 a 0,23 | -3,43 a -1,86 |
| Lentos previos al cruce | 2,0 s | 31 | 62 | 6,60 | 6,58 | 12,11 | 13,69 | 19,82 | 6,87 | -0,16 a 0,18 | -6,33 a -4,60 |
| Lentos hacia 90–100 % | 0,5 s | 31 | 62 | 4,02 | 4,09 | 3,95 | 4,57 | 5,54 | 3,82 | -0,15 a 0,01 | -0,02 a 0,16 |
| Lentos hacia 90–100 % | 1,0 s | 31 | 62 | 5,13 | 5,39 | 4,82 | 5,66 | 8,12 | 4,99 | -0,40 a -0,13 | 0,12 a 0,50 |
| Lentos hacia 90–100 % | 2,0 s | 31 | 62 | 5,88 | 6,45 | 5,15 | 6,88 | 12,29 | 5,82 | -0,78 a -0,36 | 0,23 a 1,20 |
| Todos los controles | 0,5 s | 96 | 477 | 5,99 | 6,00 | 6,63 | 6,68 | 6,68 | 7,27 | -0,06 a 0,03 | -0,80 a -0,49 |
| Todos los controles | 1,0 s | 96 | 477 | 6,32 | 6,33 | 8,00 | 8,11 | 8,76 | 7,61 | -0,07 a 0,05 | -1,97 a -1,39 |
| Todos los controles | 2,0 s | 96 | 477 | 6,71 | 6,66 | 10,74 | 11,05 | 13,44 | 8,06 | -0,02 a 0,13 | -4,42 a -3,60 |

### Relojes con admisiones idénticas

Se compara el error del T90 sobre las tomas confirmadas por el 142. Esto aísla la estimación temporal. Las tres variantes del 142 cambian sólo la trayectoria proyectada que entra al reloj y conservan los demás rasgos, incluidos los pesos como descriptores, y los mismos coeficientes. Las fechas sugeridas por el 130 se incluyen incluso si su propia regla se habría abstenido.

| Grupo | Estimador | Aciertos / válidas | Error absoluto medio | Sesgo | Errores ≥1 s |
|---|---|---:|---:|---:|---:|
| Todas | Propuesta 130 | 81 / 95 | 0,294 | -0,003 | 1 |
| Todas | Color observado | 68 / 95 | 0,373 | 0,258 | 5 |
| Todas | Red | 63 / 95 | 0,428 | 0,360 | 7 |
| Todas | Exponencial | 67 / 95 | 0,371 | 0,253 | 6 |
| Todas | Combinación y voto | 59 / 95 | 0,446 | 0,380 | 7 |
| Todas | 142 con proyección neuronal | 83 / 95 | 0,285 | 0,046 | 1 |
| Todas | 142 con proyección exponencial | 82 / 95 | 0,286 | 0,038 | 1 |
| Todas | 142 con promedio simple | 83 / 95 | 0,286 | 0,041 | 1 |
| Todas | 142 final | 83 / 95 | 0,285 | 0,042 | 1 |
| 6 a <8 s | Propuesta 130 | 5 / 6 | 0,354 | -0,314 | 0 |
| 6 a <8 s | Color observado | 5 / 6 | 0,273 | -0,124 | 0 |
| 6 a <8 s | Red | 5 / 6 | 0,315 | 0,036 | 0 |
| 6 a <8 s | Exponencial | 5 / 6 | 0,364 | -0,116 | 1 |
| 6 a <8 s | Combinación y voto | 5 / 6 | 0,280 | -0,036 | 0 |
| 6 a <8 s | 142 con proyección neuronal | 5 / 6 | 0,322 | -0,322 | 1 |
| 6 a <8 s | 142 con proyección exponencial | 4 / 6 | 0,344 | -0,344 | 1 |
| 6 a <8 s | 142 con promedio simple | 5 / 6 | 0,335 | -0,335 | 1 |
| 6 a <8 s | 142 final | 5 / 6 | 0,331 | -0,331 | 1 |

### Por qué no hubo cifra entre 6 y menos de 8 s

- 25 · El color estimado no sostiene el 90 % en las últimas tres ventanas
- 16 · Las dos zonas de comprobación no corroboran el cambio
- 2 · Sin seguimiento
- 6 · Confirmación óptica
- 14 · Evidencia insuficiente frente a los controles
- 1 · Recuperación sin corroboración suficiente

## Luz y movimiento

| Grupo | Plazo | Manos | Videos | Híbrido | Red | Exponencial | Final libre | Mantener | Red 134 | Frente a red | Frente a exponencial |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Todas las ventanas | 0,5 s | 96 | 768 | 4,90 | 4,98 | 5,32 | 5,65 | 5,76 | 6,06 | -0,14 a -0,01 | -0,63 a -0,21 |
| Todas las ventanas | 1,0 s | 96 | 768 | 5,36 | 5,40 | 6,97 | 7,50 | 8,68 | 6,39 | -0,11 a 0,02 | -1,95 a -1,26 |
| Todas las ventanas | 2,0 s | 96 | 768 | 5,94 | 5,88 | 10,21 | 11,00 | 15,01 | 6,80 | -0,01 a 0,11 | -4,68 a -3,85 |
| 5,75 s | 0,5 s | 96 | 768 | 2,55 | 2,52 | 2,61 | 3,31 | 3,50 | 3,00 | -0,01 a 0,06 | -0,10 a -0,01 |
| 5,75 s | 1,0 s | 96 | 768 | 2,57 | 2,57 | 2,71 | 3,83 | 5,23 | 2,84 | -0,07 a 0,06 | -0,24 a -0,05 |
| 5,75 s | 2,0 s | 96 | 768 | 3,36 | 3,53 | 3,52 | 4,70 | 7,76 | 3,38 | -0,24 a -0,10 | -0,30 a -0,02 |
| 5,75 s en lentos | 0,5 s | 96 | 384 | 2,40 | 2,42 | 2,41 | 3,18 | 3,68 | 2,84 | -0,06 a 0,02 | -0,06 a 0,04 |
| 5,75 s en lentos | 1,0 s | 96 | 384 | 2,43 | 2,59 | 2,37 | 3,81 | 6,02 | 2,75 | -0,24 a -0,08 | -0,07 a 0,18 |
| 5,75 s en lentos | 2,0 s | 96 | 384 | 3,61 | 4,34 | 2,67 | 4,94 | 10,07 | 3,50 | -0,83 a -0,64 | 0,69 a 1,17 |
| 5,75 s en controles | 0,5 s | 96 | 384 | 2,70 | 2,63 | 2,80 | 3,43 | 3,31 | 3,16 | 0,03 a 0,11 | -0,15 a -0,05 |
| 5,75 s en controles | 1,0 s | 96 | 384 | 2,71 | 2,55 | 3,05 | 3,84 | 4,44 | 2,93 | 0,08 a 0,23 | -0,45 a -0,23 |
| 5,75 s en controles | 2,0 s | 96 | 384 | 3,11 | 2,71 | 4,36 | 4,46 | 5,45 | 3,25 | 0,26 a 0,53 | -1,46 a -1,03 |
| Lentos previos al cruce | 0,5 s | 96 | 384 | 5,44 | 5,55 | 6,04 | 6,47 | 6,68 | 7,00 | -0,19 a -0,02 | -0,89 a -0,31 |
| Lentos previos al cruce | 1,0 s | 96 | 384 | 5,84 | 5,92 | 7,96 | 8,70 | 10,45 | 7,15 | -0,16 a -0,00 | -2,57 a -1,67 |
| Lentos previos al cruce | 2,0 s | 96 | 384 | 6,21 | 6,31 | 10,89 | 12,16 | 17,53 | 7,19 | -0,17 a -0,03 | -5,19 a -4,16 |
| Lentos hacia 90–100 % | 0,5 s | 96 | 384 | 2,78 | 2,93 | 2,62 | 2,82 | 4,09 | 2,84 | -0,18 a -0,12 | 0,13 a 0,20 |
| Lentos hacia 90–100 % | 1,0 s | 96 | 384 | 3,08 | 3,46 | 2,63 | 3,29 | 5,89 | 3,25 | -0,43 a -0,34 | 0,39 a 0,52 |
| Lentos hacia 90–100 % | 2,0 s | 96 | 384 | 3,89 | 4,68 | 2,79 | 4,94 | 9,84 | 4,00 | -0,87 a -0,73 | 0,96 a 1,24 |
| Todos los controles | 0,5 s | 96 | 384 | 4,75 | 4,81 | 5,18 | 5,45 | 5,38 | 5,97 | -0,13 a 0,00 | -0,64 a -0,23 |
| Todos los controles | 1,0 s | 96 | 384 | 5,24 | 5,21 | 6,94 | 7,32 | 8,07 | 6,27 | -0,04 a 0,09 | -2,03 a -1,35 |
| Todos los controles | 2,0 s | 96 | 384 | 5,81 | 5,52 | 10,48 | 10,84 | 13,90 | 6,65 | 0,22 a 0,35 | -5,06 a -4,25 |

### Relojes con admisiones idénticas

Se compara el error del T90 sobre las tomas confirmadas por el 142. Esto aísla la estimación temporal. Las tres variantes del 142 cambian sólo la trayectoria proyectada que entra al reloj y conservan los demás rasgos, incluidos los pesos como descriptores, y los mismos coeficientes. Las fechas sugeridas por el 130 se incluyen incluso si su propia regla se habría abstenido.

| Grupo | Estimador | Aciertos / válidas | Error absoluto medio | Sesgo | Errores ≥1 s |
|---|---|---:|---:|---:|---:|
| Todas | Propuesta 130 | 37 / 42 | 0,233 | 0,035 | 0 |
| Todas | Color observado | 28 / 42 | 0,374 | 0,274 | 1 |
| Todas | Red | 26 / 42 | 0,465 | 0,410 | 2 |
| Todas | Exponencial | 30 / 42 | 0,372 | 0,271 | 0 |
| Todas | Combinación y voto | 30 / 42 | 0,405 | 0,338 | 1 |
| Todas | 142 con proyección neuronal | 37 / 42 | 0,247 | -0,005 | 1 |
| Todas | 142 con proyección exponencial | 38 / 42 | 0,244 | -0,025 | 1 |
| Todas | 142 con promedio simple | 38 / 42 | 0,246 | -0,015 | 1 |
| Todas | 142 final | 38 / 42 | 0,246 | -0,013 | 1 |
| 6 a <8 s | Propuesta 130 | 37 / 42 | 0,233 | 0,035 | 0 |
| 6 a <8 s | Color observado | 28 / 42 | 0,374 | 0,274 | 1 |
| 6 a <8 s | Red | 26 / 42 | 0,465 | 0,410 | 2 |
| 6 a <8 s | Exponencial | 30 / 42 | 0,372 | 0,271 | 0 |
| 6 a <8 s | Combinación y voto | 30 / 42 | 0,405 | 0,338 | 1 |
| 6 a <8 s | 142 con proyección neuronal | 37 / 42 | 0,247 | -0,005 | 1 |
| 6 a <8 s | 142 con proyección exponencial | 38 / 42 | 0,244 | -0,025 | 1 |
| 6 a <8 s | 142 con promedio simple | 38 / 42 | 0,246 | -0,015 | 1 |
| 6 a <8 s | 142 final | 38 / 42 | 0,246 | -0,013 | 1 |

### Por qué no hubo cifra entre 6 y menos de 8 s

- 140 · El color estimado no sostiene el 90 % en las últimas tres ventanas
- 14 · Recuperación sin corroboración suficiente
- 76 · Las dos zonas de comprobación no corroboran el cambio
- 112 · Evidencia insuficiente frente a los controles
- 42 · Confirmación óptica

## Deriva de color

| Grupo | Plazo | Manos | Videos | Híbrido | Red | Exponencial | Final libre | Mantener | Red 134 | Frente a red | Frente a exponencial |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Todas las ventanas | 0,5 s | 48 | 192 | 4,82 | 4,79 | 5,61 | 6,01 | 6,32 | 5,46 | -0,04 a 0,10 | -1,03 a -0,52 |
| Todas las ventanas | 1,0 s | 48 | 192 | 5,09 | 5,02 | 7,14 | 7,73 | 9,21 | 5,72 | -0,01 a 0,14 | -2,49 a -1,57 |
| Todas las ventanas | 2,0 s | 48 | 192 | 5,36 | 5,25 | 10,10 | 11,06 | 15,20 | 5,91 | 0,02 a 0,22 | -5,22 a -4,21 |
| 5,75 s | 0,5 s | 48 | 192 | 3,61 | 3,58 | 3,65 | 4,34 | 4,22 | 3,74 | -0,04 a 0,09 | -0,12 a 0,03 |
| 5,75 s | 1,0 s | 48 | 192 | 3,51 | 3,42 | 3,66 | 4,56 | 5,02 | 3,62 | -0,02 a 0,19 | -0,31 a -0,01 |
| 5,75 s | 2,0 s | 48 | 192 | 3,45 | 3,38 | 3,81 | 4,85 | 6,35 | 3,55 | -0,07 a 0,21 | -0,67 a -0,10 |
| 5,75 s en lentos | 0,5 s | 16 | 32 | 2,42 | 2,52 | 2,33 | 3,69 | 4,37 | 2,47 | -0,22 a 0,02 | -0,05 a 0,24 |
| 5,75 s en lentos | 1,0 s | 16 | 32 | 2,91 | 3,20 | 2,53 | 4,17 | 6,47 | 3,16 | -0,52 a -0,07 | 0,07 a 0,72 |
| 5,75 s en lentos | 2,0 s | 16 | 32 | 4,09 | 4,76 | 2,87 | 4,82 | 9,78 | 4,20 | -0,95 a -0,41 | 0,63 a 1,85 |
| 5,75 s en controles | 0,5 s | 48 | 96 | 3,48 | 3,41 | 3,56 | 4,35 | 3,79 | 3,64 | -0,01 a 0,14 | -0,17 a 0,01 |
| 5,75 s en controles | 1,0 s | 48 | 96 | 3,35 | 3,13 | 3,70 | 4,58 | 4,18 | 3,45 | 0,10 a 0,36 | -0,54 a -0,17 |
| 5,75 s en controles | 2,0 s | 48 | 96 | 3,28 | 2,85 | 4,27 | 4,91 | 4,59 | 3,39 | 0,24 a 0,61 | -1,33 a -0,68 |
| Lentos previos al cruce | 0,5 s | 16 | 32 | 4,61 | 4,71 | 5,30 | 6,09 | 6,54 | 5,81 | -0,29 a 0,09 | -1,41 a 0,11 |
| Lentos previos al cruce | 1,0 s | 16 | 32 | 5,05 | 4,99 | 7,33 | 8,43 | 10,75 | 6,18 | -0,14 a 0,25 | -3,49 a -0,92 |
| Lentos previos al cruce | 2,0 s | 16 | 32 | 5,48 | 5,34 | 10,86 | 12,52 | 18,60 | 6,26 | -0,00 a 0,30 | -6,49 a -4,11 |
| Lentos hacia 90–100 % | 0,5 s | 16 | 32 | 2,83 | 3,02 | 2,62 | 2,89 | 4,21 | 3,19 | -0,32 a -0,06 | 0,07 a 0,35 |
| Lentos hacia 90–100 % | 1,0 s | 16 | 32 | 3,11 | 3,57 | 2,50 | 3,33 | 5,94 | 3,69 | -0,68 a -0,26 | 0,34 a 0,91 |
| Lentos hacia 90–100 % | 2,0 s | 16 | 32 | 3,84 | 4,59 | 2,60 | 4,97 | 9,85 | 4,17 | -0,96 a -0,54 | 0,81 a 1,68 |
| Todos los controles | 0,5 s | 48 | 96 | 4,79 | 4,75 | 5,59 | 5,92 | 6,08 | 5,48 | -0,03 a 0,11 | -1,04 a -0,53 |
| Todos los controles | 1,0 s | 48 | 96 | 5,07 | 4,93 | 7,23 | 7,64 | 8,75 | 5,70 | 0,07 a 0,22 | -2,58 a -1,69 |
| Todos los controles | 2,0 s | 48 | 96 | 5,30 | 4,94 | 10,46 | 10,93 | 14,23 | 5,81 | 0,24 a 0,48 | -5,63 a -4,63 |

### Relojes con admisiones idénticas

Se compara el error del T90 sobre las tomas confirmadas por el 142. Esto aísla la estimación temporal. Las tres variantes del 142 cambian sólo la trayectoria proyectada que entra al reloj y conservan los demás rasgos, incluidos los pesos como descriptores, y los mismos coeficientes. Las fechas sugeridas por el 130 se incluyen incluso si su propia regla se habría abstenido.

| Grupo | Estimador | Aciertos / válidas | Error absoluto medio | Sesgo | Errores ≥1 s |
|---|---|---:|---:|---:|---:|
| Todas | Propuesta 130 | 7 / 7 | 0,211 | -0,107 | 0 |
| Todas | Color observado | 4 / 7 | 0,439 | 0,368 | 0 |
| Todas | Red | 4 / 7 | 0,516 | 0,514 | 1 |
| Todas | Exponencial | 4 / 7 | 0,428 | 0,383 | 0 |
| Todas | Combinación y voto | 4 / 7 | 0,479 | 0,438 | 0 |
| Todas | 142 con proyección neuronal | 7 / 7 | 0,197 | -0,005 | 0 |
| Todas | 142 con proyección exponencial | 7 / 7 | 0,198 | -0,020 | 0 |
| Todas | 142 con promedio simple | 7 / 7 | 0,198 | -0,012 | 0 |
| Todas | 142 final | 7 / 7 | 0,198 | -0,011 | 0 |
| 6 a <8 s | Propuesta 130 | 1 / 1 | 0,374 | -0,374 | 0 |
| 6 a <8 s | Color observado | 0 / 1 | 0,725 | 0,725 | 0 |
| 6 a <8 s | Red | 0 / 1 | 0,860 | 0,860 | 0 |
| 6 a <8 s | Exponencial | 0 / 1 | 0,761 | 0,761 | 0 |
| 6 a <8 s | Combinación y voto | 0 / 1 | 0,795 | 0,795 | 0 |
| 6 a <8 s | 142 con proyección neuronal | 1 / 1 | 0,070 | -0,070 | 0 |
| 6 a <8 s | 142 con proyección exponencial | 1 / 1 | 0,075 | -0,075 | 0 |
| 6 a <8 s | 142 con promedio simple | 1 / 1 | 0,072 | -0,072 | 0 |
| 6 a <8 s | 142 final | 1 / 1 | 0,071 | -0,071 | 0 |

### Por qué no hubo cifra entre 6 y menos de 8 s

- 7 · Evidencia insuficiente frente a los controles
- 13 · El color estimado no sostiene el 90 % en las últimas tres ventanas
- 10 · Las dos zonas de comprobación no corroboran el cambio
- 1 · Confirmación óptica
- 1 · Recuperación sin corroboración suficiente

## Intercambio de color

Se usaron 244 parejas de 61 manos con recuperación simulada idéntica hasta el final de la ventana centrada en 5,75 s. Se pregunta en qué video se pronostica mayor recuperación un segundo más tarde. Cada empate cuenta como medio punto. Las intervenciones se aplican a perfiles ópticos. Permutar zonas conserva su color agregado y cambia su posición. La rama estática repite el primer perfil posretirada.

| Centro | Original | IC 95 % | Empates | Congelado | RGB cruzado | Referencias cruzadas | Zonas permutadas | Estático |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,75 s | 50,00 | 50,00 a 50,00 | 244 | 50,00 | 50,00 | 50,00 | 50,00 | 50,00 |
| 6,75 s | 67,01 | 61,68 a 72,75 | 93 | 50,00 | 32,58 | 67,83 | 63,73 | 50,00 |
| 7,75 s | 85,04 | 80,12 a 89,75 | 7 | 50,00 | 12,91 | 83,40 | 83,81 | 50,00 |
| 8,75 s | 93,65 | 89,96 a 97,13 | 1 | 50,00 | 6,76 | 93,24 | 92,01 | 50,00 |

Las cifras de orden se expresan como porcentajes. A los 8,75 s todos los cruces positivos ya ocurrieron. Comparar dos videos no mide la exactitud del T90 en una toma aislada. Los intervalos se calcularon con 10.000 remuestreos de manos.
