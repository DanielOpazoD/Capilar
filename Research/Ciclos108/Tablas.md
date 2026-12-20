# Tablas de rendimiento · Capilar 108–112

Todas las mediciones son simuladas. Se exigen menos de 0,50 s de error. La precisión usa las cifras válidas como denominador. El rendimiento útil usa todas las recuperaciones, incluidas las abstenciones. Los errores se expresan en segundos. Un falso es un anuncio en un control o antes del cruce verdadero.

## Ensayos sucesivos

Cada pareja de filas usa las mismas manos. Cada lote tiene manos diferentes. La confirmación 113 contrasta la elección cerrada con la referencia 85.

| Lector | Cifras/cruces | Cobertura | Aciertos/cifras | Precisión | Rendimiento útil | Error absoluto medio | Falsos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 109 · inicio · 85 | 54/192 | 28,1 % | 45/54 | 83,3 % | 23,4 % | 0,263 | 1 |
| 109 · final · 109 | 54/192 | 28,1 % | 45/54 | 83,3 % | 23,4 % | 0,263 | 1 |
| 110 · inicio · 85 | 61/192 | 31,8 % | 52/61 | 85,2 % | 27,1 % | 0,274 | 3 |
| 110 · final · 110 | 62/192 | 32,3 % | 53/62 | 85,5 % | 27,6 % | 0,248 | 3 |
| 111 · inicio · 110 | 48/192 | 25,0 % | 43/48 | 89,6 % | 22,4 % | 0,234 | 0 |
| 111 · final · 111 | 48/192 | 25,0 % | 43/48 | 89,6 % | 22,4 % | 0,232 | 0 |
| 113 · inicio · 85 | 120/384 | 31,3 % | 103/120 | 85,8 % | 26,8 % | 0,266 | 1 |
| 113 · final · 110 | 122/384 | 31,8 % | 108/122 | 88,5 % | 28,1 % | 0,261 | 1 |

## Por duración en la confirmación

Los falsos de controles sin fecha se cuentan en el total. No se asignan a bandas de T90.

| Lector | Cifras/cruces | Cobertura | Aciertos/cifras | Precisión | Rendimiento útil | Error absoluto medio | Falsos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| <3 s · 85 | 75/126 | 59,5 % | 69/75 | 92,0 % | 54,8 % | 0,210 | 0 |
| <3 s · elegido | 75/126 | 59,5 % | 70/75 | 93,3 % | 55,6 % | 0,206 | 0 |
| 3 a <4 s · 85 | 18/66 | 27,3 % | 15/18 | 83,3 % | 22,7 % | 0,306 | 0 |
| 3 a <4 s · elegido | 18/66 | 27,3 % | 18/18 | 100,0 % | 27,3 % | 0,295 | 0 |
| 4 a <6 s · 85 | 12/64 | 18,8 % | 8/12 | 66,7 % | 12,5 % | 0,378 | 0 |
| 4 a <6 s · elegido | 12/64 | 18,8 % | 7/12 | 58,3 % | 10,9 % | 0,469 | 0 |
| 6 a <8 s · 85 | 11/64 | 17,2 % | 9/11 | 81,8 % | 14,1 % | 0,402 | 0 |
| 6 a <8 s · elegido | 13/64 | 20,3 % | 10/13 | 76,9 % | 15,6 % | 0,310 | 0 |
| 8 a 10 s · 85 | 4/64 | 6,3 % | 2/4 | 50,0 % | 3,1 % | 0,411 | 0 |
| 8 a 10 s · elegido | 4/64 | 6,3 % | 3/4 | 75,0 % | 4,7 % | 0,357 | 0 |

## Diferencias frente a 85 en confirmación

Intervalos descriptivos del 95 % por remuestreo de 96 manos con 10.000 repeticiones. Las diferencias de cobertura, precisión y rendimiento están en puntos porcentuales.

| Comparación | Cambio | Límite inferior | Límite superior |
| --- | ---: | ---: | ---: |
| Total · Cobertura | 0,52 | 0,00 | 1,30 |
| Total · Precisión | 2,69 | -3,03 | 8,58 |
| Total · Rendimiento útil | 1,30 | -0,52 | 3,12 |
| Total · Error medio (s) | -0,005 | -0,028 | 0,019 |
| Desde 6 s · Cobertura | 1,56 | 0,00 | 3,91 |
| Desde 6 s · Precisión | 3,14 | -12,59 | 22,38 |
| Desde 6 s · Rendimiento útil | 1,56 | 0,00 | 3,91 |
| Desde 6 s · Error medio (s) | -0,084 | -0,136 | -0,012 |

## Pruebas de iluminación y movimiento

| Condición · 85 → elegido | Cifras | Aciertos | Error | Falsos | Falsos nuevos |
| --- | ---: | ---: | ---: | ---: | ---: |
| limpio | 30 → 30 | 27 → 27 | 0,261 → 0,232 | 0 → 0 | 0 |
| luz | 8 → 8 | 8 → 8 | 0,149 → 0,150 | 0 → 0 | 0 |
| movimiento | 32 → 32 | 27 → 27 | 0,282 → 0,293 | 2 → 2 | 0 |
| ambos | 9 → 9 | 8 → 9 | 0,172 → 0,165 | 1 → 1 | 0 |
| original | 5 → 5 | 5 → 5 | 0,214 → 0,230 | 0 → 0 | 0 |
| deriva | 10 → 10 | 8 → 9 | 0,316 → 0,199 | 1 → 1 | 0 |

## Comparación posterior al cierre

Se muestran las propuestas originales incluso cuando se bloquearon. Las filas sin veto conservan los cortes históricos y el lector anterior efectivo. No se elige otro ganador con estos resultados.

| Examen y lector | Cifras | Aciertos | Error | Falsos | Nuevos frente a 85 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 113 · 85 | 120 | 103 | 0,266 | 1 | 0 |
| 113 · 109 | 120 | 103 | 0,266 | 1 | 0 |
| 113 · 109 sin veto | 122 | 105 | 0,265 | 1 | 0 |
| 113 · 110 | 122 | 108 | 0,261 | 1 | 0 |
| 113 · 110 sin veto | 122 | 108 | 0,261 | 1 | 0 |
| 113 · 111 | 123 | 109 | 0,258 | 1 | 0 |
| 113 · 111 sin veto | 123 | 109 | 0,258 | 1 | 0 |
| estres · 85 | 79 | 70 | 0,248 | 3 | 0 |
| estres · 109 | 79 | 70 | 0,248 | 3 | 0 |
| estres · 109 sin veto | 80 | 71 | 0,250 | 3 | 0 |
| estres · 110 | 79 | 71 | 0,241 | 3 | 0 |
| estres · 110 sin veto | 79 | 71 | 0,241 | 3 | 0 |
| estres · 111 | 85 | 77 | 0,239 | 3 | 0 |
| estres · 111 sin veto | 85 | 77 | 0,239 | 3 | 0 |
| deriva · 85 | 15 | 13 | 0,282 | 1 | 0 |
| deriva · 109 | 15 | 13 | 0,282 | 1 | 0 |
| deriva · 109 sin veto | 15 | 13 | 0,282 | 1 | 0 |
| deriva · 110 | 15 | 14 | 0,209 | 1 | 0 |
| deriva · 110 sin veto | 15 | 14 | 0,209 | 1 | 0 |
| deriva · 111 | 15 | 14 | 0,212 | 1 | 0 |
| deriva · 111 sin veto | 15 | 14 | 0,212 | 1 | 0 |

## Qué aprendieron las familias de redes

En los perfiles de confirmación se comparan tres réplicas por arquitectura. La fecha directa incluye incluso casos en que el lector se abstendría. Un voto interno mayor de 0,5 en un control no implica que se haya anunciado una cifra. El error de color y el de gradiente espacial se expresan en niveles de 0 a 255. El gradiente resume el contraste frente a la media del pulpejo.

| Modelo | Color | Gradiente | Fecha | Desde 6 s | Brier final | Votos en controles |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 109 · Halo | 1,772 | 0,630 | 0,720 | 0,826 | 0,130 | 104 |
| 109 · Falange | 1,682 | 0,539 | 0,793 | 0,900 | 0,134 | 94 |
| 109 · Mixta | 1,714 | 0,640 | 0,719 | 0,837 | 0,126 | 72 |
| 109 · Mixta con residuo | 1,685 | 0,569 | 0,748 | 0,801 | 0,128 | 79 |
| 109 · Conjunto | 1,659 | 0,530 | 0,695 | 0,757 | 0,124 | 83 |
| 110 · Sin vecinos | 1,720 | 0,472 | 0,785 | 0,845 | 0,122 | 51 |
| 110 · Completo | 1,678 | 0,462 | 0,762 | 0,851 | 0,118 | 54 |
| 110 · Permutado | 1,662 | 0,457 | 0,786 | 0,882 | 0,122 | 54 |
| 110 · Anatómico | 1,678 | 0,464 | 0,774 | 0,828 | 0,122 | 51 |
| 110 · Conjunto | 1,672 | 0,454 | 0,755 | 0,830 | 0,119 | 47 |
| 111 · Base | 1,676 | 0,613 | 0,760 | 0,851 | 0,124 | 78 |
| 111 · Residuo | 1,678 | 0,556 | 0,787 | 0,908 | 0,130 | 77 |
| 111 · Atenuación | 1,750 | 0,630 | 0,787 | 0,810 | 0,124 | 60 |
| 111 · Ambos | 1,719 | 0,581 | 0,785 | 0,879 | 0,119 | 66 |
| 111 · Conjunto | 1,648 | 0,530 | 0,742 | 0,811 | 0,119 | 68 |

## Sensibilidad al recorte del rojo

Se usaron 382 recuperaciones y 572 controles históricos con perfil, manteniendo fijo el seguimiento. El error absoluto medio y los votos se refieren a la red antes de aplicar la política. En la rama sin techo son posibles valores superiores a 255.

| Modelo y ganancia | Error original | Sin techo | Con techo | Votos sin techo en controles | Votos con techo en controles |
| --- | ---: | ---: | ---: | ---: | ---: |
| 109 · R × 1,10 | 0,890 | 0,873 | 0,920 | 72 | 70 |
| 109 · R × 1,25 | 0,890 | 0,865 | 1,017 | 90 | 84 |
| 109 · R × 1,50 | 0,890 | 0,893 | 1,281 | 114 | 95 |
| 109 · RGB × 1,10 | 0,890 | 0,882 | 0,933 | 78 | 78 |
| 109 · RGB × 1,25 | 0,890 | 0,888 | 0,994 | 90 | 81 |
| 109 · RGB × 1,50 | 0,890 | 0,909 | 1,276 | 107 | 95 |
| 110 · R × 1,10 | 0,964 | 0,934 | 0,977 | 55 | 49 |
| 110 · R × 1,25 | 0,964 | 0,907 | 1,044 | 66 | 58 |
| 110 · R × 1,50 | 0,964 | 0,907 | 1,286 | 96 | 92 |
| 110 · RGB × 1,10 | 0,964 | 0,952 | 1,004 | 56 | 52 |
| 110 · RGB × 1,25 | 0,964 | 0,958 | 1,078 | 67 | 56 |
| 110 · RGB × 1,50 | 0,964 | 0,972 | 1,363 | 88 | 83 |
| 111 · R × 1,10 | 0,921 | 0,895 | 0,933 | 67 | 65 |
| 111 · R × 1,25 | 0,921 | 0,876 | 0,994 | 80 | 67 |
| 111 · R × 1,50 | 0,921 | 0,900 | 1,188 | 101 | 82 |
| 111 · RGB × 1,10 | 0,921 | 0,894 | 0,940 | 65 | 61 |
| 111 · RGB × 1,25 | 0,921 | 0,876 | 0,982 | 74 | 63 |
| 111 · RGB × 1,50 | 0,921 | 0,885 | 1,197 | 91 | 80 |
