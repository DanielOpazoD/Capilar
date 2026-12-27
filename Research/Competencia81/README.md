# Capilar 81 · Dos pronósticos para el mismo pulpejo

**Se conserva como lector experimental.** En los mismos 720 videos simulados, Capilar 81 acertó en nueve casos más que 80C y no emitió cifras falsas. El error medio subió en los rellenos lentos. Esto incumple una condición fijada antes del examen. La aplicación y la reserva 2.1.5 quedan intactas. No hay validación clínica.

[Abrir el panel con cuatro películas](Panel.html) · [Tabla por video](Comparacion.csv) · [Resultados completos](Resultados.json) · [Prueba con y sin rebote](#confirmación-en-40-manos-nuevas) · [Reproducir](Reproducir.md)

## Qué se midió

Se contó desde que el operador empieza a retirar el dedo hasta que el color simulado del tejido comprimido recupera el 90 %. El reloj arranca aunque todavía haya oclusión. La ruta nueva espera hasta los 9,90 s estimados para proponer una cifra retrospectiva. Por ejemplo, puede informar 2,97 s al final de la observación. No se demostró que pueda anunciar ese resultado a los 2,97 s.

Se congelaron [protocolo](Plan.md), [regla](Decision.md), [código y pesos](Sello.json) antes de abrir el examen. Cada una de 120 manos aporta dos recuperaciones y cuatro controles. Los controles incluyen 131 detenciones bruscas, 109 suaves, 120 sin señal y 120 activas sin alcanzar T90 dentro de la ventana. Un falso incluye también anticiparse al cruce real. Una medición válida puede tener un error grande. Un acierto exige error absoluto **menor** de 0,50 s.

| Prueba principal | 80C | 81 |
|---|---:|---:|
| Cobertura de los 240 cruces | 18 (7,50 %) | 29 (12,08 %) |
| Aciertos entre las cifras | 13/18 (72,2 %) | 22/29 (75,9 %) |
| Aciertos entre todos los cruces | 5,42 % | 9,17 % |
| Error absoluto medio de las cifras | 0,387 s | 0,299 s |
| Percentil 90 del error | 0,823 s | 0,680 s |
| Falsos en controles | 0/480 | 0/480 |
| Emisiones antes del cruce | 0 | 0 |
| Cobertura desde 6 s | 7/120 | 8/120 |
| Aciertos desde 6 s | 5/7 | 6/8 |
| Error absoluto medio desde 6 s | 0,350 s | 0,368 s |

El lector conservó las 18 admisiones anteriores y revisó 17 tiempos. En esos mismos 18 casos el error bajó a 0,338 s. Nueve de las 11 admisiones nuevas acertaron, con error medio de 0,235 s en las 11. Entre los siete lentos comunes el error subió a 0,388 s. No atribuir todo el cambio de error global a una mejor estimación en los mismos casos.

Con 10.000 remuestreos por mano, el intervalo del 95 % para el aumento de cobertura es de +2,08 a +7,50 puntos porcentuales. Para el cambio de error medio va de −0,204 a +0,010 s. En lentos va de −0,077 a +0,118 s. No está demostrada una reducción del error. Con cero manos con falsos en 120, el límite superior unilateral del 95 % para al menos un falso por mano es 2,47 % si las manos son independientes y provienen de este mismo generador. No extrapolarlo a personas.

## Dónde funcionó

Cada celda indica cifras emitidas, aciertos y error medio en segundos. Las filas de duración, simulador y guantes son distintas agrupaciones de los mismos videos.

| Grupo | Cruces | 80C | 81 |
|---|---:|---:|---:|
| Menos de 3 s | 52 | 7 · 6 · 0,327 | 15 · 13 · 0,189 |
| De 3 a menos de 6 s | 68 | 4 · 2 · 0,556 | 6 · 3 · 0,481 |
| De 6 a menos de 8 s | 65 | 3 · 3 · 0,176 | 3 · 3 · 0,140 |
| De 8 a 10 s | 55 | 4 · 2 · 0,481 | 5 · 3 · 0,505 |
| Contraste ampliado | 120 | 11 · 8 · 0,427 | 18 · 14 · 0,287 |
| Simulador anterior | 120 | 7 · 5 · 0,324 | 11 · 8 · 0,319 |
| Con guante | 112 | 6 · 4 · 0,457 | 9 · 6 · 0,341 |
| Sin guante | 128 | 12 · 9 · 0,352 | 20 · 16 · 0,280 |

De los 211 cruces sin cifra, en 85 la detención compitió o ganó, 70 no superaron el margen, en 55 faltó señal o discreparon los relojes y en uno faltó el perfil. Con señales deliberadamente débiles en los positivos y fuertes en los controles, el desafío independiente de 24 manos pasó de 2 a 4 aciertos entre 48 cruces, sin falsos en 96 controles. No se sumó al examen principal.

## Qué se aprendió del modelo

El [modelo](Metodo.md) pronostica el color si el tejido alcanza T90 y si se detiene antes. Compara ambos pronósticos con observaciones posteriores en 13 zonas a 0,25, 0,75 y 1,50 s. Los controles sin señal y los todavía activos enseñan al lector cuándo abstenerse. Doce redes cubren cuatro diseños con tres inicializaciones cada uno.

En las [parejas con un inicio idéntico](diagnostico/README.md) no se distinguieron los dos desenlaces antes de que las curvas se separaran. Después, la ventaja del pronóstico de cruce fue mayor en el miembro que recuperaba en 109/118 parejas con contraste ampliado y 93/120 del simulador anterior. Esto mide el orden relativo de dos películas, sin exigir que el lector acierte el tiempo ni que emita una cifra. El seguimiento retrospectivo limita cualquier conclusión sobre uso en vivo.

Entregar al clasificador los errores de los pronósticos redujo la puntuación de Brier de 0,1464 a 0,1438 frente al entrenamiento auxiliar en 714 perfiles. El error del reloj interno en lentos pasó de 0,932 a 0,940 s. Elegir el pronóstico conociendo el desenlace apenas mejoró la predicción media de color frente a promediar ambos. Además, al sustituir el pulpejo por zonas de la falange, 7 de 714 perfiles superaron 0,90 de puntuación interna. No son emisiones del lector. Sigue pendiente separar el beneficio del selector del aportado por los dos pronósticos.

## Simulador y cómputo

El [simulador](simulador/README.md) produjo 2.040 películas en 340 manos entre aprendizaje auxiliar, ajuste, examen y controles ópticos. En 16 manos se modificaron por separado la exposición y el contraste del tejido, conservando la cinética. El cambio mediano del verde pasó de −5,18 a −5,82 al aumentar solo la exposición y a −19,81 al reforzar solo el tejido. Esto acerca una dimensión del color a una grabación humana de referencia. No establece que la anatomía ni las trayectorias sean representativas. El lector volvió a abstenerse en la grabación personal local por falta de perfil.

Se completaron 50.400 pasos de entrenamiento en seis tareas con NVIDIA L4 en dos regiones de Google Cloud. Las seis coincidieron durante 1,12 s. Las 3.024.000 presentaciones repiten ejemplos de aprendizaje. El [registro de ejecución y cierre](Nube.json) documenta una estimación de USD 0,37–0,56 por cómputo y compilación, según el tratamiento de las esperas. Se excluyen transferencia, almacenamiento e impuestos. No se verificaron factura ni créditos aplicados. Se eliminaron los recursos temporales y se restauraron los permisos. Solo se enviaron datos sintéticos y código de entrenamiento.

## Prueba posterior al examen

En los [cinco lentos medidos que tenían rebote](diagnostico/Rebote.json) se volvió a simular la misma mano sin el exceso de color posterior. Se comprobó la igualdad píxel por píxel de los fotogramas hasta el T90. Tres perdieron la cifra, incluido el único lento nuevo. En ese caso la referencia de 8,517 s se midió como 8,743 s [con rebote](Par2A.mp4) y quedó sin cifra [al quitarlo](SinRebote.mp4). Este control estudia una selección de casos ya admitidos. No estima la frecuencia del problema en el conjunto.

En la mano con el peor error, de referencia 8,343 s, 80C marcó 7,526 s y 81 lo adelantó a 7,279 s. Sin rebote siguió adelantado, en 7,301 s. El pronóstico favorecía débilmente la recuperación mientras el modelo físico discrepaba. Hay que evaluar por separado la decisión de aceptar la recuperación y la de corregir su tiempo.

## ¿Usa el selector los errores de los pronósticos?

Hicimos una [prueba de intercambio](diagnostico/Intercambio.json) después del examen sin modificar la política. En las 238 parejas completas, el selector recibió los errores de pronóstico de la otra película de la misma mano, con el desenlace opuesto. Se conservaron el resto de las entradas, los relojes neuronales y los 720 videos en el denominador. Los aciertos cayeron de 22 a 14 y las cifras de 29 a 19. Al invertir los nombres de los dos pronósticos solo en esos errores quedaron 13 aciertos en 18 cifras. Ninguna intervención provocó falsos.

Este resultado muestra que la decisión depende de que los errores correspondan al video y a la hipótesis correcta. La regla exige una ventaja positiva y el clasificador temporal ya ha visto sus propios errores. Por eso el intercambio no mide cuánto se ganaría frente a reentrenar y calibrar un selector equivalente sin pronósticos. El script `python -B diagnostico/intercambio.py` reproduce esta comprobación.

Gemini Neon propuso comparar varios plazos, invertir amplitudes, perturbar el futuro y revisar la falange como control espacial. Estas comprobaciones ayudan a detectar atajos en el aprendizaje. El próximo examen debe variar el rebote de forma independiente, incluir recuperaciones lentas sin él y evaluar si el lector conserva el tiempo cuando solo cambia lo que ocurre después del T90.

## Comparación de selectores reentrenados

Como control adicional posterior al examen se [volvió a entrenar el selector](diagnostico/Ablacion.json) por separado en cuatro condiciones. Se usaron las mismas manos de desarrollo y el mismo procedimiento de elección de la política. Cada opción empleó tres inicializaciones, sin la familia de contraste aumentado. El lector principal combina seis. Estos resultados exploratorios no sustituyen la evaluación congelada.

| Acceso a los errores del pronóstico | Cifras | Aciertos | Falsos en 480 | Error medio | Aciertos lentos / cifras lentas |
|---|---:|---:|---:|---:|---:|
| Sin entrenar el pronóstico | 25 | 20 | 0 | 0,290 s | 5/7 |
| Pronóstico solo como tarea auxiliar | 32 | 26 | 1 | 0,267 s | 6/7 |
| Solo la red temporal ve los errores | 29 | 23 | 0 | 0,303 s | 5/7 |
| Red temporal y selector ven los errores | 30 | 23 | 0 | 0,303 s | 6/8 |

El selector con acceso directo añadió una cifra lenta acertada, pero perdió un acierto rápido respecto al interno. La opción con más aciertos introdujo un falso. Incluso sin pronósticos se consiguieron 20 aciertos frente a los 13 de 80C. Buena parte del avance puede explicarse por la representación y el selector. Ninguna opción se eligió a partir del examen. El siguiente paso es confirmar en manos nuevas si conviene separar el modelo que acepta una medición del que estima su tiempo.

Para repetir la comparación, ejecutar `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -B diagnostico/ablacion.py` desde el directorio de la ronda tras la evaluación. Cuando el selector carece de acceso directo, se sustituyen los errores por una constante mínima que desactiva el veto de signo y no distingue entre películas. La duplicación de salidas dentro del programa solo mantiene la forma de los tensores.

## Confirmación en 40 manos nuevas

Fable 5.2 señaló que conservar por diseño las admisiones de 80C permite aumentar cobertura sin demostrar por sí solo que el pronóstico sea mejor. Propuso contar los aciertos que sobreviven a retirar el rebote. Se [fijó la comparación](diagnostico/PlanPareado.md) antes de generar 320 películas adicionales. Se conservaron pesos, reglas y umbrales de ambos lectores. Cada una de las 80 parejas compartió todos los fotogramas hasta el T90. Se incluyeron también 160 controles. Este examen no se sumó a la tabla principal.

| Medida | 80C | 81 |
|---|---:|---:|
| Cifras sin rebote | 3/80 | 8/80 |
| Aciertos sin rebote | 1/80 | 6/80 |
| Cifras con rebote | 6/80 | 12/80 |
| Aciertos con rebote | 4/80 | 9/80 |
| **Aciertos en las dos versiones** | **1/80** | **5/80** |
| Aciertos en las dos versiones por debajo de 6 s | 0/40 | 4/40 |
| Aciertos en las dos versiones desde 6 s | 1/40 | 1/40 |
| Falsos en controles | 0/160 | 0/160 |
| Emisiones prematuras | 0 | 0 |

Cuatro de los nueve aciertos de 81 con rebote no se conservaron al quitarlo. En los lentos, hubo tres aciertos con rebote y uno sin él. Las cuatro mejoras resistentes al cambio se concentraron por debajo de 6 s. Con tan pocas cifras y un único generador no se puede afirmar generalización. El resultado justifica conservar el desarrollo experimental y estudiar primero el sesgo hacia el rebote en las curvas lentas. En la próxima ronda conviene enseñar al reloj a mantener el mismo T90 en cada pareja y al clasificador a distinguir esas parejas de detenciones que presentan un brillo pasajero. Se necesitará otro examen independiente.

[Resultados por condición](diagnostico/Pareado.json) · [Lecturas individuales](diagnostico/Lecturas.json) · [Verificación independiente](diagnostico/resumen_pareado.py)
