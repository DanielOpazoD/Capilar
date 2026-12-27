# Capilar 102–106 · ¿Cuándo se sostiene un T90?

**Se mantiene el lector 85 como referencia de investigación.** Ninguno de los cinco ciclos logró aumentar la cobertura sin empeorar otra condición del [protocolo](Protocolo.md). Las aplicaciones de iPhone y macOS siguen intactas. Todos los resultados son de simulación.

[Abrir el laboratorio interactivo](Panel.html) · [Método y reproducción](Metodo.md) · [Auditoría por caso](r107/Sombra.json) · [Tiempos de los lectores](r107/Lectores-principal.csv)

## La señal más prometedora

El 106 aprendió a estimar el riesgo de equivocarse en la fecha. En validación cruzada de desarrollo, habría añadido 13 cifras. **Doce fueron aciertos y una fue falsa.** Se suspendieron las nuevas emisiones automáticamente. Los [cinco resultados por lote](r106/Desarrollo.json) quedaron guardados antes del examen de la ronda.

Para distinguir la seguridad del bloqueo del rendimiento de la red, fijamos un [análisis exploratorio](AnalisisSecundario.md) antes de abrir los tres exámenes finales. La columna *106 sin bloqueo* muestra lo que habría emitido con los cortes de desarrollo originales. La versión 106 efectiva conservó las cifras del 85. Los exámenes no se utilizaron para buscar un lector sustituto.

| Examen principal · 96 manos nuevas | Referencia 85 | 106 sin bloqueo |
|---|---:|---:|
| Cifras válidas entre 384 recuperaciones | 103 | 111 |
| Cobertura | 26,82 % | 28,91 % |
| Aciertos con error menor de 0,50 s | 83 | 89 |
| Aciertos por cifra válida | 80,58 % | 80,18 % |
| Error medio absoluto en segundos | 0,30972 | 0,30976 |
| Falsos entre 576 controles | 4 | 4 |
| Avisos prematuros en positivos | 0 | 0 |
| Cifras válidas desde 6 s | 15 de 128 | 15 de 128 |
| Aciertos desde 6 s | 12 | 12 |
| Cifras válidas desde 8 s | 2 de 64 | 2 de 64 |

Las ocho lecturas adicionales proceden de seis manos con tiempos inferiores a 4 s. Seis acertaron. La misma mano explica los dos errores. En una recuperación de 2,923 s, la red habría informado 2,085 s sin rebote y 2,137 s con rebote. Detectó correctamente el inicio en ambas. En el panel se pueden reproducir con el botón **Ver los dos errores**.

La diferencia de cobertura fue de +2,08 puntos porcentuales. En 10.000 remuestreos por mano el intervalo descriptivo del 95 % va de +0,52 a +3,91 puntos. En precisión entre cifras válidas va de −4,12 a +1,98 puntos y en error medio de −0,018 a +0,024 s. Los datos no establecen una mejora de precisión. La diferencia de medias de 0,00004 s carece de resolución práctica en un video de 30 fotogramas por segundo. Se respetó el criterio fijado. El bloqueo se había activado antes, por un falso en desarrollo.

El comparador anterior 82B emitió 95 cifras válidas, 76 aciertos y tres falsos. Uno de los cuatro falsos de 85 es adicional frente a 82B. Ese problema persiste en los lectores que mantienen sus decisiones.

## Qué hizo cada ciclo

Cada fila compara una propuesta con el 85 sobre las mismas 48 manos de ese lote. Las manos cambian entre filas. En cada ronda se usaron 192 recuperaciones y 288 controles. Se guardaron una [consulta inicial](r102/Neon.md) y otras cuatro revisiones de Gemini Neon con esfuerzo xhigh en las carpetas de cada ciclo.

| Propuesta | Cifras válidas | Aciertos | Error medio en segundos | Falsos | Decisión |
|---|---:|---:|---:|---:|---|
| [102 · Evidencia disponible por ventana](r102/Hipotesis.md) | 60 → 60 | 48 → 48 | 0,291 → 0,291 | 1 → 1 | Empate |
| [103 · Color difuso y residuo](r103/Hipotesis.md) | 47 → 48 | 43 → 44 | 0,172 → 0,178 | 0 → 0 | Mayor error al añadir un acierto de 0,447 s de error |
| [104 · Revisar decisiones anteriores](r104/Hipotesis.md) | 36 → 36 | 31 → 32 | 0,214 → 0,218 | 0 → 0 | En lentos subió de 0,284 a 0,329 s |
| [105 · Dos pronósticos rivales](r105/Hipotesis.md) | 40 → 40 | 35 → 35 | 0,272 → 0,272 | 1 → 1 | Empate |
| [106 · Riesgo condicionado a cada fecha](r106/Hipotesis.md) | 60 → 60 | 50 → 50 | 0,276 → 0,276 | 0 → 0 | Nuevas emisiones bloqueadas en calibración |

El 104 modificó 34 fechas. En las manos de calibración, su regla de retractación no habría retirado ninguno de los dos falsos previos. En el análisis secundario de los 960 videos finales, corrigió fechas pero bajó de 83 a 82 aciertos. En el reto factorial bajó de 63 a 57. La rectificación amplia fue poco estable. [Comparación de todos los modelos](r107/Comparadores.json).

## Qué ocurrió con la luz

El [reto factorial](r107/Reto.json) usó 96 manos bajo cuatro condiciones, cada una con recuperación y detención. El [reto cromático](r107/Deriva.json) usó otras 48 manos y aplicó el mismo cambio de color a ambos desenlaces.

| Condición | Positivos | Válidas 85 → 106 sin bloqueo | Aciertos | Falsos 85 → 106 sin bloqueo |
|---|---:|---:|---:|---:|
| Foco y movimiento, cuatro variantes | 384 | 73 → 74 | 63 → 64 | 2 → 2 |
| Deriva cromática, dos variantes | 96 | 8 → 8 | 8 → 8 | 1 → 1 |

En conjunto, los tres exámenes independientes sumaron 1.920 tomas de 240 manos, 864 positivas y 1.056 controles. La propuesta exploratoria habría pasado de 184 a 193 cifras válidas y de 154 a 161 aciertos. Mantuvo los mismos siete falsos. Los videos de una mano son dependientes. Estas proporciones dependen de la mezcla de escenarios elegida y no estiman el rendimiento clínico.

En el reto factorial, 85 acertó 28 de 96 recuperaciones sin perturbación añadida y solo 4 de las mismas 96 con luz móvil. Con movimiento aislado acertó 24 y con ambas perturbaciones 7. El 106 sin bloqueo sumó un acierto con ambas. La luz móvil sigue siendo una fuente importante de abstenciones.

### Tres errores comparten una causa observable

| Mano sintética | Recuperación detenida | T90 asignado | Inicio del cambio de luz |
|---|---:|---:|---:|
| 4605115 | 89,39 % | 8,77 s | 9,10 s |
| 4605130 | 88,95 % | 6,41 s | 6,59 s |
| 4800047 | 89,65 % | 8,45 s | 9,10 s |

En los tres casos el 85 se abstuvo en la versión sin perturbación. Al cambiar la luz atribuyó un cruce a un momento anterior a ese cambio. La cifra se anunció después, al analizar la secuencia. Esto reproduce el problema del [caso anterior de 8,71 s](r107/Episodio.json) en manos diferentes. Los otros cuatro falsos de los exámenes finales ocurrieron en detenciones sin esa deriva. [Registro completo](r107/Falsos.json).

En el examen principal, 95 parejas de detenciones con y sin deriva produjeron dos perfiles comparables. El cambio de luz elevó por encima de 0,5 el voto interno en nueve pares del 102, tres del 104 y siete del 106. En el reto de deriva adicional fueron seis, dos y cuatro de 47 parejas. La red puede ser menos sensible a la deriva y seguir equivocándose al fechar el cruce. Son votos intermedios, no emisiones. [Contrastes por pares](r107/Contrastes.json).

## Qué limita la cobertura

De las 384 recuperaciones del examen principal, 382 tuvieron un perfil y el 85 informó 103 cifras válidas. Entre las 279 restantes con perfil, la propuesta sin bloqueo conservó 36 por evidencia de señal, 11 tras evaluar el riesgo temporal y ocho tras exigir separación frente a los controles. Solo dos positivas se perdieron antes de esta cadena. En este banco la mayor pérdida está en la interpretación de la señal.

En las 4.320 tomas nuevas de 480 manos, 260 de ellas con guante, se obtuvieron 4.300 perfiles. Las 20 ausencias se reprodujeron. Catorce correspondían a reposo oculto y seis a pérdida de seguimiento. Cinco de estas últimas tenían 33 ventanas posteriores visibles y se exigían 34. En 19.601 ventanas previas a las perturbaciones, los perfiles de los 150 puntos coincidieron con los de sus gemelos. No se ha demostrado causalidad de todo el seguimiento para videos reales. [Integridad](simulador/README.md) · [Ausencias](simulador/Ausencias.json).

## Cómputo y alcance

Se entrenaron 60 redes en GPU NVIDIA L4 de Google Cloud, hasta seis simultáneas, con 180.000 pasos y 17,28 millones de presentaciones que incluyen repeticiones. Coste estimado de cómputo con esperas de USD 1,56 para esta serie y USD 13,89 desde el 77. No equivale a la factura ni certifica saldo de créditos. Excluye almacenamiento, transferencia e impuestos. Se verificó la retirada de recursos temporales y la restauración de servicios y permisos. [Registro](Nube.json) · [Auditoría de ejecución](nube/README.md).

Se preservaron las etiquetas, los sellos y todas las decisiones originales de los exámenes. Los controles detectan ciertos fallos del simulador. Ningún resultado acredita sensibilidad, seguridad clínica ni superioridad sobre personas. No se usaron el video personal ni la reserva 2.1.5.

## Una mejora de reproducibilidad que sí quedó incorporada

Al repetir individualmente 127 MP4 de confirmación, una toma de la mano 4605016 recibió [decisiones distintas](r107/RelecturaEstable.json) según el tamaño del lote. El extractor devolvió exactamente los mismos puntos. Con dos copias, pequeñas diferencias numéricas se amplificaban en el lector previo y se perdía la cifra. Con cuatro o más copias en el [ensayo de estabilidad](r107/Estabilidad.json), el resultado volvió a coincidir con el del lote.

En la interfaz local de investigación se usan ocho copias internas del mismo perfil durante las etapas previas. No son ocho mediciones independientes. Con ese cambio, la [relectura individual de los 960 videos](r107/RelecturaCompleta.json) conservó las 960 decisiones del lote, con una diferencia máxima de 0,000000099 s redondeada hacia arriba entre cifras comparables. No se cambió ninguna política ni el resultado oficial. La lectura que se recuperó seguía teniendo un error de 0,506 s. La reproducibilidad es distinta de la exactitud.

## Próxima hipótesis

En el examen principal, las ocho aperturas exploratorias ocurrieron antes de 4 s. Solo se midieron dos de las 64 recuperaciones de 8 s o más. Además, tres falsos de los exámenes finales atribuyeron al pasado una recuperación que parecía plausible después de un cambio de luz. La próxima prueba debería comprobar si una fecha sigue teniendo apoyo cuando se elimina la señal posterior al supuesto cruce. Debe incluir recuperaciones tardías verdaderas con igual cambio de luz y diferenciar una curva todavía activa de una ya detenida. Exigir una espera fija perdería casos próximos a 10 s. Los datos de esta serie pasan a ser de desarrollo.
