# Capilar 360–364 · Qué ganamos en los rellenos lentos

[Abrir el laboratorio interactivo](Capilar364.html) · [Reproducir los cálculos](Reproducir.md) · [Ver todas las alertas](Alarmas364.csv)

**Conservar 334R como referencia experimental.** Capilar 364 corrige tiempos y elimina falsas alarmas de detenciones bajo luz descendente. El avance en cobertura es pequeño e incierto. En una nueva lectura confundió un T90 de 8,37 s con uno de 7,18 s. El método para reconocer prolongados sigue sin resolver el problema. La aplicación del iPhone y la reserva 2.1.5 permanecen intactas.

## Qué se midió

Comparación retrospectiva con T90 programado desde la retirada del operador, en la ventana de los primeros 10 s. Un acierto puntual exige que ya haya ocurrido el cruce del 90 %, error absoluto menor de 0,5 s y clasificación correcta respecto a 8 s. Para el usuario, un prolongado bien reconocido se comunicaría como «≥8 s», sin perseguir segundos adicionales. Una respuesta solo de categoría nunca aporta un acierto puntual.

La prueba principal combinó 60 manos sintéticas y 960 archivos. Hubo 480 recuperaciones y 480 controles, la mitad de estos últimos con detención y la otra mitad sin recuperación. Los 384 intentos lentos incluyen 208 desde 6 hasta menos de 8 s y 176 desde 8 s. Cada mano aporta varias versiones relacionadas. Los denominadores incluyen abstenciones. El error absoluto medio se calcula solo sobre los tiempos emitidos tras el cruce.

| Lector | Tiempos lentos | Aciertos lentos | Error absoluto medio en lentos | Aciertos en todas las recuperaciones | Falsos positivos en controles |
|---|---:|---:|---:|---:|---:|
| 334R | 30/384 | 8/384 | 1,76 s | 21/480 | 13/480 |
| 352 | 30/384 | 13/384 | 1,06 s | 28/480 | 13/480 |
| 358R | 31/384 | 13/384 | 1,34 s | 30/480 | 13/480 |
| **364** | **34/384** | **14/384** | **0,89 s** | **33/480** | **6/480** |

- Entre 6 y menos de 8 s se midieron 30/208 frente a 26/208. Los aciertos pasaron de 8 a 14 y el error medio de 1,51 a 0,83 s. Entre las 176 recuperaciones de al menos 8 s, 364 clasificó cuatro como más cortas y se abstuvo en 172.
- En las 28 lecturas lentas comunes el error bajó de 1,74 a 0,90 s. En el total de lentas con cifra, 10 de 34 tuvieron un error de al menos un segundo. Los 14 aciertos proceden de ocho manos. Se ganaron ocho aciertos y se perdieron dos frente a 334R.
- En la mitad con cinética histórica o Hill hubo 13 aciertos de 192 y error medio de 0,50 s en 23 cifras. En la réplica de dos exponentes, con movimiento y luz más complejos, hubo **1 acierto de 192** y error de 1,70 s en 11 cifras. Cambian varios factores a la vez.
- Los intervalos centrales del 95 % de 10.000 remuestreos por mano y estrato frente a 334R abarcan +1 a +11 aciertos lentos, −1 a +10 cifras y −1,69 a −0,39 s de cambio del error medio. Frente a 352 abarcan −4 a +6 aciertos y −0,52 a +0,05 s de error. La superioridad sobre 352 sigue abierta.

## Qué aportó cada ciclo

**360 · Pérdida de detalle.** Se estimó compresión alta a partir de 16 indicadores visuales. En el banco principal se detectaron 339 de 400 videos con CRF ≥25 y se marcaron también 58 de 560 con CRF menor. Quitar esta comprobación dejó intactas las decisiones finales de la prueba principal. Tener una buena pista de compresión no basta para demostrar que se perdió el cambio de color.

En [288 comparaciones de compresión](Extremos364.csv), 16 pares de trayectorias distintas produjeron píxeles idénticos en todos los cuadros, 12 de ellos incluso archivos idénticos. El aviso de compresión se activó en 16/16 versiones con recuperación y también en 213/272 pares cuyos píxeles diferían. Se usaron 48 pares de entrada a seis niveles de compresión, con 384 recodificaciones adicionales fuera de la evaluación de rendimiento. Una vez que los píxeles coinciden, el lector carece de evidencia para separar esos desenlaces.

**361 · Detención o avance.** Se ajustaron cuatro modelos regularizados sobre los perfiles y las salidas de las redes anteriores. Estiman compresión, avance, duración respecto a 8 s y corrección temporal. Se examinan 13 zonas y 38 ventanas con tres correcciones de luz. El veto exige una deriva de color negativa y falta de respaldo en dos medidas de avance. En la prueba principal redujo las falsas alarmas de 13 a 6. Las seis restantes ocurrieron en las 60 detenciones con luz descendente.

**362 · Factores aislados.** En las mismas 12 manos se cruzaron cuatro factores, con 384 videos fuera del resultado principal. En 96 contrastes por factor con T90 constante, cambiar la cinética desplazó el reloj 355 en promedio 0,62 s, la compresión 0,60 s, el movimiento 0,56 s y la iluminación 0,53 s. Se midió el cambio absoluto antes de seleccionar lecturas. Con 364, los 96 controles con luz estable dieron cero falsas alarmas y los 96 con descenso dieron 16. La prueba no permite inferir que nunca habrá errores bajo luz estable.

**363 · Corregir y abrir lecturas.** Solo la corrección temporal produjo 14 aciertos en 30 lecturas lentas. Añadir el veto dejó 13 en 28. Las seis nuevas lecturas lentas aportaron un acierto, para un total de 14 en 34. El mayor beneficio procede de revisar los tiempos ya admitidos. En la mano 28502011 con luz ascendente, los dos relojes marcaron 6,82 y 7,19 s. El desfase de inicio fue apenas −0,03 s. Ambos adelantaron el final del T90 programado en 8,37 s. Su acuerdo tampoco demuestra independencia. En el laboratorio se puede localizar con «Nuevos errores en el límite de 8 s».

**364 · Confirmar ≥8 s.** De los 176 prolongados principales, 172 carecían de lectura previa, 119 pasaron registro y señal y 106 conservaron detalle. Solo 31 alcanzaron 8 s en los dos relojes, 15 pasaron el clasificador de duración, nueve la puntuación de avance y siete la continuidad espacial y temporal. Ninguno confirmó el cruce en las tres correcciones de luz. Exigir confirmación desde 9,25 s perjudica por diseño a los 44 que cruzan más tarde. Todos siguen en el denominador. La variante flexible reconoció seis prolongados de solo dos manos y añadió otro error de lado en un caso de 7,97 s. También sumó falsas alarmas históricas.

## Auditoría de seguridad

Los falsos positivos son lecturas en controles o antes del cruce real. Se compara cada grabación contra 334R, incluso si el número total baja. Se cuentan aparte las confusiones de lado del umbral de 8 s. Las diferencias de resultados en desarrollo pueden estar influidas por el ajuste.

| Banco | Controles | Falsos positivos 334R → 364 | Nuevos FP | Errores de lado 334R → 364 | Nuevos de lado | Reconoce ≥8 s con 364 |
|---|---:|---:|---:|---:|---:|---:|
| Principal | 480 | 13 → 6 | 0 | 5 → 5 | **1** | 0/176 |
| Factorial | 192 | 24 → 16 | 0 | 6 → 6 | 0 | 0/64 |
| Estrés | 150 | 26 → 23 | 0 | 21 → 21 | 0 | 0/100 |
| Desarrollo y regresión | 1.180 | 77 → 37 | 0 | 21 → 20 | 0 | 4/304 |

No hubo anticipaciones en 364. En el banco principal se corrigió un error de lado y apareció otro. Los **45 falsos positivos que quedan en los cuatro bancos nuevos** son detenciones bajo descenso de verde y azul respecto al rojo. Los bancos tienen composiciones distintas y se informan por separado.

En la [prueba de estrés](Prueba362.md) los aciertos pasaron de 1 a 6 entre 150 recuperaciones y las cifras de 36 a 35. El error medio bajó de 2,58 a 1,11 s. Fallaron las dos metas adicionales de aceptar como máximo 2 de 150 detenciones y reconocer al menos 20 de 100 prolongados. Flexibilizar la confirmación dio dos reconocimientos y dos falsas alarmas nuevas en ese banco.

La variante de apertura **estricta** fue la única que cumplió todos los criterios de relevo de la [evaluación principal](Plan.md) y la comprobación de seguridad por archivo también en estrés. En los lentos principales obtuvo 31 tiempos y 13 aciertos de 384, error medio de 0,90 s y 6 falsas alarmas en los 480 controles. No añadió errores de lado. Tampoco alcanzó los objetivos adicionales de estrés. Estaba definida antes de evaluar, pero fijarse en ella tras ver los resultados introduce selección. Merece una prueba independiente como candidata. La [política principal](Decision.md) sigue siendo la que se juzga en este informe.

## Por qué interesa mirar dos trayectorias de la misma mano

En «Examinar un caso», el filtro «Comparar recuperación y detención» permite explorar **342 pares**. En cada par, las condiciones son las mismas salvo por la interrupción del cambio de color. El lector ve cada grabación individualmente. Las curvas usan los orígenes temporales real y estimado, respectivamente.

En un análisis exploratorio posterior se promedió el déficit de las tres últimas ventanas y se restó el de la recuperación al de la detención. En los 192 pares factoriales, la mediana de esta diferencia pasó de 4,03 puntos porcentuales programados a 0,82 estimados. En los 150 pares de estrés pasó de 4,37 a 0,90. El clasificador dio una puntuación de avance mayor a la recuperación en 127 de 150 pares de estrés. Aun así, en 21 de las 23 falsas alarmas se aceptaron ambas trayectorias. **Ordenar dos videos y acertar si uno solo llegó al 90 % son problemas distintos.** La prueba señala una pérdida de contraste en la estimación auxiliar. Falta separar qué proporción corresponde a cámara, registro, normalización y red.

La siguiente prueba que priorizaría consiste en aprender la diferencia residual entre pares conservando la magnitud absoluta del déficit. Compararía el mismo intento antes de codificar, tras la compresión y tras cada etapa del lector, con la retirada real y la estimada. Exigiría que el lector funcione después con una sola entrada. Se debería ensayar por separado una ventana de confirmación que se adapte al tiempo disponible hasta los 10 s. La captura directa y el MOV de la misma maniobra con referencia independiente son necesarios para estudiar la transferencia al teléfono.

## Alcance y trazabilidad

Se trabajó con 2.260 archivos de desarrollo y regresión, con 960 para ajuste, 640 para seleccionar reglas y 660 históricos. Se [sellaron el lector, el protocolo y los pesos](Sello364.json) antes de evaluar [1.644 MP4 de contenido distinto](Auditoria362.json) de 222 manos simuladas nuevas. Se hicieron 60 relecturas individuales desde MP4, incluidas todas las nuevas admisiones de 364. Coincidieron las decisiones y el mayor desfase numérico fue inferior a 0,000001 s. Se incluyen [resultados](Resultados364.json), [paridad](Paridad364.json) y pruebas reproducibles. La página funciona sin conexión.

Se usó la CPU local Apple M5 Max, sin recursos de Google Cloud. En el MOV real disponible los cuatro lectores se abstuvieron. El extractor de 364 no localizó la retirada. Además, el nuevo filtro de compresión solo admite entre 96 y 384 píxeles por eje y al menos 10 fotogramas por segundo para abrir lecturas adicionales. **No se demostró mejora en video real ni en captura directa del iPhone. No hay validación clínica.**

Se consultó a Gemini Neon con esfuerzo xhigh sobre compresión y pruebas por componente. A Claude se le solicitó Opus 5.6 con esfuerzo máximo. Su revisión motivó el contraste de cruce en tres ventanas y la prueba independiente bajo luz descendente. La interfaz informó el identificador solicitado junto a una advertencia de modelo no reconocido, por lo que la versión efectiva de Claude queda sin verificar. Las dos consultas recibieron únicamente un resumen técnico sin datos personales ni imágenes.
