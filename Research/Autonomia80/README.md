# Capilar 80 · Más zonas, dos pruebas y un límite de confianza

**Mantener la aplicación sin cambios.** El lector ampliado encontró más cruces, pero confundió detenciones con recuperaciones completas. De las dos variantes posteriores, conservaría 80C para seguir investigando la fecha del cruce. En 100 manos nuevas bajó el error medio de 0,236 a 0,223 s sobre las mismas nueve mediciones. Es una diferencia de 13 milisegundos, menor que un cuadro a 30 fps. No acreditó un aumento de cobertura.

[Abrir el panel con videos sincronizados](Panel.html) · [Protocolo](Plan.md) · [Método](Metodo.md) · [Reproducción](Reproducir.md) · [Datos originales y variantes](Comparacion.csv) · [Segunda prueba](confirmacion/Confirmacion.csv)

## Cómo leer las cifras

Se mide desde el comienzo de la retirada del operador hasta el 90 % de recuperación del color simulado en el pulpejo. El lector recibe únicamente una película, sin una decisión archivada. El T90 estimado es retrospectivo. Una cifra válida exige que el cruce haya ocurrido al emitirla. Un acierto requiere además error absoluto **menor de 0,50 s**. El error medio es el promedio de los errores absolutos de las mediciones válidas. Emitir sin cruce o antes de que ocurra cuenta como falso. Las abstenciones reducen la cobertura.

### Primera prueba · 100 manos, 200 cruces y 400 controles

| Lector | Medidos | Cobertura | Aciertos | Error medio | Falsos |
|---|---:|---:|---:|---:|---:|
| 79 desde el archivo | 10 | 5,0 % | 10/10 | 0,277 s | 0 |
| Red densa y selector por separado | 19 | 9,5 % | 14/19 | 0,328 s | 2 |
| 80 combinado | 25 | 12,5 % | 20/25 | 0,340 s | 2 |

80 conservó las diez fechas originales. Sumó 15 mediciones válidas, diez dentro del objetivo. Al contar también los dos falsos, acertó 20 de 27 cifras emitidas. En la cámara A pasó de 2 a 9 válidas y en B de 8 a 16, con un falso en cada una. El aumento global de cobertura fue de 7,5 puntos porcentuales, con intervalo del 95 % de 4 a 11 por remuestreo de manos. El aumento de aciertos por cruce fue de 5 puntos, con intervalo de 2 a 8. El error medio y la proporción de aciertos entre válidas empeoraron.

| T90 simulado | Cruces | Medidos en 79 | Medidos en 80 | Aciertos de 80 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 38 | 2 | 11 | 10 |
| 3 a menos de 6 s | 62 | 1 | 6 | 2 |
| 6 a menos de 8 s | 60 | 7 | 7 | 7 |
| 8 a 10 s | 40 | 0 | 1 | 1 |

En los 100 lentos se pasó de 7 a 8 aciertos. El intervalo del cambio incluye cero. De 175 cruces sin cifra, 95 quedaron bajo el umbral de evidencia, 78 tuvieron desacuerdo o señal baja y solo 2 carecieron de seguimiento. **Obtener un perfil no garantiza estar siguiendo el tejido correcto.**

### Segunda prueba · Otras 100 manos, otros 200 cruces y 400 controles

Tras ver los fallos se formuló [80B](confirmacion/Plan.md), que limita la nueva vía a los tiempos estimados largos, combina dos relojes y recalibra el umbral para lentos. En los datos ya examinados aceptó una detención brusca distinta, con T90 estimado de unos 8 s. Se fijó también [80C](confirmacion/Secundario.md) antes de abrir la segunda prueba. Exige que 80 y 80B coincidan en admitir la propuesta lenta. Ambas vías comparten pesos. Se trata de una comparación secundaria y las dos variantes se evaluaron sobre la misma segunda cohorte.

| Lector | Medidos | Aciertos | Error medio | Falsos | Aciertos / medidos en 100 lentos | Error medio lento |
|---|---:|---:|---:|---:|---:|---:|
| 79 | 9/200 | 9/9 | 0,236 s | 0 | 4/4 | 0,228 s |
| 80 | 23/200 | 21/23 | 0,250 s | 1 | 4/4 | 0,228 s |
| 80B | 11/200 | 10/11 | 0,238 s | 0 | 5/6 | 0,241 s |
| 80C | 9/200 | 9/9 | 0,223 s | 0 | 4/4 | 0,208 s |

80B añadió dos tiempos de 6,318 y 8,250 s para cruces reales del simulador de 6,426 y 7,742 s. El segundo se desvió 0,508 s y cuenta como fallo. El intervalo por manos del aumento de aciertos lentos abarca de 0 a 3 puntos. 80C revisó cuatro fechas sin ampliar la admisión. En el reanálisis exploratorio de los primeros 940 videos 80C registró cero falsos, pero esos casos influyeron en el diseño. En las cien manos nuevas, observar cero falsos adicionales todavía es compatible con un riesgo de hasta 2,95 % por mano, límite superior unilateral del 95 % bajo independencia entre manos de este generador.

## Qué aprendimos de las cuatro mejoras

1. **Rebote.** Los 148 pares tuvieron píxeles idénticos hasta el T90. En 146 con perfiles en ambos lados no cambió el inicio estimado. 80 obtuvo 13 aciertos sin rebote y 22 con él. Cambió la admisión en 9 pares y la fecha en al menos 0,20 s en 4 de los 17 medidos en ambos. El mayor desplazamiento fue 0,636 s. El entrenamiento por parejas redujo algo el desplazamiento interno medio, pero el resultado final sigue dependiendo del final del video.
2. **Lector autónomo.** Se procesaron 1.540 archivos sintéticos desde sus imágenes. Las dos pruebas principales suman 1.200 originales. Los otros 340 son variantes relacionadas. Se verificaron individualmente 56 lecturas de la primera prueba, 26 en la confirmación de 80B y las cuatro revisiones de 80C. La divergencia máxima de la primera relectura fue inferior a una millonésima de segundo. En el ejemplo personal local se mantuvo la abstención por falta de perfil. No se estimó un T90 real.
3. **Densidad.** En 594 originales con perfil, antes de filtrar, el error medio de los relojes entrenados por parejas bajó de 0,995 s con 13 zonas a 0,943 s con 127. En lentos el control de 61 zonas sin intercambio explícito entre vecinos tuvo 1,029 s frente a 1,059 s con 127 y grafo. El mejor Brier de las nueve configuraciones fue 0,335. Como referencia descriptiva, predecir siempre la frecuencia de cruces del banco daría 0,222. La confianza interna de estas redes no puede interpretarse directamente como una probabilidad fiable.
4. **Óptica.** En 16 manos, cada condición reunió 32 cruces y 32 controles. 80 midió 3 en los originales, 2 tras recodificar, 2 con luz normal y ninguno bajo estrés. Con luz normal hubo un falso adicional. Los tres falsos de la primera prueba y sus variantes fueron detenciones bruscas, mientras que el falso de 80 en la segunda fue una detención suave. Ninguno fue una emisión anticipada. El [estudio óptico](optica80.md) y la [extensión lenta](optica_lenta80.md) muestran que el simulador sigue reproduciendo cambios de verde débiles frente al único ejemplo humano.

**Siguiente hipótesis.** Para cada ventana, contrastar explícitamente dos futuros posibles del mismo tejido, recuperación que cruza frente a detención que mantiene un déficit residual. Exigir evidencia que descarte la detención sin apoyarse en un rebote. Antes de aumentar la densidad, medir el error real de localización por zona y calibrar la amplitud del cambio de color con más grabaciones independientes autorizadas. Sigue pendiente una referencia externa para comprobar los tiempos en humanos.

## Cómputo y límites

Google Cloud ejecutó 18 redes, 54.000 pasos y 2.592.000 presentaciones de ejemplos reutilizados. Se usaron seis tareas L4 y tres RTX PRO 6000, con un máximo de cuatro entrenamientos simultáneos. La estimación de cómputo y compilación fue de USD 0,99 a 1,85 según el tiempo incluido. No se verificaron la factura ni la aplicación de créditos. Se eliminaron los recursos temporales del piloto y se comprobó la restauración de servicios y permisos. [Registro de nube](Nube.json) · [Ejecuciones](Entrenamiento.json).

Gemini Neon participó en la revisión metodológica. La consulta a Fable 5.2 en esfuerzo máximo quedó bloqueada por cuota. No se usó la reserva 2.1.5. Estas son pruebas de investigación en simulación, sin validación clínica.
