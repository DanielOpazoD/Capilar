# Capilar 83 · ¿Volvió el color o cambió la luz?

**No supera a 82B según el protocolo.** El híbrido obtuvo nueve lecturas válidas adicionales, todas rápidas. Ganó nueve aciertos y perdió cuatro. Aumentó el error medio y apareció un falso en una detención en la que 82B se había abstenido. La versión de la app se conserva.

[Abrir el laboratorio](Panel.html) · [Resultados por película](Comparacion.csv) · [Método](Metodo.md) · [Auditoría completa](auditoria/Pares.json) · [Reproducción](Reproducir.md)

## Resultados en 960 videos simulados

Se generaron 96 manos nuevas, cada una con dos recuperaciones de distinta duración. Cada recuperación se filmó con y sin rebote posterior. Un acierto exige un error absoluto inferior a 0,50 s desde el inicio de la retirada hasta el 90 % del color recuperado. Una emisión antes del cruce o sobre un control sin cruce cuenta como falsa. Los 14 videos sin perfil no se excluyen.

| Medida | 82B | 83 |
|---|---:|---:|
| Cifras válidas entre 384 videos con cruce | 98 (25,5 %) | 107 (27,9 %) |
| Aciertos entre cifras válidas | 85/98 (86,7 %) | 90/107 (84,1 %) |
| Aciertos sobre todos los videos positivos | 22,1 % | 23,4 % |
| Error absoluto medio | 0,251 s | 0,261 s |
| Pares acertados con y sin rebote | 36/192 | 38/192 |
| Falsos en controles | 1/576 | 1/576 |
| Emisiones prematuras | 0 | 0 |
| Falsos nuevos frente a 82B | — | 1 |

El falso del control óptico del brazo testigo desapareció y surgió otro en una detención sin efecto añadido del brazo de contraste ampliado. La cobertura aumentó 2,34 puntos porcentuales (intervalo del 95 % de 0,78 a 4,17). El rendimiento de aciertos sobre positivos aumentó 1,30 puntos (−0,78 a 3,39). La diferencia de error medio fue +0,010 s (−0,009 a +0,031). Se hicieron 10.000 remuestreos por mano y brazo. En las 98 lecturas compartidas el error pasó de 0,251 a 0,253 s.

| T90 simulado | Positivos | Aciertos 82B | Aciertos 83 | Cifras 83 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 118 | 45 | 49 | 55 |
| 3 a menos de 4 s | 74 | 22 | 22 | 26 |
| 4 a menos de 6 s | 64 | 10 | 12 | 15 |
| 6 a menos de 8 s | 64 | 6 | 5 | 9 |
| 8 a 9,5 s | 64 | 2 | 2 | 2 |

Desde seis segundos, el error pasó de 0,345 a 0,356 s. Los dos lectores acertaron ambas versiones de solo 2 de 64 recuperaciones.

## Qué enseñaron las cuatro mejoras

1. El estimador de color recuperado redujo de 11,62 a 8,92 niveles RGB el error medio en 662 comparaciones con la película sin déficit. Esta referencia del simulador incluye ruido y cambios de registro.
2. La separación del reflejo fue débil. En el pico de brillo el error diferencial solo pasó de 4,48 a 4,47 niveles y en la modulación cromática de 2,45 a 2,35. En el [desafío de trayectorias inéditas](Desafio.csv) el híbrido acertó 3 de 24 con cada condición de luz y no hubo falsos entre 72 controles.
3. La estimación de incertidumbre distingue dificultades. En las ventanas de menor incertidumbre el error del déficit fue 1,72 puntos porcentuales, frente a 9,80 en las de mayor incertidumbre. Cerca del umbral, entre 87,5 y 92,5 % recuperado, situó correctamente el lado del 90 % en solo 56,0 % de 4.988 ventanas correlacionadas. La combinación de las redes obtuvo el menor error cuadrático de clasificación de fase, pero la familia conjunta por sí sola no ganó al modelo simple. [Diagnóstico por familia](Optica.json).
4. El reloj de prefijos se abstuvo en todo el examen principal y el desafío, y también en los [576 perfiles de un generador independiente](externo/Resultados.json). Cero falsos con cero lecturas no constituye una mejora. La sensibilidad a la luz o al retraso de 1,25 s queda sin estimar.

## ¿Utilizó el futuro?

Alterar las ventanas futuras de 20 perfiles en siete puntos no produjo diferencias en las salidas anteriores. En una prueba adicional con 24 MP4, el cambio máximo de fecha al alterar solo el perfil fue 0,000000045 s, compatible con redondeo. Dos salidas internas rebasaron por poco la tolerancia de una millonésima. Al congelar los cuadros posteriores a 4,875 s para el seguimiento se perdieron dos perfiles. Al invertir sus colores se perdieron ocho. Los perfiles anteriores que sobrevivieron no cambiaron. La disponibilidad del seguimiento depende del futuro. El método completo sigue siendo retrospectivo. [Diseño](Futuro.md) y [resultados](Futuro.json).

## Réplica en 96 manos distintas con T90 de 6 a 9,5 s

Los dos lectores obtuvieron 18 cifras válidas de 192 videos positivos y 12 aciertos. El error medio aumentó de 0,379 a 0,404 s. Ambos emitieron en los mismos dos controles de 384. El 83 acertó solo 2 de 96 sin rebote frente a 10 de 96 con rebote. Solo un par tuvo acierto en ambas versiones. [Ver las 576 lecturas](Lentos.csv).

Se releyeron individualmente 170 videos con todas las emisiones y una muestra de abstenciones. No cambió ninguna decisión de admisión. La máxima diferencia de tiempo fue 0,04685 s y una película superó un cuadro a 30 fps. Los datos publicados son por lotes. La primera rutina de resumen de réplica esperaba los nombres de los brazos del examen. Se corrigió únicamente el remuestreo, agrupando por las dos cámaras de la réplica sin cambiar las lecturas congeladas.

Se entrenaron doce redes con seis GPU NVIDIA L4, 57.600 pasos y 4.608.000 presentaciones, incluidas repeticiones. Coste técnico estimado de esta ronda de USD 0,30 a 0,60 según la inclusión de esperas. La ejecución terminó con limpieza verificada. No es una factura ni acredita el saldo de créditos. Uso exclusivo de investigación.
