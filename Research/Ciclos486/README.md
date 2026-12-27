# Capilar 486–490 · La corrección del T90 alrededor de 8 segundos

[Explorar los resultados](Capilar490.html) · [Comparación por video](Comparacion490.csv) · [Decisiones de la revisión](Revision490.csv) · [Reproducir las pruebas](Reproducir.md)

**Decisión experimental.** Mantener 478R como referencia del laboratorio. Conservar 489T para la siguiente comparación a cobertura fija. En las 27 cifras evaluables, 489T redujo el error medio de 0,427 a 0,349 s y aumentó de 18 a 21 los aciertos a menos de medio segundo. Los mismos tres aciertos se obtuvieron con una regla que simplemente acerca las cifras a 7,75 s. El beneficio específico de analizar la imagen sigue en estudio.

El lector completo 490 ganó tres respuestas y tres resultados útiles en la banda frente a 478R. También añadió tres errores al elegir entre una cifra y la categoría ≥8 s, y perdió dos resultados útiles fuera de la banda. Se rechaza su promoción conforme al [protocolo fijado antes del examen](Decision490.md). No se ha modificado la app del iPhone. Las pruebas son retrospectivas, completamente simuladas y sin validación clínica.

## Qué significa medir bien

El tiempo cero corresponde al comienzo de la retirada del operador. La referencia es el primer cruce del 90 % de recuperación programada en el tejido comprimido. El reloj puede usar imágenes hasta 9,9 s después de la retirada estimada para confirmar lo que pasó antes. Cuando el T90 real es inferior a 8 s, una cifra útil exige un error absoluto menor de 0,5 s. Desde 8 s cuenta como útil avisar «≥8 s». La categoría no recibe un valor numérico.

La banda incluye ambos extremos, 7,5 y 8,5 s. Hay 216 recuperaciones de 72 manos, 108 a cada lado del corte. Una mano aporta una versión RGB conservada y dos con compresión. Se distinguen la proporción con alguna respuesta, la proporción con respuesta útil y el error medio de las cifras evaluables. Este último se calcula solo si se emitió una cifra en una recuperación que realmente cruzó antes de 8 s y se esperó hasta después del cruce.

## Comparación principal en las mismas 96 manos de evaluación

Las 16 manos de desarrollo se excluyeron. Las otras 96 se repartieron en tres series separadas de 32. Se fijaron las decisiones principales antes de consultar la primera serie. Los 864 archivos incluyen 288 recuperaciones, 288 detenciones al 89 o 89,5 % y 288 escenas sin blanqueamiento. La fila de falsos positivos abarca los 576 controles del banco. Las demás filas corresponden a las 216 recuperaciones de la banda.

| Indicador | 478R | 484R | 486 | 489T | 490 |
|---|---:|---:|---:|---:|---:|
| Con resultado | 63 | 55 | 63 | 63 | 66 |
| Cobertura de respuesta | 29,2 % | 25,5 % | 29,2 % | 29,2 % | 30,6 % |
| Cifras evaluables antes de 8 s | 27 | 26 | 27 | 27 | 26 |
| Aciertos de cifra entre 108 | 18 | 19 | 19 | **21** | 20 |
| Error absoluto medio de las cifras | 0,427 s | 0,327 s | 0,347 s | **0,349 s** | 0,353 s |
| Prolongados correctos entre 108 | 8 | 7 | 8 | 8 | 9 |
| Resultados útiles entre 216 | 26 | 26 | 27 | **29** | 29 |
| Cobertura útil | 12,0 % | 12,0 % | 12,5 % | **13,4 %** | 13,4 % |
| Manos con al menos una lectura útil entre 72 | 20 | 21 | 22 | 23 | 23 |
| Lado equivocado | 28 | 22 | 28 | 28 | 31 |
| Abstenciones | 153 | 161 | 153 | 153 | 150 |
| Falsos positivos entre 576 controles | 9 | 7 | 9 | 9 | 8 |

Los nueve falsos positivos de 478R se produjeron en nueve manos diferentes, todos con detención y compresión. Cinco ocurrieron con CRF 18 y cuatro con CRF 28. Ninguno ocurrió con RGB conservado ni en escenas sin blanqueamiento. Ninguno de los cinco lectores emitió antes del cruce programado. 486 y 489T mantienen exactamente los falsos positivos de 478R. El lector 490 elimina uno sin añadir otros frente a 478R. Frente a 484R hay dos falsos positivos adicionales, tanto en 489T como en 490. La condición de seguridad frente a todos los lectores anteriores queda incumplida.

### Prueba de la corrección temporal

[Plan previo](Plan486.md) · [Resultados y remuestreo](Resultados490.json) · [Control de concentración](Especificidad490.json)

| Serie | Cifras comunes | Error de 478R | Error de 486 | Error de 489T | Aciertos de 478R / 486 / 489T |
|---|---:|---:|---:|---:|---:|
| Examen | 9 | 0,520 s | 0,401 s | 0,413 s | 5 / 6 / 6 |
| Réplica | 7 | 0,223 s | 0,137 s | 0,144 s | 7 / 7 / 7 |
| Confirmación | 11 | 0,481 s | 0,436 s | 0,427 s | 6 / 6 / 8 |

**486 cumple la hipótesis agregada.** Mejora 15 cifras, empeora cuatro y conserva ocho. El saldo es un acierto adicional. Con 10.000 remuestreos de manos completas dentro de cada serie, el intervalo percentil del 95 % para el cambio de error medio es de −0,143 a −0,004 s. El intervalo del cambio en aciertos va de −2 a +5 archivos.

**489T mejora 18 cifras, empeora cinco y conserva cuatro.** El cambio medio es de −0,078 s, alrededor de un 18 % de reducción. El intervalo del cambio de error es de −0,135 a −0,012 s y el del cambio en resultados útiles va de 0 a +7 videos. Hay evidencia más consistente de reducción del error que de aumento de la cobertura útil. Las tres ganancias provienen de manos diferentes con RGB conservado. Los aciertos útiles con las dos compresiones permanecieron en 9/72 y 1/72.

**El diseño favorece las cifras centradas.** El control acerca hasta 0,30 s a 7,75 s cada cifra de 478R de al menos 6,5 s, sin consultar más imágenes. Obtuvo los mismos 21 aciertos y un error de 0,221 s en la banda. Fuera de ella, el error sobre 24 cifras pasó de 0,674 s a 0,757 s con el control y a 0,684 s con 489T. Las tres variantes conservaron 17/72 resultados útiles fuera de la banda. Incluso en el banco combinado el control obtuvo 0,473 s frente a 0,506 s de 489T en las 51 cifras. Esta distribución de tiempos impide atribuir por sí sola la mejora a un mejor reconocimiento visual.

## Aportes de cada ciclo

1. **486** repite la corrección propuesta al cerrar 484, conservando por construcción las decisiones, el lado y el momento de emisión de 478R.
2. **487** sigue un conjunto fijo de celdas y elimina sucesivamente cuatro sectores para detectar cruces frágiles. En la auditoría histórica el veto identificó cuatro falsos positivos a costa de cuatro resultados útiles. [Estabilidad regional](Estabilidad487.md).
3. **488** compensa la luz con 49 zonas del pulpejo y referencias próximas sobre la misma falange. En 142 recuperaciones históricas comparables, el error de la fracción de contraste bajó de 4,01 a 3,63 puntos porcentuales frente al 482. Ese error se mide en color. [Análisis óptico](Luz488.md).
4. **489** aprende una distribución temporal con 76 intervalos de 0,125 s, además de estimar cruce, detención y posición respecto de los 8 s. Las cuatro familias comparan nivel, cambio temporal, entrenamiento con pares y alteración temporal coherente. En las tres series el conjunto alcanzó un área bajo la curva ROC de 0,950 para detectar recuperación y de 0,621 para distinguir los lados de 8 s en la banda. La red ordenó la recuperación por encima de su detención emparejada en 206 de 216 comparaciones. El lector real solo recibe uno de los videos. Sus puntuaciones no son probabilidades clínicas calibradas.
5. **490** combina las señales y permite admitir o retirar lecturas. Frente a 489T, abrió cuatro lecturas en la banda. Solo una fue correcta. Retiró una cifra acertada en la banda, otras dos fuera de ella y un falso positivo. Desactivar el veto recupera las tres cifras útiles pero devuelve el falso positivo. [Reglas y pruebas de componentes](politica490.py).

### Revisión secundaria 490R

[Decisión tomada tras el examen](DecisionRevision490.md) · [Evaluación secundaria](Revision490.json)

La revisión mantuvo las emisiones de 478R y permitió correcciones de hasta 0,60 s con apoyo de dos estimadores. Las únicas series reservadas para esta revisión fueron réplica y confirmación. En las 18 cifras de banda de esas 64 manos, 478R obtuvo 0,381 s y 13 aciertos, 486 obtuvo 0,320 s y 13, 489T obtuvo 0,317 s y 15, y 490R obtuvo 0,322 s y 14. En las 144 recuperaciones de banda, 490R alcanzó 20 resultados útiles frente a 19 de 478R y 21 de 489T. Mantuvo los 5 falsos positivos de 478R en 384 controles. El beneficio adicional exigido frente a 486 no se confirmó.

## Dónde se pierde la medición

El [diagnóstico de límites](Limites490.json) separa los 216 casos de la banda. En 478R hubo 153 abstenciones, 28 errores de lado, nueve cifras con error de al menos medio segundo y 26 resultados útiles. De las 28 confusiones, 18 fueron cifras emitidas en prolongados y 10 fueron avisos de prolongación en recuperaciones más cortas. En 19 de las 28, el T90 estaba a 0,2 s o menos del corte.

**Una corrección de hasta 0,30 s, manteniendo las mismas decisiones y el mismo lado, solo podía convertir tres de esos nueve errores en aciertos.** 489T obtuvo los tres. Incluso un reloj perfecto con esas mismas decisiones tendría un techo de 35/216 resultados útiles. Este límite se calcula después de la prueba conociendo las etiquetas y presupone que se conservan los aciertos previos.

En el lector completo, 65 abstenciones de la banda se debieron a señal no reproducible, 52 a cruce no confirmado, 22 a falta de contacto corroborado, ocho a incertidumbre de lado, dos a iluminación incierta y una a un rebote. Se registra el primer filtro que bloquea cada caso. Varios filtros pueden fallar en el mismo video.

En CRF 28, 27/72 pares de la banda seguían siendo idénticos hasta el cuadro del T90. A +1 s eran 6/72 y al final 2/72. El [análisis del banco](Banco490.md) compara ambos desenlaces con la referencia verdadera. Esta ventaja diagnóstica no está disponible durante la inferencia individual.

## Recursos y comprobaciones

Se separaron 387 manos históricas para entrenamiento y 85 para seleccionar pesos. Cada red excluyó un pliegue de entrenamiento. Las 112 manos de esta ronda quedaron aparte. Cuatro GPU NVIDIA L4 de Google Cloud en dos regiones entrenaron 16 modelos durante 25.600 pasos, con 4.096.000 presentaciones incluyendo repeticiones. El coste de ejecución estimado con esperas fue **USD 0,16** para esta ronda. La cifra no equivale a la factura ni confirma el saldo de créditos. Solo se transfirieron código de entrenamiento y datos simulados. Se retiraron los dos trabajos, el depósito y la cuenta temporal. Coinciden los servicios y permisos de cuentas de servicio comprobados antes y después. [Registro de cálculo](nube/Nube.json) · [Restauración](nube/Restauracion.json).

Se aprobaron 61 pruebas automatizadas. La lectura individual reprodujo las decisiones y motivos de los 46 MP4 seleccionados, con diferencias temporales máximas inferiores a 0,000001 s. Se reprodujeron 36 archivos del banco en orden inverso con los mismos hashes. Se verificaron 50 combinaciones de serie y filtro en dos tamaños de pantalla. El paquete se extrajo y recalculó sin depender de las cachés locales.

## Siguiente experimento

Separar la confirmación del cruce de la clasificación de su duración. Seguir el parche que recibió la presión y comparar ventanas sucesivas de 0,5, 1 y 1,5 s tras el cruce propuesto, dentro del límite de observación de 10 s. Conservar el tiempo del primer cruce corroborado. Evaluar el margen de incertidumbre a ambos lados de 8 s sin modificar el objetivo principal. Usar una distribución temporal más amplia y series con centros desplazados para contrastar el reloj con la regla de 7,75 s. Medir por separado cada compresión, los controles detenidos y la captura directa del iPhone cuando existan tomas con referencia independiente.
