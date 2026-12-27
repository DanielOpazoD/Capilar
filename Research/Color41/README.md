# Capilar 41 · El color final del pulpejo

**Resultado experimental del 16 de diciembre de 2026.** En 528 videos sintéticos de 208 manos nuevas, estimar el color recuperado redujo en un 34,1 % el error óptico frente a la mediana de las cinco últimas muestras comparables. La mejora en segundos se concentró en los rellenos de 10 a 18 s. La cobertura sigue siendo baja y el rendimiento global queda por confirmar. La aplicación distribuida de Mac y iPhone permanece en su versión anterior.

## Qué se midió

El T90 parte del primer movimiento de retirada del dedo que comprime y termina cuando el mismo pulpejo recupera el 90 % de su cambio de color. La retirada puede ocurrir antes de que el tejido aparezca en la imagen. Se guardan por separado la retirada, el instante estimado del cruce y el instante posterior en que se autoriza la cifra. Una confirmación queda fija aunque el video continúe. Se conserva el límite de 40 s.

El color final es el valor estimado del índice ln(verde/rojo) que mostraría el centro del contacto con la luz y la cámara de esa visita si ya hubiese desaparecido el blanqueamiento. El índice depende de la imagen. No mide flujo sanguíneo ni describe por sí solo el estado clínico de una persona.

Se generaron grabaciones gemelas con la misma geometría, movimiento, iluminación y ruido, una con blanqueamiento y otra sin él. Se registró la trayectoria en la primera toma y se reutilizaron las mismas coordenadas para obtener la referencia en la segunda. El lector solo ve el prefijo de la primera. La comparación hereda errores de registro y compresión. Los gemelos no prueban por sí solos que siempre se haya elegido el dedo correcto.

## Prueba principal

Se incluyeron 144 videos con T90 de 10 a 18 s. Se midió el error absoluto de la primera cifra disponible en los cortes de 1, 3 y 4,5 s después del T90 verdadero. Cada video cuenta una vez. El acierto exige un error **estrictamente menor de 0,50 s**. El promedio de error entre cifras puede cambiar si cambia la selección de videos.

| Motor | Cifras de 144 | Cobertura | Aciertos | Error ≥ 1 s | Error medio absoluto |
|---|---:|---:|---:|---:|---:|
| 40C | 23 | 16,0 % | 4 | 17 | 1,470 s |
| 41S | 22 | 15,3 % | 6 | 12 | 1,164 s |
| 41C | 22 | 15,3 % | 6 | 11 | 1,126 s |

En los **22 videos comunes** a 40C y 41C, el promedio pasó de 1,480 a 1,126 s. La diferencia de −0,354 s tuvo un intervalo descriptivo del 95 % de −0,632 a −0,114 s, con 5.000 remuestreos de manos. El cambio en aciertos sobre los 144 fue de +1,39 puntos porcentuales, con intervalo de −2,08 a +4,86. Son análisis exploratorios con varias comparaciones. 41C se destacó tras conocer este examen y necesita una réplica independiente.

| Margen adicional tras el T90 | 40C · cifras / aciertos | 41C · cifras / aciertos | Error medio 40C | Error medio 41C |
|---|---:|---:|---:|---:|
| 1 s | 2 / 0 | 2 / 0 | 2,05 s | 1,87 s |
| 3 s | 12 / 2 | 12 / 3 | 1,62 s | 1,20 s |
| 4,5 s | 23 / 4 | 22 / 6 | 1,47 s | 1,13 s |

Cada margen incluye los mismos 144 archivos. Al cambiar el origen al T99, solo 257 de los 432 cortes y 93 videos entraron en los 40 s. En esos 93, 40C emitió 25 cifras, 7 aciertos y 1,024 s de error medio. 41C emitió 24, acertó 7 y tuvo un error medio de 0,909 s. La composición cambia al censurar las tomas largas.

En el margen de 4,5 s tras el T90, 41C emitió 11 cifras y obtuvo 2 aciertos en 66 videos con guante. Sin guante fueron 11 y 4 en 78. Todos tenían varios dedos. De 66 con cambio simultáneo en el vecino obtuvo 8 cifras y un acierto. De 47 con reflejos intensos obtuvo 2 cifras y ningún acierto. Las categorías se solapan. De los 48 rellenos con cinética algebraica ajena a la formación obtuvo 11 cifras y un acierto, con error medio de 1,52 s.

## Comparación del video completo

Se contaron por separado 280 casos con recuperación, 184 controles sin blanqueamiento y 64 incompletos. Un cierre antes del T90 es falso aunque la cifra se parezca al tiempo real. Una cifra válida solo significa que el cruce simulado ya ocurrió cuando se emitió.

| Motor | Válidas de 280 | Aciertos | Error ≥ 1 s | Error medio absoluto | Cierres falsos en 528 |
|---|---:|---:|---:|---:|---:|
| 40C | 61 | 19 | 30 | 1,025 s | 1 |
| 41 inicial | 68 | 23 | 27 | 0,951 s | 3 |
| 41S | 64 | 20 | 28 | 1,016 s | 1 |
| 41C | 59 | 21 | 23 | 0,944 s | 1 |

- **41 inicial** añadió dos cierres anticipados, por 1,09 y 0,40 s. Queda descartado. Sus tablas brutas por corte en [resultado.json](datos/resultado.json) incluyen las emisiones visibles aunque fueran prematuras. La tabla anterior las excluye de las válidas.
- **41S** exige confirmación adicional para rescates. Ganó cinco videos frente a 40C y perdió dos. Ninguno de los cinco nuevos alcanzó el objetivo de medio segundo. El aumento neto en aciertos se explica por cambios del reloj en los videos comunes.
- **41C** restringe la autorización a propuestas ya admitidas por 40C. Puede retrasarlas o vetarlas. Por construcción no añade cierres en otros videos ni los adelanta. Fue la variante más precisa de esta ronda. Se conserva para investigación junto con el comparador 40C.

En las 59 mediciones comunes, el error global medio fue de 1,046 s con 40C y 0,944 s con 41C. La diferencia de −0,101 s tiene un intervalo del 95 % de −0,257 a +0,049 s. Los datos son compatibles con ausencia de mejora global.

| T90 real o tipo | Válidas 40C | Válidas 41C | Aciertos 40C → 41C | Error medio 40C → 41C |
|---|---:|---:|---:|---:|
| Hasta 10 s | 22/72 | 22/72 | 11 → 12 | 0,54 → 0,72 s |
| 10 a 18 s | 37/144 | 35/144 | 8 → 9 | 1,27 → 1,09 s |
| 18 a 26 s | 1/40 | 1/40 | 0 → 0 | 2,34 → 0,89 s |
| Pausa y reanudación | 1/24 | 1/24 | 0 → 0 | 1,15 → 0,94 s |

La caída de rendimiento en tiempos cortos y las dos filas con un solo caso medido impiden extrapolar la mejora. Durante 8.976 visitas regulares 41C asignó un estado distinto de indeterminado al 34,6 %. En 2.531 visitas posteriores al cruce real que aún no tenían cifra, los motivos más frecuentes fueron estado indeterminado (1.179), falta de continuidad anatómica (1.052) e incertidumbre del cruce (221). Son visitas repetidas y motivos registrados por el programa.

## Qué sabemos sobre el color y las bandas

La prueba óptica se diseñó para los 144 rellenos de 10 a 18 s y los 40 de 18 a 26 s. Se usó la última visita ordinaria disponible antes de cada corte. Alguna puede preceder al T90 y dos cortes pueden repetir visita. Se obtuvieron **379 de 552** comparaciones completas en **146 de 184** manos.

| Estimación del índice | Error absoluto medio en ln(G/R) |
|---|---:|
| Ajuste con asíntota libre | 0,04471 |
| Referencias de falange y fondo | 0,02665 |
| Mediana de cinco muestras recientes | 0,01345 |
| Mediana de las dos últimas muestras | 0,01254 |
| Red conjunta | **0,00886** |

La diferencia frente a cinco muestras fue de −0,00459, con intervalo del 95 % de −0,00584 a −0,00330 por mano. El color medido con la rama espacial sola fue insuficiente. Al confirmar 41C, 36 cierres tenían un gemelo comparable. En estos, la media pasó de 0,00853 a 0,00607 y la banda incluyó la referencia en 34.

Las bandas de nivel nominal 90 % se calibraron con el máximo por mano del error absoluto dividido por la escala prevista. Para el color se usaron 106 manos. En el examen, la banda incluyó todas las visitas ópticas comparables de 137/146 manos y 369/379 visitas por separado. Para el tiempo de 41C se usaron solo 28 manos de calibración. La banda incluyó 58/59 cifras válidas y todas las cifras de 44/45 manos. Su semianchura mediana fue de **2,99 s**. Es excesiva para certificar una precisión de medio segundo. Se excluyen de la calibración temporal los cierres falsos y los casos sin cifra. Las bandas son descriptivas y carecen de garantía clínica.

## El cierre falso que sobrevivió

No hubo cifras en los 184 controles ni cierres previos al T90 con 41C o 41S. Persistió el mismo cierre falso de 40C en uno de los 64 casos incompletos. Reaparece en nueve cortes de ese único video. En la mano 1330019 la recuperación se estancó en 86,63 %. En el segundo 23 la red estimó 95,36 % y el modelo de fase anterior 91,50 %. El color previo superó la comprobación de compatibilidad y el reloj entregó 9,84 s aunque la escena nunca alcanzó el T90. El error del índice óptico de 0,00654 cabía dentro de la banda de ±0,02387. La compatibilidad del color con su referencia sigue sin demostrar que el cruce ocurrió.

En [48 repeticiones de esa escena](datos/causa.json) se alternaron brillo inicial, reflejo móvil, cambios de ganancia y movimiento con tres realizaciones del ruido. Se reprodujo el archivo original por su huella SHA-256. Hubo 12 cierres falsos. Con los cuatro componentes apagados hubo 2 de 3. El reflejo móvil por sí solo no explica el fallo. Esta exploración posterior al examen se limita a una mano y no se usó para retocar la regla.

Los 24 pares con pausa compartieron 12.217 cuadros idénticos hasta la reanudación de una de las ramas. En 180 visitas comunes, 41S tomó decisiones idénticas sin anticipar una cifra. Solo reconoció el estancamiento en 5 pares durante esa parte común. El falso cierre compartido ocurrió después de la separación. Las 71 cifras iniciales, las 65 de 41S y las 60 de 41C se reabrieron desde sus MP4. En todas se reprodujo la cifra del lote y la lectura individual completa quedó idéntica al recortar o reemplazar la cola por blanco. La estabilidad también puede conservar un error.

## Cómo está construido

1. El registro anatómico heredado vuelve a localizar la retirada, el contacto y las 87 regiones de color en cada prefijo. La continuidad depende de geometría y tiempo. El color anterior al contacto solo puede vetar. No fija la asíntota.
2. Tres redes temporales de 44 épocas reciben representaciones ópticas de 88 instantes. Una rama aislada del contacto predice el color a partir de falange y fondo. La conjunta estima el déficit, la brecha de color, su escala de incertidumbre y el lugar del cruce. La formación utilizó 3.291 secuencias de 1.556 manos históricas, con 1.002 objetivos ópticos emparejados además de controles.
3. El reloj combina estimadores previos y actuales. Un ajuste de siete formas y una mezcla de dos velocidades aporta información auxiliar. La corrección se ajustó con regresión robusta regularizada y cinco particiones por mano sobre 704 videos de desarrollo. El conjunto de calibración de 368 mostró un cierre 1,51 s prematuro del primer candidato y motivó las [salvaguardas](Salvaguarda.md). Por ello cuenta como material de desarrollo de estas variantes.
4. El [plan](Plan.md) y las decisiones se registraron antes de calificar el examen de 528 MP4. Se mantuvieron sin tocar la reserva 2.1.5 y el video personal. Gemini Neon aportó dos revisiones técnicas con esfuerzo máximo, una de diseño y otra de resultados agregados. No se compartieron grabaciones.

## Uso local y trazabilidad

En el espacio de laboratorio se puede abrir [Capilar41C.command](Capilar41C.command) o [Capilar41S.command](Capilar41S.command). Admiten un video local como primer argumento. El lector JSON admite `analizarS41.py --modo 41C archivo.mov` con el entorno cargado. El informe HTML funciona localmente sin red. El CSV incluye una fila por archivo, las abstenciones y una marca separada para los cierres falsos.

Desde esta carpeta y con los pesos y bancos históricos locales de las rondas anteriores disponibles, se pueden ejecutar los siguientes comandos.

```sh
./verificar.sh
. ./entorno.sh
"$p" informe41.py
"$p" exportar41.py
./interfaz.sh
```

[reproducir.sh](reproducir.sh) describe la formación y evaluación completa. Una copia limpia del repositorio no incluye los MP4 ni los pesos que viven bajo `build/`. Los sellos comprueban los pesos exactos. Reentrenar en otro dispositivo puede producir un modelo distinto y exige identificar la nueva ejecución. Las cifras y los parámetros de esta ronda están en [datos](datos/), incluidos los resultados de [41S](datos/resultadoS.json) y [41C](datos/resultadoC.json).

**Prioridad de 42.** Probar manos nuevas con pausas de distinta duración a ambos lados del 90 %. Comprobar si una meseta parcial arrastra la estimación del color final, separar el riesgo de no cruzar del error de tiempo y exigir que las mediciones recuperadas aporten aciertos reales. Conservar 40C como referencia y 41C como candidato experimental.
