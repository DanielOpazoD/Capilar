# Capilar 58 · ¿Cuándo termina el cambio de color?

**El reloj ganó unos milisegundos de precisión media. La cobertura sigue siendo el principal límite.** En una réplica con 200 manos nuevas se recuperó un solo cruce adicional, con un error de 0,36 s. Persistieron los mismos dos falsos positivos que tenía 57. La evidencia todavía admite que la ganancia se deba al azar. Todo el estudio usa simulación. No hay validación clínica ni cambios en las aplicaciones Swift.

El lector local de investigación usa **58B**. Mide el T90 óptico del pulpejo que se comprimió desde el primer movimiento estimado de retirada. Los diez segundos son un límite de observación. Si no puede confirmar el cruce, se abstiene. Una abstención deja el tiempo indeterminado.

En la entrega, abre **Explorar.html** sin conexión. El primer caso muestra tres desenlaces con el mismo comienzo. El segundo reproduce dos errores cuando una recuperación se detiene al 89 % o retoma más tarde. **Medir-58.command** permite probar los ejemplos en el Mac. Consulta [instrucciones y reproducción](Metodo.md).

## Qué se midió

Una lectura se considera válida si al emitirla ya ocurrió el T90 del simulador. Aun así puede ser inexacta. Un acierto exige además un error absoluto menor de 0,50 s. Se cuentan como falsos positivos tanto los avisos prematuros como las cifras en grabaciones sin cruce. Comparar los mismos videos evita compensar un falso nuevo con uno evitado.

### Examen inicial de 3.904 videos y 512 manos

| Medida | 57 | Reloj 58 elegido | Variante completa descartada |
|---|---:|---:|---:|
| Videos con cifra, incluidos los falsos | 530 | 530 | 529 |
| Válidas de 2.204 cruces | 521 | 521 | 520 |
| Aciertos por debajo de 0,50 s | 358 | 359 | 357 |
| Error absoluto medio de las válidas | 0,451 s | 0,445 s | 0,446 s |
| Falsos sin cruce de 1.700 negativos | 7 | 7 | 7 |
| Falsos prematuros | 2 | 2 | 2 |
| Abstenciones | 3.374 | 3.374 | 3.375 |

El reloj modifica 141 estimaciones al mismo instante de emisión. Gana tres aciertos y pierde dos. El 68,91 % de las válidas queda por debajo de 0,50 s. Al conservar todas las abstenciones en el denominador, solo 359 de 2.204 cruces, el 16,29 %, obtienen una cifra con ese nivel de precisión. No aumentó el número de aciertos con menos de cinco segundos de espera tras el cruce, 244 en ambos.

La diferencia de error en las 521 válidas comunes fue de −5,7 ms. El intervalo descriptivo del 95 % por remuestreo de manos va de −10,3 a −1,1 ms. El de aciertos va de −3 a +6. Esta serie intervino en la elección entre variantes. El brazo completo perdió dos lecturas y ganó una con 0,512 s de error. Quedó descartado según el [plan](Plan.md) y la [regla fijada](Decision.md).

### Réplica independiente de 1.584 videos y 200 manos

| Medida | 57 | Reloj 58 | 58B elegido |
|---|---:|---:|---:|
| Videos con cifra, incluidos los falsos | 220 | 220 | 221 |
| Válidas de 928 cruces | 218 (23,49 %) | 218 (23,49 %) | 219 (23,60 %) |
| Aciertos por debajo de 0,50 s | 151 | 151 | 152 |
| Error absoluto medio de las válidas | 0,465 s | 0,462 s | 0,461 s |
| Falsos sin cruce de 656 negativos | 2 | 2 | 2 |
| Falsos prematuros | 0 | 0 | 0 |
| Abstenciones | 1.364 | 1.364 | 1.363 |

58B conserva cada lectura del reloj y comprueba el contraste que aún persiste entre zonas vecinas antes de permitir otra cifra. Cumplió la [regla de la réplica](Replica.md). Solo esta segunda serie evalúa 58B. Las dos series se informan separadas.

El caso recuperado tenía tres dedos, guante y ningún reflejo añadido. El cruce programado fue 2,517 s. Se estimaron 2,880 s y se informó al observar 9,80 s desde la retirada estimada. **No mejoró la lectura temprana**. Con menos de cinco segundos adicionales, en las tres columnas hubo 150 válidas y 108 aciertos. Los dos falsos son recuperaciones incompletas de una misma mano.

Sobre las 218 válidas comunes con 57 el error medio bajó 3,4 ms. El intervalo del 95 % para esa diferencia va de −10,9 a +4,1 ms. El cambio de cobertura equivale a una lectura adicional, con intervalo de 0 a 3. El de aciertos va de −2 a +4. Son 5.000 remuestreos por mano, conservando los videos dependientes. Cero falsos nuevos observados no garantiza que no aparezcan en otro grupo.

## Dónde falla

| T90 programado en el examen inicial | Cruces | Válidas del reloj 58 | Aciertos | Error medio 57 → 58 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 456 | 152 | 131 | 0,255 → 0,245 s |
| 3 a menos de 5 s | 684 | 212 | 143 | 0,464 → 0,456 s |
| 5 a menos de 8 s | 830 | 153 | 83 | 0,615 → 0,617 s |
| 8 a 10 s | 234 | 4 | 2 | 0,885 → 0,885 s |

* En las 135 válidas con reflejo el error bajó de 0,632 a 0,616 s. En las 103 reanudaciones válidas subió de 0,667 a 0,677 s. Siete de los nueve falsos corresponden a recuperaciones parciales. Ocho de nueve no tienen reflejo simulado.
* El reloj se abstuvo en 1.683 videos con cruce. De ellos, 476 quedaron etiquetados como fallo de registro, 363 sin tiempo candidato, 290 por la comprobación anterior y 219 por huella inestable. Son motivos del sistema, no una verificación anatómica independiente.
* Se obtuvieron mapas a 9,8 s en 2.572 de 3.904 videos. El [estudio del gradiente](Gradientes.md) separa la localización temporal del problema de confirmar que el cambio terminó. La [revisión técnica](Revision.md) describe las propuestas de Gemini Neon y Fable 5.2 y cómo se comprobaron.

Se verificaron físicamente 530 emisiones y 299 esperas del reloj, además de 221 emisiones y 116 esperas de 58B. Cada recorte termina en la decisión. Los resultados y sus denominadores están en [Resultados.json](datos/Resultados.json) y [Replica.json](datos/Replica.json). No se usaron videos personales, la reserva 2.1.5 ni 48C.
