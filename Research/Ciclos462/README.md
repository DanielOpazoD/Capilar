# Capilar 462–466 · Identidad del tejido y medición del tiempo

[Panel de resultados](Capilar466.html) · [Visor anatómico](Centro466.html) · [Experimento de iluminación](Identidad463.html) · [Lecturas en CSV](Evaluacion466.csv) · [Reproducir](Reproducir.md)

**Se mantiene 460 como comparador experimental.** En el ensayo principal, 466 añadió una cifra y dos aciertos frente a 460 sin nuevos falsos positivos. El error absoluto medio subió de 0,402 a 0,414 s. La variante que conserva el reloj anterior tuvo un resultado favorable pequeño, que no se repitió en las 16 manos adicionales. Se conserva el lector del iPhone. No se ha utilizado la reserva 2.1.5 ni material de pacientes. Son pruebas técnicas en un simulador.

## ¿Acertamos al elegir el tejido?

**462.** Ahora se lleva cada observación al plano del pulpejo en reposo, se calcula un desplazamiento robusto de la zona de presión y se proyecta ese punto sobre los fotogramas. Se contrastó la estimación con las coordenadas verdaderas de una película RGB por mano. En 47 de 48 manos se pudo seguir el objetivo. En la restante no había referencia de reposo utilizable. [Método y análisis por mano](Centro462.md).

| Medida espacial en 144 × 256 píxeles | Antes | Con 462 |
|---|---:|---:|
| Error medio del centro inicial | 2,80 px | 2,18 px |
| Error medio a lo largo de la trayectoria frente al registro 459 | 2,79 px | 2,17 px |
| Error medio de trayectoria frente al localizador 67 | 2,19 px | 2,17 px |

En 875 de 912 instantes hubo observaciones comunes. Frente al localizador 67, 29 manos mejoraron y 18 empeoraron. La ventaja inicial se reduce durante el movimiento. [El visor](Centro466.html) recorre 19 instantes en tres ejemplos seleccionados y distingue posición real, localización anterior y corregida. Un punto bien seguido puede partir de la zona equivocada.

**463.** Cuatro zonas separadas de la falange sirven como testigos para corregir el color tardío. En 321 de 432 películas históricas con déficit definido y señal medible, el error del déficit bajó de 0,183 a 0,040 de la amplitud visible. Con iluminación descendente bajó de 0,316 a 0,036. Con luz estable, de 0,048 a 0,044. La corrección global puede fallar cuando la iluminación afecta exclusivamente la marca de presión. El déficit y el tiempo son magnitudes diferentes. [Experimento y límites](Reposo463.md).

**464.** Se entrenaron 16 redes con cuatro GPU NVIDIA L4, usando contraste, distribución temporal y supervisión por parejas de recuperación completa y detenida. En las tomas comprimidas comparables, el error al estimar la distorsión pasó de 0,069 a 0,061. La discriminación entre recuperación y detención entre las capturas válidas pasó de 0,925 a 0,933 de área bajo la curva ROC. En compresión fuerte, 6/48 pares fueron idénticos hasta T90 y 3/48 hasta medio segundo después. La señal de borrado de 464 obtuvo un área de 0,578 dentro de este formato con solo tres eventos. Sigue sin identificar estos casos de modo fiable. [Diagnóstico](Diagnostico464.json) · [Análisis por píxel](Colisiones466.json).

**465.** La revisión exige evidencia anatómica para aceptar nuevas mediciones. Compara el color residual con los relojes anteriores y la mediana de la distribución temporal aprendida. Un ajuste óptico por curvas de Hill y dos exponenciales se descartó durante el desarrollo. Se documentan los cambios de umbral realizados sobre las 32 manos de desarrollo en la [decisión previa](Decision465.md). Las reglas trabajan sobre una sola película, sin conocer su tiempo programado, el identificador del caso ni las otras versiones del video.

## 466 · Prueba principal con política congelada

Se generaron 648 archivos en 72 manos. Ocho manos correspondieron al desarrollo, 24 al examen, 24 a la réplica y 16 a la prueba adicional. Cada mano aporta nueve películas, correspondientes a tres desenlaces y tres codificaciones. Los archivos relacionados no son observaciones independientes. [Diseño](Banco466.md) · [Resultados completos](Resultados466.json).

En el ensayo principal de 432 tomas, 108 corresponden a un T90 inferior a 8 s, 36 a un tiempo de al menos 8 s y 288 a controles. El tiempo se cuenta desde el inicio de la retirada del operador hasta el primer cruce del 90 % programado para el pulpejo. El análisis es retrospectivo, con hasta 9,9 s de observación desde la retirada estimada. Una cifra no implica que el lector pudiera emitirla en ese mismo instante.

| Versión | Cifras / 108 | Cobertura | Error < 0,5 s | MAE entre cifras | FP / 288 | Lado erróneo de 8 s |
|---|---:|---:|---:|---:|---:|---:|
| 448 | 45 | 41,7 % | 32 | 0,415 s | 1 | 3 |
| 454 | 46 | 42,6 % | 34 | 0,400 s | 1 | 5 |
| 460 y 460R | 47 | 43,5 % | 32 | 0,402 s | 1 | 3 |
| 466 | 48 | 44,4 % | 34 | 0,414 s | 1 | 3 |

De las 48 cifras de 466, 34 quedaron a menos de medio segundo, el 70,8 % de las cifras y el 31,5 % de las 108 tomas elegibles. Hubo 379 abstenciones, 48 cifras evaluables, tres errores de lado, un falso positivo y solo una clasificación prolongada correcta entre 36. Este último resultado limita especialmente el uso de la categoría ≥8 s. Un FP es una salida en un control o antes del cruce verdadero. Los errores de lado se contabilizan aparte.

Entre las 60 tomas elegibles sin cifra hubo 19 rechazos por identidad incierta, 18 por trayectoria, 14 por cruce sin corroborar, seis por degradación del contraste, dos sin referencia inicial y una por la frontera de 8 s. Las abstenciones técnicas se incluyen en los denominadores.

| Escenario | Aciertos 460 → 466 | MAE 460 → 466 |
|---|---:|---:|
| 6 a menos de 7 s, 36 tomas | 15 → 16 | 0,286 → 0,288 s |
| 7 a menos de 8 s, 54 tomas | 7 → 7 | 0,478 → 0,525 s |
| Con dedo vecino, 54 tomas | 11 → 13 | 0,488 → 0,513 s |
| Guante y vecino, 24 tomas | 6 → 6 | 0,553 → 0,624 s |
| Compresión fuerte, 36 tomas | 5 → 5 | 0,418 → 0,475 s |

La ganancia ocurrió en examen, de 15 a 17 aciertos. La réplica mantuvo 17 y el MAE subió de 0,390 a 0,421 s. En las 47 cifras comunes, el MAE subió de 0,402 a 0,415 s. Al remuestrear manos completas por partición, el intervalo del 95 % para la diferencia de aciertos fue de 0 a 5 y el del cambio de MAE común de −0,027 a +0,051 s. La mejora temporal sigue siendo incierta. Los tres errores de lado aparecieron en manos con guante y vecino, sin que eso permita atribuirles causalidad.

## Prueba de componentes y segunda evaluación

La comparación sin revisión del tiempo, denominada **466S**, conserva la estimación de 460 para sus mediciones y usa la nueva vía de ampliación. Fue elegida después de ver la prueba principal. Solo agregó una toma RGB con tiempo real de 6,97 s. En las cifras comunes los tiempos de 466S son idénticos a 460. El MAE bajó a 0,399 s por la cifra incorporada. Desactivar el control geométrico añadió otra cifra correcta, mientras que quitar la comprobación de reposo añadió dos errores de lado. En estas comparaciones se mantiene el resto del sistema.

El único FP ocurrió en una detención al 89,5 %, con compresión fuerte y baja calidad del centro. Se diseñó **466V** para vetar esta combinación cuando la evidencia terminal fuera insuficiente. Eliminó ese error en retrospectiva. [Decisión adicional](DecisionExtra466.md) · [Contraste independiente](Contraste466.json).

| Otras 16 manos, 144 tomas | Cifras / 36 | Aciertos | MAE | FP / 96 |
|---|---:|---:|---:|---:|
| 460 | 15 | 10 | 0,488 s | 1 |
| 466 | 15 | 9 | 0,449 s | 1 |
| 466S y 466V | 15 | 10 | 0,488 s | 1 |

La segunda detención engañosa ocurrió al 89 %, también con compresión fuerte. La evidencia terminal del detector alcanzó 0,922, por lo que el veto de 466V nunca se activó. Tanto 466S como 466V igualaron a 460. Ninguna variante demuestra una ventaja independiente en este banco.

**Resumen descriptivo de las 64 manos de prueba.** En 576 películas, 460 dio 62 cifras y 42 aciertos de 144, y 466 dio 63 y 43. El MAE pasó de 0,4230 a 0,4224 s. Ambos cometieron los mismos dos FP en 384 controles y tres errores de lado. Entre 6 y menos de 8 s se perdió un acierto, de 30 a 29 en 120 tomas. La variante exploratoria 466S consiguió 31. No se deben combinar las pruebas para justificar la promoción retrospectiva. [Resumen por motor](Resumen466.json).

La siguiente prioridad es comprobar la deformación y el déficit del mismo tejido alrededor de los 8 s con material real autorizado. Conviene conservar separadas la decisión de aceptar un episodio y la estimación de su duración, y poner a prueba si el control de calidad detecta señales locales engañosas con referencias externas. Los resultados actuales no establecen rendimiento clínico.
