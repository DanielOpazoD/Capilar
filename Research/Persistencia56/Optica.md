# Qué aprendimos al cambiar solo la luz

**La proyección óptica atenúa el arrastre del brillo. Todavía no permite reconocer por sí sola la dirección del cambio del tejido.** La inversión del reflejo alteró el tiempo hasta 1,01 s, incluso en una pareja en la que se emitieron dos cifras válidas.

Cada una de 120 manos nuevas tuvo ocho grabaciones. En cuatro se programó el mismo T90 con luz ausente, en un sentido, en el contrario y fija. Otras cuatro repitieron ambos sentidos con tejido inmóvil o con recuperación parcial. La cámara pudo reaccionar a la iluminación. El lector procesó cada grabación por separado. Las parejas solo se formaron después de la lectura. No se usó la posición programada de la luz para predecir.

## El efecto sobre el reloj

De las 120 manos, Capilar 56 dio una cifra válida en 59 tomas sin destello, 16 de ida, 14 de vuelta y 18 con foco fijo. De las 59 primeras, **44 perdieron la cifra al añadir el reflejo de ida**. La falta de visibilidad y de seguimiento sigue costando más lecturas que la selección del reloj.

| Resultado al invertir el destello | 55 | 56 |
|---|---:|---:|
| Dos cifras válidas | 10/120 | 10/120 |
| Solo ida, solo vuelta, ninguna | 6, 4, 100 | 6, 4, 100 |
| Diferencia media absoluta en las diez parejas comunes | 0,290 s | 0,344 s |
| Diferencia de hasta 0,25 s | 7/10 | 6/10 |
| Diferencia de hasta 0,50 s | 8/10 | 7/10 |

En todas las tomas con reflejo de los cinco exámenes, la cobertura válida subió del 7,86 % al 8,12 %. La proporción de aciertos entre válidas bajó del 52,07 % al 51,20 %. Se ganaron 11 aciertos y se perdieron diez. Con menos de cinco segundos adicionales tras el cruce se perdieron dos aciertos netos en este grupo. La media del error en las 121 lecturas comunes pasó de 0,681 a 0,655 s. El intervalo al remuestrear manos para la diferencia fue de −0,075 a +0,022 s. La mejora específica con brillo sigue siendo incierta.

## Lo que dicen las señales internas

Se pudieron calcular mapas en 666 de 960 tomas en el control de 9,8 s. Hubo 80 parejas con ambos mapas de luz móvil. Se midió la dirección aparente del cambio mediante correlaciones de parches vecinos con el mismo operador antes y después de la proyección. El producto escalar entre ambos sentidos fue negativo en **76 de 80** parejas con el color original corregido por falange y en **45 de 80** tras proyectar fuera del eje estimado de la luz. Una dirección que cambia menos de signo puede seguir siendo errónea. Los pares sin ambos mapas se excluyen de este cálculo.

Las redes se entrenaron con los mismos objetivos y ejemplos. El testigo usa los 54 canales de Capilar 55. La red de persistencia incorpora 49 canales adicionales. Esta prueba aporta información sobre lo que ve la red, incluso en videos que el motor rechaza.

| Prueba de señal interna | Testigo | Persistencia |
|---|---:|---:|
| Puntúa la onda completa por encima de la luz sola | 154/157 | 153/157 |
| Puntúa la onda completa por encima de la recuperación parcial | 102/155 | 128/155 |
| Puntúa más luz en la toma con destello que en la toma sin él | 153/153 | 153/153 |
| Error medio de la fracción pendiente en parciales, 166 tomas | 14,56 puntos porcentuales | 12,50 puntos porcentuales |
| Error medio de la fracción pendiente con luz móvil, 166 ondas | 6,59 puntos porcentuales | 6,64 puntos porcentuales |
| Error medio del reloj interno en esas ondas | 0,931 s | 0,908 s |
| Desacuerdo interno medio al invertir la luz, 80 parejas | 0,575 s | 0,595 s |

La ordenación por pares compara dos puntuaciones relativas. No equivale a sensibilidad, identificación de pacientes ni probabilidad calibrada de acierto. El reloj interno puede asignar tiempos aun cuando el lector se abstenga. Las cifras de este apartado quedan fuera del recuento de emisiones. El brazo testigo comparte las funciones de pérdida y difiere en dimensiones de entrada. No se puede atribuir todo el cambio a una única transformación óptica.

## Anatomía de los falsos positivos

Los 13 falsos ocurrieron en nueve manos y coincidieron por identidad y por momento de emisión entre las dos versiones. Nueve correspondieron a recuperaciones parciales, tres a reanudaciones con emisión anticipada entre 0,21 y 1,18 s y uno a un reflejo sin cambio tisular. Cinco llegaron directamente por el lector heredado de 51, cuatro después de esperar y cuatro por la ruta directa posterior. Tres tenían un reflejo añadido.

En la mano simulada 1575104, en el caso 04 del visor, la toma sin recuperación con reflejo de ida heredó un T90 de 4,27 s al cabo de 5,63 s. Falló la localización refinada de la huella y se conservó la cifra de la rama anterior. Al invertir el reflejo no se emitió. La luz sola consiguió simular un cambio cromático que persistía en el análisis. Comprobar solo las nuevas autorizaciones deja expuestas las lecturas heredadas.

La siguiente prueba útil es exigir corroboración óptica también a las cifras heredadas cuando se pierde la huella. Habría que estudiar cuántas mediciones correctas se perderían y verificarlo en otras manos antes de cambiar el lector. No se corrigió este caso tras abrir el examen.

Los [resultados ópticos](datos/Luz.json) y la [auditoría por grupo](datos/Auditoria.json) conservan las parejas, las pérdidas de aciertos y los contrastes con la toma sin reflejo.
